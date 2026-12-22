<!-- vi-source: commands/iconix-bug.md sha256=d3e620b0551241d81482f6c9c8d460389e1e83830d4e9a4035bb2886e8b4ea0c -->
---
description: "Triage a bug as Type 1 (code defect) or Type 2 (design defect). Reviewer-only — no fixes."
argument-hint: "<bug description, source path, or UC-ID>"
---

Gọi agent iconix-reviewer ở **chế độ bug-triage** với: $ARGUMENTS

Với các lỗi lớn hơn có stack trace hoặc các bước tái hiện dài, người dùng có thể điền vào `docs/iconix/templates/bug-report-template.md`, lưu nó tại `bug-reports/BUG-<date>-<slug>.md` và truyền đường dẫn đã lưu làm $ARGUMENTS — Reviewer xử lý tệp này như mọi con trỏ nguồn khác.

Reviewer cần tuân theo quy trình `# Bug triage` của mình (sách Ch11 — *Code Review and Model Update*; Top 10 #1: "it's also a Model Update session, not just a Code Review").

1. Ánh xạ $ARGUMENTS tới (các) tệp nguồn bị ảnh hưởng và đọc các chú thích `Traceability:` của chúng để tìm UC-XXX và SD-XXX.
   - Nếu $ARGUMENTS là một UC-ID, hãy bắt đầu từ đó và tìm các tệp nguồn hiện thực nó.
   - Nếu $ARGUMENTS là một đường dẫn nguồn, hãy đọc chú thích truy vết của nó.
   - Nếu $ARGUMENTS là một mô tả dạng văn bản tự do không có con trỏ nguồn, hãy hỏi người dùng một đường dẫn tệp hoặc UC-ID trước khi tiếp tục — không được đoán.
2. Đọc UC và SD được trích dẫn; so sánh code với SD.
3. Phân loại lỗi:
   - **Type 1 — Lỗi hiện thực** — code lệch khỏi một SD đúng. Thiết kế đúng; code sai.
   - **Type 2 — Lỗi thiết kế** — code khớp với SD nhưng hành vi vẫn sai. SD/UC/RB mô tả sai điều cần làm.
4. Tạo một báo cáo review tại `reviews/REVIEW-<today>-bug-<slug>.md` với khối `## Bug triage` chuẩn của agent: loại, artifact gốc, UC bị ảnh hưởng, lý do trong một câu, bước tiếp theo được khuyến nghị.
5. Nêu rõ bước tiếp theo được khuyến nghị:
   - **Type 1** → Developer ở chế độ bug-fix → Tester ở chế độ bug-verification (không artifact ICONIX nào thay đổi; chuỗi truy vết vẫn nguyên vẹn)
   - **Type 2** → `/iconix-impact UC-XXX` → luồng thay đổi REQ (toàn bộ pipeline, giới hạn trong phạm vi ảnh hưởng)
6. Nếu một mẫu lỗi lặp lại xuất hiện trong quá trình triage, hãy bổ sung nó vào `reviews/review-checklist.md` (Ch11 Top 10 #6 — tích lũy các checklist mẫu cho các lần review sau).

Không sửa code hoặc artifact — chỉ triage. Việc sửa Type 1 và luồng thay đổi REQ của Type 2 là các lần gọi riêng biệt, tiếp theo, mà người dùng chạy sau khi chấp nhận kết luận.
