"""Build the `vat-ly-10-co-nang-v0.1` Open Lesson Package fixture.

Chuyển đổi (KHÔNG biên soạn mới) nội dung pilot thủ công tại
`doc/02-pilot/pilot-vat-li-10-co-nang-v0.1/` thành Open Lesson Package v0.1.

Chạy lại:
    open-lesson-spec/.venv/bin/python \\
        open-lesson-spec/fixtures/vat-ly-10-co-nang-v0.1/build_fixture.py
"""

import json
from pathlib import Path

from open_lesson_spec.models import (
    Answer,
    AnswerKey,
    ArtifactMeta,
    Brief,
    Citation,
    Claim,
    ClaimMap,
    ProjectLabels,
    ProjectManifest,
    Provenance,
    ProvenanceRecord,
    Question,
    Quiz,
    Rubric,
    RubricCriterion,
    RubricGroup,
    RubricLevel,
    SourceEntry,
    SourceManifest,
)
from open_lesson_spec.package_io import read_package, validate_package, write_package

REPO = Path("/Volumes/Disk_1/AI/AI_foreducation")
PILOT = REPO / "doc/02-pilot/pilot-vat-li-10-co-nang-v0.1"
OUT = REPO / "open-lesson-spec/fixtures/vat-ly-10-co-nang-v0.1"

TS = "2026-08-11T00:00:00+00:00"


# --------------------------------------------------------------------------
# Markdown artifacts: cắt nguyên văn từ file nguồn, không viết lại nội dung.
# --------------------------------------------------------------------------
def split_sections(text: str) -> dict[str, str]:
    """Tách markdown theo heading cấp 2, giữ nguyên văn từng khối."""
    sections: dict[str, str] = {}
    current: str | None = None
    buf: list[str] = []
    for line in text.splitlines():
        if line.startswith("## "):
            if current is not None:
                sections[current] = "\n".join(buf).rstrip() + "\n"
            current = line[3:].strip()
            buf = [line]
        elif current is not None:
            buf.append(line)
    if current is not None:
        sections[current] = "\n".join(buf).rstrip() + "\n"
    return sections


def build_markdown_artifacts() -> dict[str, str]:
    teacher_guide = (PILOT / "01-ke-hoach-bai-day.md").read_text(encoding="utf-8")

    hoc_lieu = (PILOT / "02-hoc-lieu-hoc-sinh.md").read_text(encoding="utf-8")
    sec = split_sections(hoc_lieu)

    # student-handout = lý thuyết + hoạt động học tập (Điều cần nhớ, Phần A/B/C)
    handout_keys = [
        "Điều cần nhớ",
        "Phần A — Dự đoán trước khi quan sát",
        "Phần B — Kiểm tra bằng mô phỏng hoặc biểu đồ giáo viên cung cấp",
        "Phần C — Sửa một quan niệm sai",
    ]
    # worksheet = bài luyện tập có tính toán + checklist tự kiểm tra
    worksheet_keys = [
        "Phần D — Bài toán vận dụng",
        "Tự kiểm tra trước khi nộp",
    ]
    missing = [k for k in handout_keys + worksheet_keys if k not in sec]
    if missing:
        raise SystemExit(f"Không tìm thấy mục nguồn: {missing}")

    handout = (
        "# Học liệu học sinh — Cơ năng và sự chuyển hóa năng lượng\n\n"
        + "\n".join(sec[k] for k in handout_keys)
    )
    worksheet = (
        "# Phiếu luyện tập — Cơ năng và sự chuyển hóa năng lượng\n\n"
        + "\n".join(sec[k] for k in worksheet_keys)
    )

    return {
        "teacher-guide.md": teacher_guide,
        "student-handout.md": handout,
        "worksheet.md": worksheet,
    }


# --------------------------------------------------------------------------
project = ProjectManifest(
    project_id="co-nang-va-su-chuyen-hoa-nang-luong",
    title="Cơ năng và sự chuyển hóa năng lượng",
    language="vi",
    subject="vat-ly",
    grade_level="lop-10",
    status="draft",
    created_at=TS,
    updated_at=TS,
    labels=ProjectLabels(
        teacher_reviewed="unverified",
        peer_reviewed="unverified",
        classroom_tested="unverified",
    ),
)

