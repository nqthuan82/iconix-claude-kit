<!-- vi-source: commands/iconix-impact.md sha256=322c44950ca8bb9da6efd9eead087c3fb0b0b5c6582cf3b4f6751ce72e993039 -->
---
description: "Analyze downstream impact of changing an upstream artifact. Usage: /iconix-impact REQ-042 (or a UC, RB, SD or ADR ID)"
argument-hint: "<ARTIFACT-ID>"
---

Gọi agent iconix-traceability với đối số: $ARGUMENTS

Yêu cầu agent này tạo một báo cáo tác động thay đổi, liệt kê mọi artifact hạ nguồn (UC, RB, SD, CLS, TC) phụ thuộc vào $ARGUMENTS, sắp xếp theo phạm vi ảnh hưởng, với một RB, SD hoặc ADR thì đánh dấu là thay đổi thiết kế (`# Change impact analysis`), và lưu báo cáo thành `change-impact/CI-<date>.md` (template `change-impact-template.md`; thêm `-r2`, `-r3` khi tên đã có). Báo cáo là hồ sơ của change flow, không phải artifact ICONIX: vẫn ghi báo cáo dù phần phân tích không sửa gì khác. Không sửa REQ, UC, RB, SD, class model hay TC nào — chỉ phân tích.
