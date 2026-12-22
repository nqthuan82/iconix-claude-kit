<!-- vi-source: commands/iconix-review.md sha256=f71980cc08f5b38cf73c0944632fa28d9600979b772a6103102d1e387a13da5d -->
---
description: "Run an ICONIX review on current changes. Checks code vs sequence diagrams, class model, and traceability."
---

Gọi agent iconix-reviewer. Yêu cầu agent này:

1. Chạy `git diff` (hoặc xem các commit gần đây) để xác định các tệp đã thay đổi trong `src/` và `tests/`
2. Với mỗi tệp đã thay đổi, tìm chú thích truy vết của tệp (`UC-XXX | RB-XXX | SD-XXX`) và nạp các artifact được tham chiếu
3. Kiểm tra drift: các phương thức trong mã so với các thông điệp trên sequence diagram, các lớp trong mã so với class model
4. Kiểm tra các gợi ý NFR từ `nfr-annotations/UC-XXX-nfr.md` cho mỗi UC bị tác động
5. Tạo báo cáo review tại `reviews/REVIEW-<today>-<scope>.md` kèm khuyến nghị: BLOCK MERGE | REQUEST CHANGES | APPROVE WITH NOTES | APPROVE

Không sửa đổi bất kỳ mã nào — chỉ review.
