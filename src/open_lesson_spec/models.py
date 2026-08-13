from typing import Literal

from pydantic import BaseModel, Field, model_validator

SCHEMA_VERSION = "0.1.0"
PACKAGE_SCHEMA_VERSION = "0.1.0"

VerificationState = Literal["unverified", "verified"]


class ProjectLabels(BaseModel):
    teacher_reviewed: VerificationState = "unverified"
    peer_reviewed: VerificationState = "unverified"
    classroom_tested: VerificationState = "unverified"


class ProjectManifest(BaseModel):
    schema_version: str = SCHEMA_VERSION
    project_id: str
    title: str
    language: str
    subject: str | None = None
    grade_level: str | None = None
    status: Literal["draft", "in_review", "locked", "exported"]
    created_at: str
    updated_at: str
    labels: ProjectLabels = Field(default_factory=ProjectLabels)


class SourceEntry(BaseModel):
    source_id: str
    title: str
    role: str | None = None
    url: str | None = None
    media_type: str
    license_status: Literal[
        "unknown", "public-domain", "cc-by", "cc-by-nc", "licensed", "internal"
    ]
    license_note: str | None = None
    checksum_sha256: str | None = None
    added_at: str
    extracted_path: str | None = None


class SourceManifest(BaseModel):
    schema_version: str = SCHEMA_VERSION
    sources: list[SourceEntry] = Field(default_factory=list)


class SourceChunk(BaseModel):
    chunk_id: str
    locator: str
    text: str


class ExtractedSource(BaseModel):
    schema_version: str = SCHEMA_VERSION
    source_id: str
    chunks: list[SourceChunk] = Field(default_factory=list)


class Brief(BaseModel):
    schema_version: str = SCHEMA_VERSION
    topic: str
    audience: str
    objectives: list[str] = Field(default_factory=list)
    language: str
    pedagogy_pack: str | None = None
    constraints: list[str] = Field(default_factory=list)


class Citation(BaseModel):
    source_id: str
    locator: str | None = None


class Claim(BaseModel):
    claim_id: str
    statement: str
    citations: list[Citation] = Field(default_factory=list)
    status: Literal["supported", "unsupported", "contradicted"]
    severity: Literal["info", "warning", "severe"] | None = None


class ClaimMap(BaseModel):
    schema_version: str = SCHEMA_VERSION
    claims: list[Claim] = Field(default_factory=list)


class ArtifactMeta(BaseModel):
    schema_version: str = SCHEMA_VERSION
    artifact_id: str
    title: str
    claim_ids: list[str] = Field(default_factory=list)
    approved: bool = False


class Question(BaseModel):
    question_id: str
    prompt: str
    type: Literal["multiple_choice", "short_answer", "calculation"]
    options: list[str] | None = None
    claim_ids: list[str] = Field(default_factory=list)
    status: Literal["released", "rejected"]
    rejection_reason: str | None = None

    @model_validator(mode="after")
    def _rejected_needs_reason(self) -> "Question":
        if self.status == "rejected" and not self.rejection_reason:
            raise ValueError(
                f"question {self.question_id}: rejection_reason is required when status='rejected'"
            )
        return self


class Quiz(BaseModel):
    schema_version: str = SCHEMA_VERSION
    questions: list[Question] = Field(default_factory=list)


class Answer(BaseModel):
    question_id: str
    answer: str
    explanation: str | None = None


class AnswerKey(BaseModel):
    schema_version: str = SCHEMA_VERSION
    answers: list[Answer] = Field(default_factory=list)


class RubricLevel(BaseModel):
    label: str
    descriptor: str


class RubricCriterion(BaseModel):
    criterion_id: str
    description: str
    levels: list[RubricLevel] = Field(default_factory=list)


class RubricGroup(BaseModel):
    rubric_id: str
    title: str
    criteria: list[RubricCriterion] = Field(default_factory=list)


class Rubric(BaseModel):
    schema_version: str = SCHEMA_VERSION
    rubrics: list[RubricGroup] = Field(default_factory=list)


class ProvenanceRecord(BaseModel):
    artifact_id: str
    provider: str | None = None
    model: str | None = None
    params: dict | None = None
    prompt_version: str | None = None
    source_chunks_used: list[str] = Field(default_factory=list)
    generated_at: str
    generation_method: Literal["model", "manual"]


class Provenance(BaseModel):
    schema_version: str = SCHEMA_VERSION
    records: list[ProvenanceRecord] = Field(default_factory=list)


class EvalCheckResult(BaseModel):
    check_id: str
    severity: Literal["error", "warning", "info"]
    location: str
    evidence: str
    suggestion: str | None = None
    status: Literal["open", "resolved", "dismissed"] = "open"


class EvalSummary(BaseModel):
    schema_version: str = SCHEMA_VERSION
    total_checks: int
    errors: int
    warnings: int
    infos: int
    passed: bool
    generated_at: str


class Builder(BaseModel):
    lessonforge_version: str | None = None
    eduevals_version: str | None = None
    pedagogy_pack_version: str | None = None


class BuildManifest(BaseModel):
    schema_version: str = SCHEMA_VERSION
    package_schema_version: str = PACKAGE_SCHEMA_VERSION
    built_at: str
    builder: Builder = Field(default_factory=Builder)
    artifact_hashes: dict[str, str] = Field(default_factory=dict)
    eval_summary_ref: str | None = None
