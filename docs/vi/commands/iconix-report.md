<!-- vi-source: commands/iconix-report.md sha256=6562e5f73ca40c4c273165f4ce7c362c8fd9d9be24ee888133b49428342221ae -->
---
description: "Build the ICONIX progress report: one HTML page with each use case's steps, approvals and artifacts, in English and Vietnamese."
argument-hint: "[UC-ID ...] [--lang en|vi] [--out <file>] [--no-content] [--no-svg] [--translate <lang>]"
---

Tạo báo cáo tiến độ bằng script; không gọi agent và không sửa artifact nào. `--translate` là bước duy nhất không phải script (xem cuối trang).

1. Chạy `python3 .claude/scripts/progress_report.py $ARGUMENTS` từ thư mục gốc dự án (dùng `python` hoặc `py` khi không có `python3`). Các UC ID trong `$ARGUMENTS` đặt sau `--uc`; bỏ `--translate <lang>` ra (xử lý ở cuối). Không có Python thì nói rõ và dừng.
2. Từ JSON script in ra, cho biết đường dẫn trang (mặc định `iconix-progress.html`, installer đã đưa vào .gitignore) và mỗi UC một dòng: ID và bước hiện tại (`done`, `backlog`, hoặc ID bước như `p91`).
3. Nói một lần rằng trang hiển thị file của nhánh đang checkout (nhánh `git` ở đầu trang).

Trang hiển thị gì: bảng tổng quan (UC × bước: yêu cầu và use case, M1, thiết kế sơ bộ, M2, thiết kế chi tiết và test, M3, 9.1–9.4) và, với UC được chọn, các bước của nó dạng luồng. Dưới các bước là hai vòng thay đổi của trang state machine: **thay đổi yêu cầu** (các báo cáo `change-impact/CI-*.md` có dòng "Changed artifact" nêu UC, đang mở hoặc đã đóng) và **phân loại bug** (`reviews/REVIEW-*-bug-*.md` và `bug-reports/` nêu UC, Type 1 hoặc Type 2, hoặc chưa phân loại); một vòng thay đổi đang mở trở thành bước hiện tại của UC. Thêm hai ô: **chạm đồng thời** (các báo cáo `change-impact/CT-*.md` liệt kê UC trong `## In-flight UCs`, cùng các quyết định `CT-ACCEPT-NNN` nêu nó; xong khi M2 của UC được duyệt) và **chuyển lên Architect** (Phase 9: cycle log ghi chạm giới hạn số vòng, verdict `BLOCK MERGE`, hoặc một lần chuyển lên trong iteration log). Orchestrator tự tạo trang trước mỗi lần duyệt gate và trước khi xác nhận merge ở 9.4. Bảng thứ hai liệt kê mỗi vòng thay đổi và mỗi bug thành một dòng riêng, với các bước riêng: một báo cáo change-impact (`CI-*.md`) đi qua Đầu vào → Phân tích ảnh hưởng → M1 (bỏ qua với thay đổi thiết kế) → M2 → M3 → Đóng, trong đó các gate chạy lại là báo cáo gate của các UC bị ảnh hưởng trong khoảng thời gian của báo cáo (từ commit đầu tiên đến commit đóng nó) và lý do đóng có thể nêu các gate đã chạy lại; một bug đi qua Báo cáo bug → Phân loại, rồi Type 1: 9.3 → 9.2 → 9.4 (từ nhánh git, merge và review kiểm tra bản sửa) hoặc Type 2: báo cáo change-impact trích nó → Closure. Mở một vòng sẽ thấy artifact theo từng bước và các artifact vòng đó đã sửa, kèm diff. Bước nào file không đủ để xác định thì hiện "không xác định". Bước đã xong mở ra các artifact cùng nội dung (Markdown được hiển thị; PlantUML thành SVG khi tìm thấy Java và plantuml.jar, nếu không thì hiện mã nguồn). Mỗi artifact được so với commit của báo cáo gate được duyệt gần nhất của UC: không đổi, đã sửa (kèm diff), mới, hoặc artifact đã duyệt bị sửa (màu đỏ). Bước chưa tới bị làm mờ và không mở được. Trạng thái chỉ lấy từ `milestone-reports/` (`## Dispositions`), `phase9-cycles/` và git, nên script chạy được cả với dự án làm bằng kit bản cũ; gate nào không tìm thấy ghi nhận duyệt sẽ hiện "đã xong (không thấy ghi nhận duyệt)" khi đã có công việc ở bước sau. Giao diện chuyển được giữa tiếng Anh và tiếng Việt; nội dung artifact hiển thị nguyên văn, hoặc bản dịch khi có (xem bên dưới), kèm nút quay về bản gốc. Link như `iconix-progress.html#uc=<UC-ID>&step=m3&lang=vi` mở thẳng một bước.

Dự án chưa cài bản kit này có thể chạy script từ thư mục kit: `python <kit>/scripts/progress_report.py --root <project>`.

## Bản dịch (chỉ khi `$ARGUMENTS` có `--translate <lang>`)

Trang hiển thị bản dịch của một artifact bên cạnh bản gốc khi có `translations/<lang>/<đường dẫn artifact>`. Script không bao giờ dịch; bạn dịch, và chỉ khi được yêu cầu:

1. Chạy `python3 .claude/scripts/progress_report.py --translate-list <lang>` (kèm các UC ID sau `--uc`, nếu có). Mặc định chỉ liệt kê những gì người review đọc (use case, requirement, feature, analysis note, edge case, ADR, glossary, báo cáo change-impact, review, báo cáo bug); `--only <thư mục>...` chọn thư mục khác, `--only all` lấy tất cả (test matrix, test plan, báo cáo gate và TC rất lớn). Script in các artifact Markdown và `.feature` được chọn chưa có bản dịch (`missing`) hoặc có bản dịch cũ hơn bản gốc (`stale`), và `tokens_estimate`.
2. Cho người dùng biết số file và ước tính token, rồi hỏi trước khi dịch. Việc dịch tốn plan của người dùng.
3. Ghi mỗi bản dịch vào đường dẫn `out` mà danh sách đưa ra. Chỉ dịch phần văn. Giữ nguyên: ID, ID trong tiêu đề, đường dẫn file, khối code, inline code, PlantUML, từ khóa Gherkin, cấu trúc bảng và link. Không thêm, bớt hay diễn đạt lại nội dung. Bản gốc vẫn là căn cứ, và bạn không sửa nó.
4. Chạy `python3 .claude/scripts/progress_report.py --translate-stamp <lang> <đường dẫn>...` với các đường dẫn artifact. Script ghi sha256 của bản gốc vào dòng đầu mỗi bản dịch, để trang đánh dấu bản dịch "cũ" khi bản gốc đổi.
5. Tạo lại trang (bước 1 ở trên, không có `--translate`).

Giữ `translations/` trong git cùng các artifact: đó là tài liệu review, không phải output build.
