<!-- vi-source: commands/iconix-pr.md sha256=cdf50ff8004605bff5625345bdf94079a5ff125daeb7dd92ae1b24e47ae87ee3 -->
---
description: "Open a phase-appropriate pull request for the current branch (GitHub or Azure DevOps; generic providers print the suggested URL)."
argument-hint: "[draft|ready] [--reviewers <user1,user2>]"
---

Gọi agent iconix-git với: $ARGUMENTS

Agent cần:

1. Đọc mục `git:` trong `iconix.config.yaml`. Nếu mục này thiếu hoặc `git.provider` chưa được đặt, hãy từ chối và yêu cầu người dùng bổ sung (đồng thời đề nghị làm việc này bằng cách chạy lại `iconix-init` hoặc sửa thủ công).
2. Xác định branch hiện tại và kiểm tra tên của nó theo quy ước trong `docs/iconix/templates/git-integration/branch-conventions.md` (do `iconix-init` cài đặt). Từ chối các branch không mang ID artifact (ví dụ: `place-bet` không có `UC-XXX`); một batch branch `requirements/<release>-<slug>` thì mang release thay cho ID và chỉ được mở PR M1.
3. Xác định phase hiện tại bằng cách kiểm tra diff so với base branch (`git.integration_branch` với `{release}` đã được điền vào, nếu không có thì dùng `git.default_branch`); khi không có remote `origin`, Git agent đề nghị merge cục bộ `--no-ff` (cần người dùng xác nhận) thay cho PR:
   - `requirements/` + `use-cases/` + `domain-model/` ban đầu → **M1**
   - `robustness/` + `domain-model/` đã tinh chỉnh + `container-mapping/` + `adrs/` → **M2**
   - `sequence/` + `class-model/` + `test-cases/` + `test-plan/` → **M3**
   - `src/` + `tests/` → **Implementation**
   - Hỗn hợp → từ chối và yêu cầu người dùng tách các commit.
4. Mở một PR nháp bằng template tương ứng (`m1.md` / `m2.md` / `m3.md` / `implementation.md`) qua `git.pr_cli` đã cấu hình:
   - `gh` (GitHub) → `gh pr create --draft --title <title> --body-file <template>`
   - `az` (Azure DevOps) → `az repos pr create --draft --title <title> --description-from-file <template>`
   - `none` / generic → in ra lệnh push branch và URL PR được gợi ý; không tạo PR.
   - **Chế độ multi-repo (chỉ ở phase Implementation):** nếu bất kỳ container nào trong `iconix.config.yaml` có trường `path:`, hãy giao cho thuật toán `### Multi-repo Implementation PRs` của Git agent — thuật toán này mở một PR cho mỗi `path:` riêng biệt (của các container bị ảnh hưởng) cộng thêm một PR cho meta-project, và báo cáo tất cả các URL. Các phase M1/M2/M3 luôn là single-repo (các artifact ICONIX chỉ nằm trong meta-project).
5. Thêm tham chiếu work item (nếu `git.work_item_prefix` không rỗng) vào mô tả PR.
6. Nếu `$ARGUMENTS` có `ready`, đánh dấu PR là sẵn sàng để review sau khi tạo.
7. Nếu `$ARGUMENTS` có `--reviewers <list>`, đặt danh sách reviewer được yêu cầu qua CLI.
8. In ra URL PR và một dòng tóm tắt về PR vừa mở.

Không sửa đổi các artifact ICONIX. Không force-push. Không vượt qua cơ chế bảo vệ branch.

Nếu gate của milestone chưa được xác thực, hãy khuyến nghị người dùng chạy `/iconix-status` trước; không chặn PR (gate chạy trong CI), nhưng đưa cảnh báo vào nội dung PR.
