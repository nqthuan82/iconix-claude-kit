<!-- vi-source: commands/iconix-impact.md sha256=ba477c58d68eb554796107e75c31fe7d67d504321152ff567ee1129a66822688 -->
---
description: "Analyze downstream impact of changing an upstream artifact. Usage: /iconix-impact REQ-042"
argument-hint: "<ARTIFACT-ID>"
---

Gọi agent iconix-traceability với đối số: $ARGUMENTS

Yêu cầu agent này tạo một báo cáo tác động thay đổi, liệt kê mọi artifact hạ nguồn (UC, RB, SD, CLS, TC) phụ thuộc vào $ARGUMENTS, sắp xếp theo phạm vi ảnh hưởng. Không sửa đổi bất kỳ artifact nào — chỉ phân tích.