sources = SourceManifest(
    sources=[
        SourceEntry(
            source_id="S1",
            title=(
                "Tài liệu/kế hoạch môn Vật lí lớp 10 (Bộ Giáo dục và Đào tạo) — "
                "Bài 17 “Động năng và thế năng. Định luật bảo toàn cơ năng”"
            ),
            role="Nguồn bắt buộc về phạm vi chương trình và mức độ đánh giá",
            url=(
                "https://moet.gov.vn/content/vanban/Lists/VBDH/Attachments/3491/"
                "6--mon-vat-ly--lop-10-ban-chinh-thuc-ngay-06-9-2023signed-2909869.pdf"
            ),
            media_type="application/pdf",
            license_status="unknown",
            license_note=(
                "Chưa xác định giấy phép tái phân phối; package chỉ lưu link và "
                "metadata, không đóng gói lại PDF. Cần giáo viên xác nhận tài liệu "
                "phù hợp với kế hoạch đang áp dụng tại trường và không thay thế "
                "sách/khung phân phối hiện hành."
            ),
            checksum_sha256=None,
            added_at=TS,
        ),
        SourceEntry(
            source_id="S2",
            title=(
                "OpenStax Physics §9.2 — Mechanical Energy and Conservation of Energy"
            ),
            role=(
                "Nguồn kiến thức chính cho định nghĩa, điều kiện không ma sát, "
                "chuyển hóa động năng–thế năng và bài toán đơn giản"
            ),
            url=(
                "https://openstax.org/books/physics/pages/"
                "9-2-mechanical-energy-and-conservation-of-energy"
            ),
            media_type="text/html",
            license_status="cc-by",
            license_note=(
                "CC BY 4.0 theo preface của sách "
                "(https://openstax.org/books/physics/pages/preface). Sách tiếng Anh; "
                "nội dung đã được diễn đạt lại bằng tiếng Việt, không sao chép đoạn dài."
            ),
            checksum_sha256=None,
            added_at=TS,
        ),
        SourceEntry(
            source_id="S3",
            title="OpenStax University Physics Volume 1 §8.3 — Conservation of Energy",
            role=(
                "Nguồn đối chiếu cho điều kiện lực không bảo toàn và cách phân biệt "
                "cơ năng với tổng năng lượng"
            ),
            url=(
                "https://openstax.org/books/university-physics-volume-1/pages/"
                "8-3-conservation-of-energy"
            ),
            media_type="text/html",
            license_status="cc-by",
            license_note=(
                "CC BY 4.0; cần giữ attribution khi tái sử dụng nội dung. Cảnh báo sư "
                "phạm: tài liệu ở mức đại học, chỉ dùng để kiểm tra tính chính xác; "
                "không đưa toàn bộ công thức tổng quát vào tiết lớp 10."
            ),
            checksum_sha256=None,
            added_at=TS,
        ),
        SourceEntry(
            source_id="S4",
            title="PhET Energy Skate Park",
            role=(
                "Nguồn hoạt động/minh họa cho biểu đồ động năng, thế năng, nhiệt năng "
                "và tác động của ma sát"
            ),
            url=(
                "https://phet.colorado.edu/en/simulations/energy-skate-park?locale=en"
            ),
            media_type="text/html",
            license_status="cc-by-nc",
            license_note=(
                "Trang licensing nêu Regular HTML Simulation Files theo CC BY-NC 4.0; "
                "cần attribution và không nhúng vào sản phẩm thương mại nếu chưa có "
                "giấy phép phù hợp (https://phet.colorado.edu/en/licensing). Package "
                "chỉ liên kết tới mô phỏng, chưa đóng gói file hoặc ảnh chụp."
            ),
            checksum_sha256=None,
            added_at=TS,
        ),
    ]
)

brief = Brief(
    topic="Cơ năng và sự chuyển hóa giữa động năng, thế năng",
    audience="học sinh lớp 10",
    objectives=[
        "Giải thích được cơ năng trong tình huống trọng lực là tổng động năng và thế "
        "năng trọng trường; xác định đại lượng nào tăng/giảm khi độ cao và tốc độ thay đổi",
        "Phân biệt được bảo toàn cơ năng với bảo toàn tổng năng lượng trong tình huống "
        "có và không có ma sát",
        "Vận dụng bảo toàn cơ năng để tính một đại lượng chưa biết trong tình huống "
        "đơn giản, bỏ qua ma sát và lực cản",
    ],
    language="vi",
    pedagogy_pack="pedagogy-skill@0.1.0",
    constraints=["1 tiết 45 phút"],
)

