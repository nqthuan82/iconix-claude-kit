<!-- vi-source: commands/iconix-graphify.md sha256=5717483bebb1f9c5b5e6701f61c72d019dc8d94319deda9563fe91765610b369 -->
---
description: "Bootstrap Graphify integration for the migration agent. Checks install, builds the graph, enables it in iconix.config.yaml."
---

Giúp người dùng bật chế độ có Graphify hỗ trợ cho agent iconix-migration.

Các bước:

1. Kiểm tra xem Graphify đã được cài đặt chưa:
   ```
   graphify --version
   ```
   Nếu chưa được cài đặt, hãy chỉ họ tới hướng dẫn cài đặt tại
   `docs/iconix/templates/graphify-setup.md` rồi dừng lại. Không cài đặt
   các gói toàn cục khi chưa có sự đồng ý rõ ràng.

2. Kiểm tra xem `graphify-out/graph.json` đã tồn tại chưa:
   - Nếu có, báo lại thời điểm tệp được sửa đổi lần cuối và hỏi có cần làm mới không
     (`graphify update .`)
   - Nếu không, hãy hỏi trước khi chạy `graphify .` (lần dựng đầu tiên có thể mất
     vài phút với một repo lớn)

3. Sau khi graph đã được dựng, hãy đọc `graphify-out/GRAPH_REPORT.md` và
   tóm tắt:
   - Tổng số node / edge
   - Phân bố EXTRACTED / INFERRED / AMBIGUOUS
   - Những phát hiện đáng chú ý mà báo cáo nêu ra

4. Cập nhật `iconix.config.yaml`:
   - Đặt `knowledge_graph.enabled: true`
   - Xác minh rằng mọi đường dẫn trong mục `knowledge_graph` khớp với những gì
     `graphify .` thực sự đã tạo ra

5. Gợi ý (không bắt buộc) cấu hình Graphify MCP server trong
   Claude Code để truy vấn trực tiếp — chỉ tới đoạn mã mẫu trong
   `docs/iconix/templates/graphify-setup.md`.

6. Xác nhận bằng cách gợi ý người dùng chạy `/iconix-migrate <small-module>`
   để kiểm chứng rằng chế độ có graph hỗ trợ hoạt động.

Không chạy `pipx install graphifyy` hay bất kỳ lệnh cài đặt nào khác khi chưa có
xác nhận rõ ràng của người dùng. Không commit bất cứ thứ gì.
