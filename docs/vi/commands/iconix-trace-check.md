<!-- vi-source: commands/iconix-trace-check.md sha256=1ab4ae93cb714557c574a3ae2a6cc7d22462154cf199c0c30ed8bd3873bec29d -->
---
description: "Run the ICONIX traceability validator locally — same checks as the CI merge-gate."
argument-hint: "[<base-ref>]"
---

Gọi agent iconix-git với: $ARGUMENTS

Agent cần:

1. Đọc `iconix.config.yaml` `git.integration_branch` (thay `{release}` bằng `project.current_release`) và `git.default_branch` (mặc định là `main` nếu thiếu). Base branch là integration branch nếu đã đặt, nếu không thì là default branch.
2. Xác định base ref:
   - Nếu `$ARGUMENTS` không rỗng, dùng nó làm base ref.
   - Nếu không, dùng `origin/<base branch>`, hoặc `<base branch>` cục bộ khi không có remote `origin`.
3. Kiểm tra `.ci/validate-traceability.sh` có tồn tại. Nếu không, yêu cầu người dùng chạy lại `iconix-init` (lệnh này sao chép script từ `templates/git-integration/generic/`).
4. Trước khi chạy, xác định ngữ cảnh thực thi:
   - **Ngữ cảnh meta-project** (có `iconix.config.yaml` trong thư mục hiện tại): chạy bình thường — `ARTIFACT_ROOT` bên trong script mặc định là `.` (đúng). Không cần biến môi trường.
   - **Ngữ cảnh service-repo** (không có `iconix.config.yaml` trong CWD, nhưng người dùng đang làm việc trong một repo container bên ngoài): script cần `ICONIX_CONFIG_PATH` trỏ tới meta-project để tìm được các thư mục artifact. Kiểm tra biến môi trường `ICONIX_CONFIG_PATH`. Nếu chưa đặt, nói với người dùng: *"Hãy đặt `ICONIX_CONFIG_PATH=/path/to/meta-project` trước khi chạy — các artifact truy vết nằm trong meta-project, không nằm trong service repo này."*
   Chạy: `ICONIX_CONFIG_PATH=<value> .ci/validate-traceability.sh <base-ref> HEAD` (hoặc không đặt khi ở ngữ cảnh meta-project).
5. Truyền trực tiếp output tới người dùng. Khi thất bại, tóm tắt số vi phạm và nhắc họ file nào cần sửa trước.
6. Mã thoát:
   - 0 → "Traceability gate: PASS — N files checked"
   - 1 → liệt kê các vi phạm, gợi ý cách sửa
   - 2 → lỗi thiết lập (ví dụ: base ref chưa được fetch); yêu cầu người dùng chạy `git fetch origin`

Script chỉ kiểm tra file mã nguồn (`.cs`, `.ts`, `.py`, … — các file dự án, cấu hình và dữ liệu như `.csproj` hay `.json` bị bỏ qua). `--full-scan` bao gồm cả các file chưa được theo dõi (untracked) mà `.gitignore` không loại trừ. Để bỏ qua mã được sinh tự động, liệt kê các glob trong `.traceignore` ở thư mục gốc của dự án (mỗi dòng một glob, dùng `#` cho chú thích).

Không sửa đổi bất kỳ artifact ICONIX hay file mã nguồn nào. Đây là một kiểm tra chỉ đọc.