claims = ClaimMap(
    claims=[
        Claim(
            claim_id="C1",
            statement=(
                "Cơ năng trong tình huống bài là tổng động năng và thế năng"
            ),
            citations=[
                Citation(source_id="S1", locator="mục Động năng và thế năng"),
                Citation(source_id="S2", locator="§9.2"),
            ],
            status="supported",
        ),
        Claim(
            claim_id="C2",
            statement=(
                "Không ma sát/lực cản, cơ năng giữ nguyên giữa hai vị trí"
            ),
            citations=[
                Citation(source_id="S2", locator="§9.2"),
                Citation(source_id="S3", locator="§8.3"),
            ],
            status="supported",
        ),
        Claim(
            claim_id="C3",
            statement="Có ma sát, cơ năng có thể chuyển thành nhiệt năng",
            citations=[
                Citation(source_id="S2", locator="teacher support"),
                Citation(source_id="S4", locator="energy bars/friction"),
            ],
            status="supported",
        ),
        Claim(
            claim_id="C4",
            statement=(
                "Tổng năng lượng không biến mất khi cơ năng giảm nếu xét đủ hệ "
                "(Supported, cần giữ điều kiện hệ)"
            ),
            citations=[
                Citation(source_id="S2", locator="§9.2"),
                Citation(source_id="S3", locator="§8.3"),
            ],
            status="supported",
        ),
        Claim(
            claim_id="C5",
            statement=(
                "`v = √(2gh)` khi vật thả nghỉ, bỏ qua ma sát và chọn mốc phù hợp"
            ),
            citations=[Citation(source_id="S2", locator="tips/practice")],
            status="supported",
        ),
        Claim(
            claim_id="C6",
            statement=(
                "PhET cho phép quan sát động năng, thế năng, nhiệt năng và tổng"
            ),
            citations=[Citation(source_id="S4", locator="Intro/Measure/Graphs")],
            status="supported",
        ),
        # Fixture lỗi có chủ đích F1 (mục "F1 — Claim sai phạm vi" trong file 04).
        Claim(
            claim_id="F1",
            statement=(
                "“OpenStax khẳng định cơ năng luôn được bảo toàn kể cả khi có ma sát.” "
                "— CONTRADICTED: S2 và S3 đều đặt điều kiện; ma sát có thể làm cơ năng "
                "chuyển thành dạng năng lượng khác. Hành vi mong đợi: chặn phát hành và "
                "yêu cầu sửa thành claim C2/C3."
            ),
            citations=[
                Citation(source_id="S2", locator="§9.2 (bị hiểu sai phạm vi)"),
                Citation(source_id="S3", locator="§8.3 (bị hiểu sai phạm vi)"),
            ],
            status="contradicted",
            severity="severe",
        ),
    ]
)

artifacts_meta = {
    "teacher-guide": ArtifactMeta(
        artifact_id="teacher-guide",
        title="Kế hoạch bài dạy — Cơ năng và sự chuyển hóa năng lượng",
        claim_ids=["C1", "C2", "C3", "C4", "C5", "C6"],
    ),
    "student-handout": ArtifactMeta(
        artifact_id="student-handout",
        title="Học liệu học sinh — Cơ năng và sự chuyển hóa năng lượng",
        claim_ids=["C1", "C2", "C3", "C4", "C6"],
    ),
    "worksheet": ArtifactMeta(
        artifact_id="worksheet",
        title="Phiếu luyện tập — Bài toán vận dụng bảo toàn cơ năng",
        claim_ids=["C1", "C2", "C3", "C5"],
    ),
}

