import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, ConfigDict, ValidationError

from .models import (
    AnswerKey,
    ArtifactMeta,
    Brief,
    BuildManifest,
    Builder,
    ClaimMap,
    EvalCheckResult,
    ExtractedSource,
    Provenance,
    ProjectManifest,
    Quiz,
    Rubric,
    SourceChunk,
    SourceManifest,
)

PROJECT_FILE = "project.yaml"
SOURCE_MANIFEST_FILE = "sources/source-manifest.json"
BRIEF_FILE = "brief.yaml"
CLAIMS_FILE = "claims.json"
QUIZ_FILE = "artifacts/quiz.json"
ANSWER_KEY_FILE = "artifacts/answer-key.json"
RUBRIC_FILE = "artifacts/rubric.json"
PROVENANCE_FILE = "provenance.json"
BUILD_MANIFEST_FILE = "build-manifest.json"

MARKDOWN_ARTIFACT_IDS = ("teacher-guide", "student-handout", "worksheet")

REQUIRED_FILES: tuple[str, ...] = (
    PROJECT_FILE,
    SOURCE_MANIFEST_FILE,
    BRIEF_FILE,
    CLAIMS_FILE,
    *[f"artifacts/{aid}.md" for aid in MARKDOWN_ARTIFACT_IDS],
    *[f"artifacts/{aid}.meta.json" for aid in MARKDOWN_ARTIFACT_IDS],
    QUIZ_FILE,
    ANSWER_KEY_FILE,
    RUBRIC_FILE,
    PROVENANCE_FILE,
    BUILD_MANIFEST_FILE,
)

FILE_MODELS: dict[str, type[BaseModel]] = {
    PROJECT_FILE: ProjectManifest,
    SOURCE_MANIFEST_FILE: SourceManifest,
    BRIEF_FILE: Brief,
    CLAIMS_FILE: ClaimMap,
    QUIZ_FILE: Quiz,
    ANSWER_KEY_FILE: AnswerKey,
    RUBRIC_FILE: Rubric,
    PROVENANCE_FILE: Provenance,
    BUILD_MANIFEST_FILE: BuildManifest,
    **{f"artifacts/{aid}.meta.json": ArtifactMeta for aid in MARKDOWN_ARTIFACT_IDS},
}


class PackageError(Exception):
    pass


class LoadedArtifacts(BaseModel):
    markdown: dict[str, str]
    meta: dict[str, ArtifactMeta]
    quiz: Quiz
    answer_key: AnswerKey
    rubric: Rubric


