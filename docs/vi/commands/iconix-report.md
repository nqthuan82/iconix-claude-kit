<!-- vi-source: commands/iconix-report.md sha256=75e8d3600bc9793e70e626bb9df9b5dce6222ac82a9d0b14807e7956a5e1ef15 -->
---
description: "Build the ICONIX progress report: one HTML page with each use case's steps, approvals and artifacts, in English and Vietnamese."
argument-hint: "[UC-ID ...] [--lang en|vi] [--out <file>] [--no-content] [--no-svg]"
---

Tạo báo cáo tiến độ bằng script; không gọi agent và không sửa artifact nào.

1. Chạy `python3 .claude/scripts/progress_report.py $ARGUMENTS` từ thư mục gốc dự án (dùng `python` hoặc `py` khi không có `python3`). Các UC ID trong `$ARGUMENTS` đặt sau `--uc`. Không có Python thì nói rõ và dừng.
2. Từ JSON script in ra, cho biết đường dẫn trang (mặc định `iconix-progress.html`, installer đã đưa vào .gitignore) và mỗi UC một dòng: ID và bước hiện tại (`done`, `backlog`, hoặc ID bước như `p91`).
3. Nói một lần rằng trang hiển thị file của nhánh đang checkout (nhánh `git` ở đầu trang).

Trang hiển thị gì: bảng tổng quan (UC × bước: yêu cầu và use case, M1, thiết kế sơ bộ, M2, thiết kế chi tiết và test, M3, 9.1–9.4) và, với UC được chọn, các bước của nó dạng luồng. Dưới các bước là hai vòng thay đổi của trang state machine: **thay đổi yêu cầu** (các báo cáo `change-impact/CI-*.md` có dòng "Changed artifact" nêu UC, đang mở hoặc đã đóng) và **phân loại bug** (`reviews/REVIEW-*-bug-*.md` và `bug-reports/` nêu UC, Type 1 hoặc Type 2, hoặc chưa phân loại); một vòng thay đổi đang mở trở thành bước hiện tại của UC. Bước đã xong mở ra các artifact cùng nội dung (Markdown được hiển thị; PlantUML thành SVG khi tìm thấy Java và plantuml.jar, nếu không thì hiện mã nguồn). Mỗi artifact được so với commit của báo cáo gate được duyệt gần nhất của UC: không đổi, đã sửa (kèm diff), mới, hoặc artifact đã duyệt bị sửa (màu đỏ). Bước chưa tới bị làm mờ và không mở được. Trạng thái chỉ lấy từ `milestone-reports/` (`## Dispositions`), `phase9-cycles/` và git, nên script chạy được cả với dự án làm bằng kit bản cũ; gate nào không tìm thấy ghi nhận duyệt sẽ hiện "đã xong (không thấy ghi nhận duyệt)" khi đã có công việc ở bước sau. Giao diện chuyển được giữa tiếng Anh và tiếng Việt; nội dung artifact hiển thị nguyên văn. Link như `iconix-progress.html#uc=<UC-ID>&step=m3&lang=vi` mở thẳng một bước.

Dự án chưa cài bản kit này có thể chạy script từ thư mục kit: `python <kit>/scripts/progress_report.py --root <project>`.