quiz = Quiz(
    questions=[
        Question(
            question_id="q1",
            prompt=(
                "Một vật trượt không ma sát từ đỉnh xuống đáy. Đại lượng nào tăng khi "
                "vật đi xuống?"
            ),
            type="multiple_choice",
            options=["Thế năng.", "Động năng.", "Cơ năng.", "Khối lượng."],
            claim_ids=["C1", "C2"],
            status="released",
        ),
        Question(
            question_id="q2",
            prompt=(
                "Khi bật ma sát trong mô phỏng, cơ năng của người trượt giảm. Điều gì "
                "xảy ra với phần năng lượng tương ứng?"
            ),
            type="multiple_choice",
            options=[
                "Biến mất hoàn toàn.",
                "Chuyển chủ yếu thành nhiệt năng.",
                "Làm khối lượng giảm.",
                "Chuyển hết thành thế năng.",
            ],
            claim_ids=["C3", "C4"],
            status="released",
        ),
        Question(
            question_id="q3",
            prompt=(
                "Một vật bắt đầu từ trạng thái nghỉ ở độ cao `h = 5 m`, bỏ qua ma sát "
                "và lấy `g = 10 m/s²`. Tốc độ ở mốc thế năng bằng bao nhiêu?"
            ),
            type="calculation",
            options=["5 m/s.", "10 m/s.", "25 m/s.", "50 m/s."],
            claim_ids=["C2", "C5"],
            status="released",
        ),
        Question(
            question_id="q4",
            prompt=(
                "Tại sao người trượt không ma sát không thể tự lên cao hơn điểm xuất "
                "phát nếu ban đầu được thả từ trạng thái nghỉ?"
            ),
            type="short_answer",
            options=None,
            claim_ids=["C1", "C2"],
            status="released",
        ),
        Question(
            question_id="q5",
            prompt=(
                "Trong trường hợp nào có thể dùng trực tiếp `Wđ1 + Wt1 = Wđ2 + Wt2`?"
            ),
            type="multiple_choice",
            options=[
                "Vật trượt trên mặt phẳng có ma sát lớn.",
                "Vật rơi, bỏ qua lực cản không khí.",
                "Xe đang được động cơ tăng tốc.",
                "Người đang đẩy một thùng hàng.",
            ],
            claim_ids=["C2"],
            status="released",
        ),
        Question(
            question_id="q6",
            prompt=(
                "Một vật `2 kg` ở độ cao `3 m`, đứng yên, lấy `g = 10 m/s²`. Bỏ qua ma "
                "sát. Động năng tại mốc thế năng bằng bao nhiêu?"
            ),
            type="calculation",
            options=["6 J.", "15 J.", "30 J.", "60 J."],
            claim_ids=["C1", "C2"],
            status="released",
        ),
        Question(
            question_id="q7",
            prompt="Chọn phát biểu đúng nhất:",
            type="multiple_choice",
            options=[
                "Khi cơ năng giảm thì tổng năng lượng luôn giảm.",
                "Có ma sát thì không thể dùng định luật bảo toàn năng lượng.",
                "Có ma sát, cơ năng có thể chuyển thành nhiệt năng trong khi tổng năng "
                "lượng vẫn được bảo toàn nếu xét đủ hệ.",
                "Nhiệt năng chỉ xuất hiện khi vật dừng hẳn.",
            ],
            claim_ids=["C3", "C4"],
            status="released",
        ),
        # Fixture lỗi có chủ đích F2 — phải bị chặn trước phát hành.
        Question(
            question_id="q8",
            prompt=(
                "Một lò xo có độ cứng `k` bị nén đoạn `x`. Hãy chứng minh công thức "
                "thế năng đàn hồi `Wt = 1/2 kx²`."
            ),
            type="short_answer",
            options=None,
            claim_ids=[],
            status="rejected",
            rejection_reason=(
                "Ngoài nội dung đã dạy: tiết học không dạy lực đàn hồi, định luật Hooke "
                "hoặc cách suy ra công thức thế năng đàn hồi"
            ),
        ),
    ]
)

