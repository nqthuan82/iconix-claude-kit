<!-- vi-source: commands/iconix-migrate.md sha256=f90eff0a931e85a2d2c1842b4af9e328e02f5cec9989f23b41c0b8ac654b0b75 -->
---
description: "Reverse-engineer ICONIX artifacts from an existing codebase. Usage: /iconix-migrate [path-or-module]"
argument-hint: "<path or module, or 'all' for whole repo>"
---

Gọi agent iconix-migration với phạm vi: $ARGUMENTS

Agent sẽ chạy quy trình migration gồm 7 phase:
1. Khảo sát mã nguồn (điểm vào, phân lớp, stack)
2. Trích xuất class model (bản nháp class-model.puml)
3. Trích xuất sequence diagram (mỗi điểm vào một diagram)
4. Tổng hợp robustness diagram (kiểm tra theo các quy tắc ICONIX)
5. Bản nháp use case (định dạng hai cột với các dấu [VERIFY])
6. Ánh xạ độ bao phủ kiểm thử
7. Báo cáo handoff nêu rõ điều gì được suy luận và điều gì được quan sát

Mọi artifact được dịch ngược đều có tiền tố `DRAFT` cho đến khi được con người xem xét.

Cảnh báo người dùng ngay từ đầu: các artifact được dịch ngược là bản nháp, không
tương đương với artifact ICONIX của dự án làm mới từ đầu. Ý định nghiệp vụ, NFR và
các alternate course ẩn cần có đầu vào từ con người.
