<!-- vi-source: commands/iconix-docs.md sha256=a54f03a94d39d584ea68958e9bb4f00b5dc49a2974858bdc58d4eead31f41958 -->
---
description: "Generate user-facing documentation from ICONIX artifacts. Usage: /iconix-docs user|dev|api|release|ops [UC-ID|all]"
argument-hint: "<type> [scope]"
---

Gọi agent iconix-docs với các đối số: $ARGUMENTS

Các loại được hỗ trợ:
- `user` — hướng dẫn cho người dùng cuối (docs/user-guide/)
- `dev` — tài liệu làm quen cho lập trình viên (docs/dev-guide/)
- `api` — tài liệu tham chiếu API (docs/api/)
- `release` — ghi chú phát hành (docs/releases/)
- `ops` — runbook vận hành / SRE (docs/ops/)

Phạm vi là tùy chọn: một UC-ID cụ thể (ví dụ: `UC-017`) hoặc `all`.

Agent phải:
- Chuyển đổi, không sao chép, các artifact nguồn
- Trích dẫn các artifact nguồn trong một chú thích ở chân trang để phục vụ truy vết
- Không đưa ID nội bộ vào tài liệu dành cho người dùng cuối
- Cập nhật docs/index.md với liên kết đến các trang mới
