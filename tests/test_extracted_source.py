import shutil
from pathlib import Path

from open_lesson_spec.models import (
    Brief,
    ProjectManifest,
    SourceChunk,
    SourceEntry,
    SourceManifest,
)
from open_lesson_spec.package_io import (
    ExtractedSource,
    init_workspace,
    read_extracted_source,
    read_source_manifest,
    resolve_citation,
    write_extracted_source,
    write_source_manifest,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
VALID = FIXTURES / "valid-minimal"


def test_extracted_source_round_trip(tmp_path):
    shutil.copytree(VALID, tmp_path / "pkg")
    root = tmp_path / "pkg"

    extracted = ExtractedSource(
        source_id="S1",
        chunks=[
            SourceChunk(chunk_id="c1", locator="page 1", text="Nội dung trang 1"),
            SourceChunk(chunk_id="c2", locator="page 2", text="Nội dung trang 2"),
        ],
    )
    write_extracted_source(root, extracted)

    loaded = read_extracted_source(root, "S1")
    assert loaded == extracted


def test_resolve_citation_finds_matching_locator(tmp_path):
    shutil.copytree(VALID, tmp_path / "pkg")
    root = tmp_path / "pkg"
    write_extracted_source(
        root,
        ExtractedSource(
            source_id="S1",
            chunks=[SourceChunk(chunk_id="c1", locator="§9.2", text="Cơ năng...")],
        ),
    )

    chunk = resolve_citation(root, "S1", "§9.2")
    assert chunk is not None
    assert chunk.text == "Cơ năng..."

    assert resolve_citation(root, "S1", "§9.3") is None


def test_source_manifest_read_write_round_trip(tmp_path):
    shutil.copytree(VALID, tmp_path / "pkg")
    root = tmp_path / "pkg"

    manifest = read_source_manifest(root)
    manifest.sources.append(
        SourceEntry(
            source_id="S9",
            title="Nguồn mới",
            media_type="text/markdown",
            license_status="unknown",
            added_at="2026-08-11T00:00:00+00:00",
        )
    )
    write_source_manifest(root, manifest)

    assert {s.source_id for s in read_source_manifest(root).sources} == {"S1", "S9"}


def test_init_workspace_writes_pre_generation_files(tmp_path):
    root = tmp_path / "workspace"
    init_workspace(
        root,
        project=ProjectManifest(
            project_id="demo",
            title="Demo",
            language="vi",
            status="draft",
            created_at="2026-08-11T00:00:00+00:00",
            updated_at="2026-08-11T00:00:00+00:00",
        ),
        brief=Brief(topic="Demo", audience="hs", language="vi"),
    )

    assert (root / "project.yaml").exists()
    assert (root / "brief.yaml").exists()
    assert (root / "sources" / "source-manifest.json").exists()
    assert (root / "claims.json").exists()
    assert not (root / "artifacts").exists()

    assert read_source_manifest(root) == SourceManifest()