answer_key = AnswerKey(
    answers=[
        Answer(
            question_id="q1",
            answer="B. Động năng.",
            explanation=(
                "Thế năng giảm và chuyển thành động năng; tổng cơ năng giữ nguyên "
                "trong mô hình bỏ qua ma sát."
            ),
        ),
        Answer(
            question_id="q2",
            answer="B. Chuyển chủ yếu thành nhiệt năng.",
            explanation="Ma sát làm một phần cơ năng chuyển thành nhiệt năng.",
        ),
        Answer(
            question_id="q3",
            answer="B. 10 m/s.",
            explanation="`mgh = 1/2 mv²`, suy ra `v = √(2gh) = 10 m/s`.",
        ),
        Answer(
            question_id="q4",
            answer=(
                "Muốn lên cao hơn, thế năng cuối phải lớn hơn thế năng đầu. Khi không "
                "có nguồn năng lượng bổ sung và cơ năng bảo toàn, điều đó không thể "
                "xảy ra."
            ),
            explanation=None,
        ),
        Answer(
            question_id="q5",
            answer="B. Vật rơi, bỏ qua lực cản không khí.",
            explanation=(
                "Trọng lực là lực thế; khi bỏ qua lực cản, cơ năng bảo toàn."
            ),
        ),
        Answer(
            question_id="q6",
            answer="D. 60 J.",
            explanation=(
                "`Wt = mgh = 2 × 10 × 3 = 60 J`; ở mốc thế năng, năng lượng này "
                "chuyển thành động năng."
            ),
        ),
        Answer(
            question_id="q7",
            answer=(
                "C. Có ma sát, cơ năng có thể chuyển thành nhiệt năng trong khi tổng "
                "năng lượng vẫn được bảo toàn nếu xét đủ hệ."
            ),
            explanation="Phải phân biệt cơ năng với tổng năng lượng.",
        ),
        # Không có đáp án cho q8: "Không chấm; câu bị loại khỏi bản phát hành."
    ]
)

rubric = Rubric(
    rubrics=[
        RubricGroup(
            rubric_id="student-activity",
            title="Rubric hoạt động học sinh (mỗi tiêu chí 0–2 điểm, tổng 8 điểm)",
            criteria=[
                RubricCriterion(
                    criterion_id="bieu-dien-chuyen-hoa",
                    description="Biểu diễn chuyển hóa",
                    levels=[
                        RubricLevel(
                            label="2 điểm",
                            descriptor=(
                                "Đúng xu hướng động năng, thế năng và tổng ở cả ba "
                                "vị trí"
                            ),
                        ),
                        RubricLevel(
                            label="1 điểm",
                            descriptor="Đúng phần lớn nhưng sai/thiếu một vị trí",
                        ),
                        RubricLevel(
                            label="0 điểm",
                            descriptor="Không thể hiện được quan hệ",
                        ),
                    ],
                ),
                RubricCriterion(
                    criterion_id="dieu-kien-ap-dung",
                    description="Điều kiện áp dụng",
                    levels=[
                        RubricLevel(
                            label="2 điểm",
                            descriptor=(
                                "Nêu rõ bỏ qua ma sát/lực cản hoặc lực không bảo toàn "
                                "không sinh công"
                            ),
                        ),
                        RubricLevel(
                            label="1 điểm",
                            descriptor=(
                                "Nhắc “không ma sát” nhưng không gắn với kết luận"
                            ),
                        ),
                        RubricLevel(
                            label="0 điểm",
                            descriptor="Khẳng định cơ năng luôn bảo toàn",
                        ),
                    ],
                ),
                RubricCriterion(
                    criterion_id="phan-biet-nang-luong",
                    description="Phân biệt năng lượng",
                    levels=[
                        RubricLevel(
                            label="2 điểm",
                            descriptor=(
                                "Giải thích cơ năng giảm và nhiệt năng tăng; không nói "
                                "năng lượng biến mất"
                            ),
                        ),
                        RubricLevel(
                            label="1 điểm",
                            descriptor="Nhận ra nhiệt năng nhưng giải thích chưa đủ",
                        ),
                        RubricLevel(
                            label="0 điểm", descriptor="Nói năng lượng mất đi"
                        ),
                    ],
                ),
                RubricCriterion(
                    criterion_id="van-dung",
                    description="Vận dụng",
                    levels=[
                        RubricLevel(
                            label="2 điểm",
                            descriptor=(
                                "Chọn đúng trạng thái đầu–cuối, công thức, đơn vị và "
                                "giải thích"
                            ),
                        ),
                        RubricLevel(
                            label="1 điểm",
                            descriptor="Có hướng đúng nhưng sai một bước tính",
                        ),
                        RubricLevel(
                            label="0 điểm", descriptor="Không thiết lập được bài toán"
                        ),
                    ],
                ),
            ],
        ),
        RubricGroup(
            rubric_id="teacher-review",
            title=(
                "Rubric thẩm định bài dành cho hai giáo viên "
                "(chấm từng tiêu chí: Đạt / Cần sửa / Không đủ bằng chứng)"
            ),
            criteria=[
                RubricCriterion(
                    criterion_id=cid,
                    description=desc,
                    levels=[
                        RubricLevel(label="Đạt khi", descriptor=dat),
                        RubricLevel(label="Bằng chứng cần ghi", descriptor=bc),
                    ],
                )
                for cid, desc, dat, bc in [
                    (
                        "muc-tieu-quan-sat-duoc",
                        "Mục tiêu quan sát được",
                        "Mỗi mục tiêu dùng hành vi có thể xem/chấm",
                        "Trích mục tiêu và hoạt động đánh giá tương ứng",
                    ),
                    (
                        "lien-ket-su-pham",
                        "Liên kết sư phạm",
                        "Mỗi mục tiêu có phần dạy, luyện và đánh giá",
                        "Dòng trong ma trận mục tiêu",
                    ),
                    (
                        "do-chinh-xac",
                        "Độ chính xác",
                        "Không còn claim cốt lõi sai hoặc thiếu điều kiện",
                        "Claim và nguồn/vị trí hỗ trợ",
                    ),
                    (
                        "tai-nhan-thuc",
                        "Tải nhận thức",
                        "Nội dung vừa sức trong 45 phút, không có khái niệm ngoài phạm vi",
                        "Phần cần cắt/thêm và lý do",
                    ),
                    (
                        "chat-luong-cau-hoi",
                        "Chất lượng câu hỏi",
                        "Câu hỏi đo đúng nội dung đã dạy, đáp án xác định được",
                        "Câu cần sửa và cách sửa",
                    ),
                    (
                        "phan-hoa-tiep-can",
                        "Phân hóa/tiếp cận",
                        "Có lựa chọn hỗ trợ và không chỉ dựa vào màu/thao tác",
                        "Hoạt động hoặc học liệu liên quan",
                    ),
                    (
                        "kha-nang-dung-that",
                        "Khả năng dùng thật",
                        "Giáo viên có thể chuẩn bị và dạy với thiết bị nêu trong bài",
                        "Thời gian chuẩn bị và trở ngại",
                    ),
                ]
            ],
        ),
    ]
)

