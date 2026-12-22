<!-- vi-source: commands/iconix-metrics.md sha256=abd971872e28838abb97489f85e5b0891e4717b72ad4b2ba50b7322c909d2fd5 -->
---
description: "Produce an ICONIX metrics snapshot (markdown + JSON) for the project. Audit-friendly. Snapshot-based; reads current artifact state and git history."
argument-hint: "[trend]   # optional: also produce a trend report comparing to the prior snapshot"
---

Gọi agent iconix-metrics với: $ARGUMENTS

Agent cần:

1. Đọc phần `metrics:` của `iconix.config.yaml` (giá trị mặc định nếu thiếu: `enabled: true, output_dir: metrics, retention: 12, git_history_window: 12 months`). Nếu `enabled: false`, từ chối và yêu cầu người dùng bật nó lên.
2. Chạy phép tính snapshot (thuật toán đầy đủ được mô tả trong `agents/iconix-metrics.md`):
   - Thông lượng (số UC theo phase, số REQ, số bug)
   - Thời gian chu kỳ (các khoảng M1→M2→M3→merge lấy từ git log)
   - Chất lượng (tỷ lệ gate thất bại, phát hiện drift, kết quả chạm đồng thời, mức độ chỉn chu của traceability)
   - Tuân thủ quy trình (% UC qua tất cả các gate, % độ phủ trace-comment, % REQ có UC, % NFR có ADR)
3. Tạo hai tệp đi theo cặp:
   - `metrics/snapshot-<today>.md` (từ `templates/metrics-snapshot-template.md`) — dễ đọc cho con người, thuận tiện cho kiểm toán
   - `metrics/snapshot-<today>.json` (tuân theo `templates/metrics-schema.json`, schema v1.0) — máy đọc được
4. Nếu `$ARGUMENTS` là `trend`: tạo thêm `metrics/trend-<today>.md` so sánh snapshot mới với snapshot gần nhất trước đó. Hiển thị mức chênh lệch kèm emoji chỉ hướng (✅ đang cải thiện, ⚠️ đang xấu đi, ➖ không đổi).
5. Sau khi ghi, xóa các cặp `metrics/snapshot-*.{md,json}` cũ hơn `metrics.retention` (mặc định 12). In ra những tệp đã bị xóa.
6. In bản tóm tắt gọn trong một màn hình ra terminal: các con số chính về thông lượng / chu kỳ / chất lượng + số lượng điểm chặn + đường dẫn tệp tới các artifact mới.

Không sửa đổi bất kỳ thư mục nào khác. Không sửa đổi artifact ICONIX, mã nguồn hoặc lịch sử git. Agent chỉ được đọc đối với mọi thứ ngoại trừ `metrics/`.

Nếu dự án có ít hơn khoảng 5 UC, agent cần nêu rõ rằng số mẫu thời gian chu kỳ quá nhỏ để tổng hợp có ý nghĩa. Nếu các UC có trước quy ước commit v0.9.5 (không có commit gắn thẻ phase), chúng bị loại khỏi mẫu thời gian chu kỳ — chú thích cuối của snapshot báo cáo số lượng này.