class LoadedPackage(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    root: Path
    project: ProjectManifest
    sources: SourceManifest
    brief: Brief
    claims: ClaimMap
    artifacts: LoadedArtifacts
    provenance: Provenance
    build_manifest: BuildManifest


def _slug(rel_path: str) -> str:
    return re.sub(r"[^a-zA-Z0-9]+", "_", rel_path).strip("_")


def _sha256(path: Path) -> str:
    return "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()


def _dump_json(path: Path, model: BaseModel) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(model.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def _dump_yaml(path: Path, model: BaseModel) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        yaml.safe_dump(
            model.model_dump(mode="json"), allow_unicode=True, sort_keys=False
        ),
        encoding="utf-8",
    )


def _load_raw(root: Path, rel_path: str) -> Any:
    path = root / rel_path
    if not path.exists():
        raise PackageError(f"Missing required file: {rel_path} (looked in {root})")
    text = path.read_text(encoding="utf-8")
    try:
        if rel_path.endswith((".yaml", ".yml")):
            return yaml.safe_load(text)
        return json.loads(text)
    except (yaml.YAMLError, json.JSONDecodeError) as exc:
        raise PackageError(f"Cannot parse {rel_path}: {exc}") from exc


def _load_model(root: Path, rel_path: str, model: type[BaseModel]) -> Any:
    raw = _load_raw(root, rel_path)
    try:
        return model.model_validate(raw)
    except ValidationError as exc:
        raise PackageError(f"{rel_path} does not match {model.__name__}: {exc}") from exc


def _artifact_hashes(root: Path) -> dict[str, str]:
    return {
        str(path.relative_to(root)): _sha256(path)
        for path in sorted((root / "artifacts").rglob("*"))
        if path.is_file()
    }


def _eval_summary_ref(root: Path) -> str | None:
    return "eval/summary.json" if (root / "eval/summary.json").exists() else None


def write_package(
    root: Path,
    project: ProjectManifest,
    sources: SourceManifest,
    brief: Brief,
    claims: ClaimMap,
    artifacts_content: dict[str, str],
    artifacts_meta: dict[str, ArtifactMeta],
    provenance: Provenance,
    builder: Builder | None = None,
) -> None:
    root = Path(root)
    (root / "artifacts").mkdir(parents=True, exist_ok=True)
    (root / "sources").mkdir(parents=True, exist_ok=True)

    _dump_yaml(root / PROJECT_FILE, project)
    _dump_json(root / SOURCE_MANIFEST_FILE, sources)
    _dump_yaml(root / BRIEF_FILE, brief)
    _dump_json(root / CLAIMS_FILE, claims)
    _dump_json(root / PROVENANCE_FILE, provenance)

    for filename, content in artifacts_content.items():
        (root / "artifacts" / filename).write_text(content, encoding="utf-8")

    for artifact_id, meta in artifacts_meta.items():
        _dump_json(root / "artifacts" / f"{artifact_id}.meta.json", meta)

    manifest = BuildManifest(
        built_at=datetime.now(timezone.utc).isoformat(),
        builder=builder or Builder(),
        artifact_hashes=_artifact_hashes(root),
        eval_summary_ref=_eval_summary_ref(root),
    )
    _dump_json(root / BUILD_MANIFEST_FILE, manifest)


def recompute_build_manifest(
    root: Path, builder: Builder | None = None
) -> BuildManifest:
    """Re-hash every file under artifacts/ and rewrite build-manifest.json without
    touching artifact content — used after a single-block regenerate."""
    root = Path(root)
    if builder is None and (root / BUILD_MANIFEST_FILE).is_file():
        try:
            builder = _load_model(root, BUILD_MANIFEST_FILE, BuildManifest).builder
        except PackageError:
            builder = None

    manifest = BuildManifest(
        built_at=datetime.now(timezone.utc).isoformat(),
        builder=builder or Builder(),
        artifact_hashes=_artifact_hashes(root),
        eval_summary_ref=_eval_summary_ref(root),
    )
    _dump_json(root / BUILD_MANIFEST_FILE, manifest)
    return manifest


def read_package(root: Path) -> LoadedPackage:
    root = Path(root)
    if not root.is_dir():
        raise PackageError(f"Package directory not found: {root}")

    markdown: dict[str, str] = {}
    meta: dict[str, ArtifactMeta] = {}
    for artifact_id in MARKDOWN_ARTIFACT_IDS:
        md_path = root / "artifacts" / f"{artifact_id}.md"
        if not md_path.exists():
            raise PackageError(f"Missing required file: artifacts/{artifact_id}.md")
        markdown[artifact_id] = md_path.read_text(encoding="utf-8")
        meta[artifact_id] = _load_model(
            root, f"artifacts/{artifact_id}.meta.json", ArtifactMeta
        )

    return LoadedPackage(
        root=root,
        project=_load_model(root, PROJECT_FILE, ProjectManifest),
        sources=_load_model(root, SOURCE_MANIFEST_FILE, SourceManifest),
        brief=_load_model(root, BRIEF_FILE, Brief),
        claims=_load_model(root, CLAIMS_FILE, ClaimMap),
        artifacts=LoadedArtifacts(
            markdown=markdown,
            meta=meta,
            quiz=_load_model(root, QUIZ_FILE, Quiz),
            answer_key=_load_model(root, ANSWER_KEY_FILE, AnswerKey),
            rubric=_load_model(root, RUBRIC_FILE, Rubric),
        ),
        provenance=_load_model(root, PROVENANCE_FILE, Provenance),
        build_manifest=_load_model(root, BUILD_MANIFEST_FILE, BuildManifest),
    )


def extracted_source_path(source_id: str) -> str:
    return f"sources/extracted/{source_id}.json"


def artifact_meta_path(artifact_id: str) -> str:
    return f"artifacts/{artifact_id}.meta.json"


def read_artifact_meta(root: Path, artifact_id: str) -> ArtifactMeta:
    return _load_model(root, artifact_meta_path(artifact_id), ArtifactMeta)


def write_artifact_meta(root: Path, meta: ArtifactMeta) -> None:
    _dump_json(Path(root) / artifact_meta_path(meta.artifact_id), meta)


def read_provenance(root: Path) -> Provenance:
    return _load_model(root, PROVENANCE_FILE, Provenance)


def write_provenance(root: Path, provenance: Provenance) -> None:
    _dump_json(Path(root) / PROVENANCE_FILE, provenance)


def read_source_manifest(root: Path) -> SourceManifest:
    return _load_model(root, SOURCE_MANIFEST_FILE, SourceManifest)


def write_source_manifest(root: Path, manifest: SourceManifest) -> None:
    _dump_json(Path(root) / SOURCE_MANIFEST_FILE, manifest)


def read_extracted_source(root: Path, source_id: str) -> ExtractedSource:
    return _load_model(root, extracted_source_path(source_id), ExtractedSource)


def write_extracted_source(root: Path, extracted: ExtractedSource) -> None:
    _dump_json(Path(root) / extracted_source_path(extracted.source_id), extracted)


def read_project(root: Path) -> ProjectManifest:
    return _load_model(root, PROJECT_FILE, ProjectManifest)


def write_project(root: Path, project: ProjectManifest) -> None:
    _dump_yaml(Path(root) / PROJECT_FILE, project)


def read_brief(root: Path) -> Brief:
    return _load_model(root, BRIEF_FILE, Brief)


def read_claims(root: Path) -> ClaimMap:
    return _load_model(root, CLAIMS_FILE, ClaimMap)


def write_claims(root: Path, claims: ClaimMap) -> None:
    _dump_json(Path(root) / CLAIMS_FILE, claims)


def resolve_citation(root: Path, source_id: str, locator: str) -> SourceChunk | None:
    extracted = read_extracted_source(root, source_id)
    for chunk in extracted.chunks:
        if chunk.locator == locator:
            return chunk
    return None


def init_workspace(
    root: Path,
    project: ProjectManifest,
    brief: Brief,
    sources: SourceManifest | None = None,
    claims: ClaimMap | None = None,
) -> None:
    """Write the pre-generation subset of a package: project/brief/sources/claims,
    no artifacts yet. Not a full Open Lesson Package — validate_package() will
    report missing artifact files until generation (write_package) runs."""
    root = Path(root)
    (root / "sources").mkdir(parents=True, exist_ok=True)
    _dump_yaml(root / PROJECT_FILE, project)
    _dump_yaml(root / BRIEF_FILE, brief)
    _dump_json(root / SOURCE_MANIFEST_FILE, sources or SourceManifest())
    _dump_json(root / CLAIMS_FILE, claims or ClaimMap())


def _duplicates(ids: list[str]) -> list[str]:
    seen: set[str] = set()
    dupes: list[str] = []
    for value in ids:
        if value in seen and value not in dupes:
            dupes.append(value)
        seen.add(value)
    return dupes


def validate_package(root: Path) -> list[EvalCheckResult]:
    root = Path(root)
    results: list[EvalCheckResult] = []

    present: list[str] = []
    for rel_path in REQUIRED_FILES:
        if (root / rel_path).is_file():
            present.append(rel_path)
        else:
            results.append(
                EvalCheckResult(
                    check_id="schema.missing_file",
                    severity="error",
                    location=rel_path,
                    evidence=f"Required file is missing: {rel_path}",
                    suggestion="Ghi lại package bằng write_package() hoặc bổ sung file còn thiếu.",
                )
            )

    parsed: dict[str, BaseModel] = {}
    for rel_path in present:
        model = FILE_MODELS.get(rel_path)
        if model is None:
            continue
        try:
            parsed[rel_path] = _load_model(root, rel_path, model)
        except PackageError as exc:
            results.append(
                EvalCheckResult(
                    check_id=f"schema.invalid_{_slug(rel_path)}",
                    severity="error",
                    location=rel_path,
                    evidence=str(exc),
                    suggestion=f"Sửa {rel_path} cho khớp model {model.__name__}.",
                )
            )

    claims = parsed.get(CLAIMS_FILE)
    if isinstance(claims, ClaimMap):
        for claim_id in _duplicates([c.claim_id for c in claims.claims]):
            results.append(
                EvalCheckResult(
                    check_id="schema.duplicate_claim_id",
                    severity="error",
                    location=f"{CLAIMS_FILE}#{claim_id}",
                    evidence=f"claim_id '{claim_id}' xuất hiện nhiều hơn một lần",
                    suggestion="Mỗi claim_id phải là duy nhất trong claims.json.",
                )
            )

    quiz = parsed.get(QUIZ_FILE)
    if isinstance(quiz, Quiz):
        for question_id in _duplicates([q.question_id for q in quiz.questions]):
            results.append(
                EvalCheckResult(
                    check_id="schema.duplicate_question_id",
                    severity="error",
                    location=f"{QUIZ_FILE}#{question_id}",
                    evidence=f"question_id '{question_id}' xuất hiện nhiều hơn một lần",
                    suggestion="Mỗi question_id phải là duy nhất trong quiz.json.",
                )
            )

    return results