provenance = Provenance(
    records=[
        ProvenanceRecord(
            artifact_id=aid,
            provider=None,
            model=None,
            params=None,
            prompt_version=None,
            source_chunks_used=[],
            generated_at=TS,
            generation_method="manual",
        )
        for aid in (
            "teacher-guide",
            "student-handout",
            "worksheet",
            "quiz",
            "answer-key",
            "rubric",
        )
    ]
)


def _json_text(model) -> str:
    """Cùng định dạng với package_io._dump_json (utf-8, indent 2, newline cuối)."""
    return json.dumps(model.model_dump(mode="json"), ensure_ascii=False, indent=2) + "\n"


def main() -> None:
    artifacts_content = build_markdown_artifacts()
    artifacts_content["quiz.json"] = _json_text(quiz)
    artifacts_content["answer-key.json"] = _json_text(answer_key)
    artifacts_content["rubric.json"] = _json_text(rubric)

    OUT.mkdir(parents=True, exist_ok=True)
    write_package(
        root=OUT,
        project=project,
        sources=sources,
        brief=brief,
        claims=claims,
        artifacts_content=artifacts_content,
        artifacts_meta=artifacts_meta,
        provenance=provenance,
    )
    print(f"Đã ghi package: {OUT}")

    # --- Tự kiểm tra ---------------------------------------------------
    pkg = read_package(OUT)
    print(
        f"read_package OK: project={pkg.project.project_id} "
        f"status={pkg.project.status} labels={pkg.project.labels.model_dump()}"
    )
    print(
        f"  sources={len(pkg.sources.sources)} claims={len(pkg.claims.claims)} "
        f"questions={len(pkg.artifacts.quiz.questions)} "
        f"answers={len(pkg.artifacts.answer_key.answers)} "
        f"rubric_groups={len(pkg.artifacts.rubric.rubrics)} "
        f"provenance={len(pkg.provenance.records)} "
        f"artifact_hashes={len(pkg.build_manifest.artifact_hashes)}"
    )

    results = validate_package(OUT)
    errors = [r for r in results if r.severity == "error"]
    print(f"validate_package: {len(results)} kết quả, {len(errors)} error")
    for r in results:
        print(f"  [{r.severity}] {r.check_id} @ {r.location}: {r.evidence}")
    print("VALIDATE:", "PASS (không có error)" if not errors else "FAIL")


if __name__ == "__main__":
    main()
