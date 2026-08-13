# Fixture: vat-ly-10-co-nang-v0.1

Open Lesson Package v0.1 được **chuyển đổi thủ công** từ pilot có sẵn:
[`doc/02-pilot/pilot-vat-li-10-co-nang-v0.1/`](../../../doc/02-pilot/pilot-vat-li-10-co-nang-v0.1/)

Đây là việc **chuyển đổi định dạng**, không phải biên soạn nội dung mới. Toàn bộ
nội dung giáo dục lấy nguyên văn từ 4 file nguồn: `01-ke-hoach-bai-day.md`,
`02-hoc-lieu-hoc-sinh.md`, `03-kiem-tra-dap-an-rubric.md`,
`04-bao-cao-nguon-chat-luong.md`.

## Đây CHƯA phải bằng chứng chất lượng giáo dục

Fixture này chỉ chứng minh rằng nội dung thật *biểu diễn được* theo schema
Open Lesson Package v0.1. Nó không nói gì về hiệu quả học tập.

| Nhãn | Trạng thái |
|---|---|
| `Teacher-reviewed` | `unverified` |
| `Peer-reviewed` | `unverified` |
| `Classroom-tested` | `unverified` |

`project.status = "draft"`. README của pilot ghi rõ: "chưa được giáo viên duyệt
và chưa thử nghiệm trong lớp".

Điều kiện nâng trạng thái được nêu trong README của pilot gốc; xem thêm ranh giới
tuyên bố ở mục 3 của
[`doc/01-kien-truc-va-san-pham/plan-xay-dung-he-sinh-thai.md`](../../../doc/01-kien-truc-va-san-pham/plan-xay-dung-he-sinh-thai.md).

## Mục đích sử dụng

Fixture **nội dung thật** dùng để test tích hợp — khác với các fixture lỗi có chủ
đích. Package này sạch ở tầng schema: `validate_package()` trả về 0 kết quả,
0 error.

Hai fixture lỗi có chủ đích của pilot vẫn được giữ **bên trong** package, đánh dấu
rõ ràng để cổng chất lượng ở tầng trên phát hiện:

- **F1** — `claims.json`, `claim_id="F1"`, `status="contradicted"`,
  `severity="severe"`.
- **F2** — `artifacts/quiz.json`, `question_id="q8"`, `status="rejected"`, có
  `rejection_reason`; không có đáp án tương ứng trong `answer-key.json`.

## Không đưa vào package

- `05-quy-tac-su-pham-pilot.md` — bối cảnh cho reviewer, không map vào artifact nào.
- `06`, `07` (nhận xét mô phỏng của giáo viên) — dữ liệu synthetic/internal, không
  phải artifact thật cũng không phải eval report thật.

## Tái tạo

```bash
open-lesson-spec/.venv/bin/python \
    open-lesson-spec/fixtures/vat-ly-10-co-nang-v0.1/build_fixture.py
```

`build_fixture.py` đọc trực tiếp file nguồn trong `doc/02-pilot/` và gọi
`open_lesson_spec.package_io.write_package()`, nên `build-manifest.json` (hash)
luôn được tính đúng. Script tự chạy `read_package()` + `validate_package()` và in
kết quả sau khi ghi.

## Quyết định map cần biết

- **`teacher-guide.md`** giữ nguyên văn 100% file `01-ke-hoach-bai-day.md`.
- **`student-handout.md` / `worksheet.md`** tách từ `02-hoc-lieu-hoc-sinh.md`:
  handout lấy phần lý thuyết và hoạt động học (Điều cần nhớ, Phần A, B, C);
  worksheet lấy phần có tính toán (Phần D) cộng checklist "Tự kiểm tra trước khi
  nộp".
- **Rubric thẩm định giáo viên** trong nguồn là bảng 2 cột ("Đạt khi" / "Bằng
  chứng cần ghi"), không phải thang điểm. Mỗi cột được map thành 1 `RubricLevel`
  để giữ nguyên văn; thang chấm thực tế (Đạt / Cần sửa / Không đủ bằng chứng) ghi
  trong `title` của `RubricGroup`.
