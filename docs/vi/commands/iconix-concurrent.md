<!-- vi-source: commands/iconix-concurrent.md sha256=5c5776c72d66d4941b3f99144a59537c2533a9e85538ad97c32d4ef3ad1b7a01 -->
---
description: "Detect class- and container-level conflicts between in-flight use cases (UCs on open feature branches or unpromoted DRAFTs). Advisory by default."
argument-hint: "[<UC-ID>]   # optional: focus the report on conflicts involving this UC"
---

Gọi agent iconix-traceability ở **chế độ phát hiện chạm đồng thời (concurrent-touch detection)** với: $ARGUMENTS

Agent cần tuân theo quy trình `# Concurrent touch detection` của nó:

1. Đọc phần `concurrent_check:` trong `iconix.config.yaml`. Nếu thiếu, dùng mặc định `enabled: true, block_on_high_conflict: false, detect_boundaries: true, detect_db_containers: true`.
2. Xác định các UC đang triển khai dở dang:
   - Các nhánh `feature/UC-XXX-*` đang mở (qua `git branch -r --list 'origin/feature/UC-*'`)
   - Các artifact DRAFT chưa được promote trong `use-cases/`, `robustness/`, `sequence/`
   - Các UC đã qua M2 nhưng chưa có PR Implementation nào được merge
3. Với mỗi UC đang triển khai dở dang, xây dựng bản đồ chạm class (Bước 2); sau đó tổng hợp trên toàn bộ các UC để xếp hạng các class nóng — mọi class bị ≥3 UC chạm tới, xếp hạng theo số lần ghi (Bước 3).
   - Phân tích các robustness diagram để trích xuất các class được tham chiếu (entity, controller)
   - Đối chiếu với `class-model.puml` để xác định các operation / attribute được thêm vào (ghi, ghi lại tên cụ thể) so với các tham chiếu không thay đổi (đọc)
   - Với các thao tác chạm tới cơ sở dữ liệu, phân tích `container-mapping/` để xác định các thao tác ghi vào DB container
4. Nạp các xung đột đã được chấp nhận trước đó từ `change-impact/CT-*.md` (90 ngày gần nhất) và `git log --grep="CT-ACCEPT"` — xây dựng một tập đã chấp nhận với khóa là bộ `(UC-A, UC-B, class-or-resource)`.
5. Với mỗi cặp UC đang triển khai dở dang, phân loại các điểm chạm chung:
   - **HIGH** — trùng tên operation/attribute (cùng một tên được cả hai UC thêm vào); hoặc controller trùng tên; hoặc cả hai cùng ghi vào một DB container
   - **MEDIUM** — cả hai cùng ghi vào một class nhưng thêm các operation khác nhau (không trùng tên); hoặc một bên ghi, một bên đọc
   - **LOW** — cả hai đều đọc (mang tính thông tin)
   - **[ACCEPTED]** — xung đột HIGH đã được chấp nhận trước đó; hiển thị để minh bạch, không tính vào số lượng HIGH đang hoạt động
6. Nếu `$ARGUMENTS` là một UC-ID, lọc báo cáo chỉ còn các xung đột liên quan đến UC đó.
7. Tạo `change-impact/CT-<today>.md` từ `templates/concurrent-touch-template.md` (hoặc bản sao đã cài đặt của nó tại `docs/iconix/templates/`).
8. In bản tóm tắt: số lượng xung đột HIGH đang hoạt động / HIGH đã chấp nhận / MEDIUM / LOW + số lượng điểm nóng HIGH / MEDIUM, kèm một dòng giới thiệu ngắn cho mỗi xung đột HIGH đang hoạt động và mỗi điểm nóng HIGH.
9. Nếu `block_on_high_conflict: true` và tồn tại xung đột HIGH **đang hoạt động**, thoát với mã khác 0 (để CI thất bại). Các xung đột đã chấp nhận không gây ra mã thoát khác 0.

Không sửa đổi code, artifact hay nhánh. Agent Architect là bên giải quyết chính thức — khuyến nghị `/iconix-next` nếu các xung đột HIGH cần được giải quyết về mặt kiến trúc trước khi promote M2.

Kiểm tra này cũng được agent Traceability chạy tự động tại gate M2; lệnh này là lối tắt theo yêu cầu giữa phase.
