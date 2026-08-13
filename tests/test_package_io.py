import json
from pathlib import Path

import pytest

from open_lesson_spec.models import ArtifactMeta
from open_lesson_spec.package_io import (
    PackageError,
    read_package,
    validate_package,
    write_package,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"
VALID = FIXTURES / "valid-minimal"
INVALID_FIXTURES = sorted(p.name for p in FIXTURES.glob("invalid-*"))


def read_expected(fixture: Path) -> dict[str, str]:
    expected = {}
    for line in (fixture / "expected_error.txt").read_text(encoding="utf-8").splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            expected[key.strip()] = value.strip()
    return expected


def test_valid_fixture_has_no_schema_error():
    results = validate_package(VALID)
    assert [r for r in results if r.severity == "error"] == []


@pytest.mark.parametrize("fixture_name", INVALID_FIXTURES)
def test_invalid_fixture_matches_expected_error(fixture_name):
    fixture = FIXTURES / fixture_name
    expected = read_expected(fixture)
    results = validate_package(fixture)
    check_ids = [r.check_id for r in results if r.severity == "error"]

    if expected["validator"] == "open-lesson-spec":
        assert expected["check_id"] in check_ids
    else:
        assert check_ids == [], (
            f"{fixture_name} thuộc validator {expected['validator']}, "
            "validate_package cấp schema không được báo lỗi"
        )


def test_read_package_on_valid_fixture():
    package = read_package(VALID)
    assert package.project.project_id == "co-nang-va-su-chuyen-hoa-nang-luong"
    assert package.claims.claims[0].claim_id == "C1"
    assert package.artifacts.quiz.questions[0].question_id == "q1"
    assert package.artifacts.answer_key.answers[0].question_id == "q1"
    assert package.artifacts.rubric.rubrics[0].rubric_id == "student-activity"
    assert set(package.artifacts.markdown) == {
        "teacher-guide",
        "student-handout",
        "worksheet",
    }
    assert package.artifacts.meta["worksheet"].artifact_id == "worksheet"
    assert package.provenance.records[0].generation_method == "manual"
    assert package.build_manifest.package_schema_version == "0.1.0"


def test_read_package_missing_file_raises(tmp_path):
    with pytest.raises(PackageError) as exc:
        read_package(tmp_path)
    assert "teacher-guide.md" in str(exc.value)


def test_read_package_invalid_schema_raises(tmp_path):
    with pytest.raises(PackageError) as exc:
        read_package(FIXTURES / "invalid-schema-violation")
    assert "project.yaml" in str(exc.value)


def test_round_trip_preserves_canonical_data(tmp_path):
    original = read_package(VALID)

    artifacts_content = {
        f"{artifact_id}.md": content
        for artifact_id, content in original.artifacts.markdown.items()
    }
    for filename, model in (
        ("quiz.json", original.artifacts.quiz),
        ("answer-key.json", original.artifacts.answer_key),
        ("rubric.json", original.artifacts.rubric),
    ):
        artifacts_content[filename] = (
            json.dumps(model.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n"
        )

    target = tmp_path / "roundtrip"
    write_package(
        root=target,
        project=original.project,
        sources=original.sources,
        brief=original.brief,
        claims=original.claims,
        artifacts_content=artifacts_content,
        artifacts_meta=original.artifacts.meta,
        provenance=original.provenance,
    )

    reloaded = read_package(target)

    assert reloaded.project == original.project
    assert reloaded.sources == original.sources
    assert reloaded.brief == original.brief
    assert reloaded.claims == original.claims
    assert reloaded.artifacts == original.artifacts
    assert reloaded.provenance == original.provenance
    assert reloaded.build_manifest.artifact_hashes == original.build_manifest.artifact_hashes
    assert validate_package(target) == []


def test_write_package_hashes_every_artifact_file(tmp_path):
    source = read_package(VALID)
    target = tmp_path / "hashed"
    write_package(
        root=target,
        project=source.project,
        sources=source.sources,
        brief=source.brief,
        claims=source.claims,
        artifacts_content={"teacher-guide.md": "# guide\n"},
        artifacts_meta={
            "teacher-guide": ArtifactMeta(
                artifact_id="teacher-guide", title="guide", claim_ids=["C1"]
            )
        },
        provenance=source.provenance,
    )

    manifest = json.loads((target / "build-manifest.json").read_text(encoding="utf-8"))
    assert set(manifest["artifact_hashes"]) == {
        "artifacts/teacher-guide.md",
        "artifacts/teacher-guide.meta.json",
    }
    assert all(v.startswith("sha256:") for v in manifest["artifact_hashes"].values())
    assert manifest["eval_summary_ref"] is None


def test_duplicate_question_id_is_detected(tmp_path):
    import shutil

    target = tmp_path / "dup-question"
    shutil.copytree(VALID, target)
    quiz_path = target / "artifacts" / "quiz.json"
    quiz = json.loads(quiz_path.read_text(encoding="utf-8"))
    quiz["questions"].append(json.loads(json.dumps(quiz["questions"][0])))
    quiz_path.write_text(json.dumps(quiz, ensure_ascii=False, indent=2), encoding="utf-8")

    check_ids = [r.check_id for r in validate_package(target)]
    assert "schema.duplicate_question_id" in check_ids
