<!-- vi-source: commands/iconix-impact.md sha256=b6a2d6bed77cedc4c5ed8882cc0c3c8eced7a6ecb298ad8d8a5fca12b2a1dc62 -->
---
description: "Analyze downstream impact of changing an upstream artifact. Usage: /iconix-impact REQ-042 (or a UC, RB, SD, ADR, BR or NFR ID)"
argument-hint: "<ARTIFACT-ID>"
---

Gọi agent iconix-traceability với đối số: $ARGUMENTS

Yêu cầu agent này tạo một báo cáo tác động thay đổi, liệt kê mọi artifact hạ nguồn (UC, RB, SD, CLS, TC) phụ thuộc vào $ARGUMENTS, sắp xếp theo phạm vi ảnh hưởng (với một BR hoặc NFR thì bắt đầu từ các UC áp dụng nó), với một RB, SD hoặc ADR thì đánh dấu là thay đổi thiết kế (`# Change impact analysis`), và lưu báo cáo thành `change-impact/CI-<date>.md` (template `change-impact-template.md`; thêm `-r2`, `-r3` khi tên đã có). Báo cáo là hồ sơ của change flow, không phải artifact ICONIX: vẫn ghi báo cáo dù phần phân tích không sửa gì khác. Không sửa REQ, UC, RB, SD, class model hay TC nào — chỉ phân tích.
