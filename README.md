# open-lesson-spec

Hợp đồng dữ liệu dùng chung cho hệ sinh thái: Pydantic models + package I/O +
validator cấp schema của **Open Lesson Package v0.1**. `lessonforge` ghi package
theo hợp đồng này, `EduEvals` đọc và chấm trên chính hợp đồng này — không bên nào
tự định nghĩa lại định dạng.

Chưa publish lên PyPI. Hai repo kia dùng bằng path dependency cục bộ.

## Cây thư mục package

```
project/
  project.yaml
  sources/source-manifest.json
  sources/extracted/<source_id>.json   (tùy chọn)
  brief.yaml
  claims.json
  artifacts/
    teacher-guide.md    + teacher-guide.meta.json
    student-handout.md  + student-handout.meta.json
    worksheet.md        + worksheet.meta.json
    quiz.json
    answer-key.json
    rubric.json
  provenance.json
  eval/                                (do EduEvals ghi, không bắt buộc)
  build-manifest.json
```

## Cài đặt

```bash
pip install -e ".[dev]"
```

## Sử dụng

```bash
olsvalidate fixtures/valid-minimal
olsvalidate fixtures/invalid-duplicate-id   # exit code 1
```

Trong Python:

```python
from open_lesson_spec import read_package, validate_package, write_package

package = read_package("fixtures/valid-minimal")
results = validate_package("fixtures/valid-minimal")
```

### Source workspace (Milestone 2)

Trước khi có artifact, một workspace chỉ có project/brief/sources/claims —
`init_workspace()` ghi đúng tập file đó (không ghi `artifacts/`, nên
`validate_package()` sẽ còn báo thiếu file cho tới khi `write_package()` chạy).
Nguồn đã ingest/extract (do `lessonforge` làm — xem `lessonforge/src/lessonforge/ingest.py`)
lưu chunk có locator (trang/đoạn) tại `sources/extracted/<source_id>.json`:

```python
from open_lesson_spec import (
    init_workspace, read_source_manifest, write_source_manifest,
    write_extracted_source, resolve_citation, ExtractedSource, SourceChunk,
)

init_workspace(root, project=..., brief=...)

manifest = read_source_manifest(root)
manifest.sources.append(source_entry)
write_source_manifest(root, manifest)

write_extracted_source(root, ExtractedSource(source_id="S1", chunks=[...]))
chunk = resolve_citation(root, "S1", "page 3")  # None nếu locator không khớp
```

### Sửa một block, không ghi lại cả package (Milestone 3)

`write_package()` ghi toàn bộ package cùng lúc. Khi chỉ cần sinh lại đúng một
artifact, dùng các hàm hẹp hơn rồi tính lại hash cho toàn bộ `artifacts/`:

```python
from open_lesson_spec import (
    read_artifact_meta, write_artifact_meta,
    read_provenance, write_provenance,
    recompute_build_manifest,
)

meta = read_artifact_meta(root, "teacher-guide")
meta.approved = True                     # cờ phê duyệt/khoá từng block
write_artifact_meta(root, meta)

provenance = read_provenance(root)
provenance.records.append(new_record)    # giữ nguyên lịch sử, chỉ nối thêm
write_provenance(root, provenance)

recompute_build_manifest(root)           # hash lại mọi file trong artifacts/
```

`ArtifactMeta` (và do đó cờ `approved`) chỉ tồn tại cho ba artifact markdown
`teacher-guide`, `student-handout`, `worksheet`. `quiz.json`, `answer-key.json`
và `rubric.json` là file JSON thuần, không có sidecar `.meta.json`.

## Phạm vi của validate_package

Chỉ các kiểm tra deterministic cấp schema:

| check_id | Bắt lỗi gì |
|---|---|
| `schema.missing_file` | thiếu file bắt buộc trong cây thư mục |
| `schema.invalid_<file>` | file không khớp Pydantic model tương ứng |
| `schema.duplicate_claim_id` | `claim_id` trùng trong `claims.json` |
| `schema.duplicate_question_id` | `question_id` trùng trong `quiz.json` |

Citation resolution (`Citation.source_id` có thật trong `source-manifest.json`
không) và cross-artifact link (`answer-key.json` trỏ tới `question_id` có thật
không) **cố ý không nằm ở đây** — đó là lớp EduEvals xây thêm lên trên nền này.
Fixture `invalid-broken-citation/` và `invalid-answer-orphan/` tồn tại để chốt
ranh giới đó: `expected_error.txt` của chúng ghi `validator=eduevals`, và test
khẳng định `validate_package` **không** báo lỗi.

## Fixtures

`fixtures/` có 1 package hợp lệ và 5 package lỗi có chủ đích, mỗi package lỗi
kèm `expected_error.txt` (`check_id=`, `validator=`, `note=`) để test so khớp
theo mã lỗi thay vì so chuỗi.

## Test

```bash
pytest
```

## Kiến trúc

Xem `../doc/01-kien-truc-va-san-pham/plan-xay-dung-he-sinh-thai.md` (mục 4.1,
mục 5, Giai đoạn A) trong thư mục `AI_foreducation` để biết vị trí của package
này trong Milestone 1.
