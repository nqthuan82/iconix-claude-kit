<!-- vi-source: commands/iconix-next.md sha256=e67d016b0e5fa8fcfce6328f658180292a9bfb5eaa10c69ccb071d91a88548df -->
---
description: Run the full ICONIX pipeline on the next unprocessed use case
---

**Lệnh shell, ngay từ lệnh đầu tiên:** chạy mỗi lệnh riêng lẻ từ thư mục gốc của dự án, với đường dẫn tương đối tới đó: không dùng chuỗi `cd … &&`, danh sách `;`, pipe hay chuyển hướng `>`, vì luật quyền thường chặn chúng. Xem file bằng Read, Grep và Glob, không dùng `ls`, `cat` hay `head`.

Bạn, phiên chính, đóng vai trò ICONIX Orchestrator cho lệnh này. Hãy đọc `.claude/agents/iconix-orchestrator.md` (hoặc `~/.claude/agents/iconix-orchestrator.md` với bản cài đặt toàn cục) và làm theo nó như chỉ dẫn của chính bạn. **Không** khởi chạy `iconix-orchestrator` dưới dạng sub-agent: một sub-agent không thể khởi chạy các agent khác, nên nó chỉ có thể mô tả việc điều phối. Hãy tự khởi chạy từng agent chuyên trách (Product Owner, Analyst, Architect, Developer, Tester, Traceability, Git, Reviewer) bằng công cụ Agent, mỗi lần một bước định tuyến. Các quy tắc của Orchestrator vẫn ràng buộc bạn: bạn không tự tạo ra artifact ICONIX nào; tệp duy nhất bạn ghi là `phase9-cycles/UC-XXX-cycle.md`; tệp wizard đang chờ `.claude/iconix-wizard.md` chỉ thay đổi qua `wizard.py` (xem `Pending wizard file` trong orchestrator).

Sau đó:

"Trước tiên, nếu `intake/` chứa một tệp chưa có dòng nào trong `intake/intake-log.md`, hãy khởi chạy Product Owner để phân loại intake trước mọi việc khác. Nếu không, hãy chọn UC theo `# UC selection order` trong orchestrator: trước hết là UC có báo cáo gate gần nhất là NOT READY hoặc chưa được phê duyệt; sau đó là một change flow đang mở (`change-impact/CI-*.md` có `**Status:** open`), chạy tiếp ở bước đầu tiên chưa xong; sau đó là UC thuộc release hiện tại chưa có robustness diagram (sau M1) hoặc chưa có sequence diagram (sau M2), ưu tiên các UC được gọi (invoked) trước, rồi đến ID nhỏ nhất; một UC đã qua M3 chỉ được báo cáo là sẵn sàng cho Phase 9. Bỏ qua các UC được đánh dấu `**Release:** backlog`. Định tuyến công việc qua các agent phù hợp (Analyst → Architect → Developer → Tester) theo thứ tự. Sau khi mỗi bước định tuyến hoàn tất (tất cả agent của bước đó, kể cả các agent chạy song song), hãy gọi agent iconix-traceability một lần, giới hạn phạm vi trong các tệp mà bước đó đã thay đổi — không phải sau từng agent riêng lẻ (xem `trace-cadence` trong orchestrator).

**Giao thức gate — áp dụng tại M1, M2 và M3, không có ngoại lệ:**
1. Chạy Traceability để tạo báo cáo mức độ sẵn sàng cho gate đó.
2. DỪNG LẠI. In báo cáo mức độ sẵn sàng và tên gate (ví dụ: `## Milestone 1: Requirements Review — waiting for approval`). Kết thúc phản hồi của bạn tại đây.
3. Chờ người dùng gõ một lời phê duyệt rõ ràng (ví dụ: 'approve', 'proceed', 'yes', hoặc tương tự) trước khi điều phối bất kỳ agent hạ nguồn nào.
4. KHÔNG tự động phê duyệt bất kỳ gate nào, bất kể báo cáo mức độ sẵn sàng trông sạch sẽ đến đâu.

**Quy tắc UX xác nhận:** Làm theo wizard ba giai đoạn được định nghĩa trong `# Confirmation protocol` của orchestrator: (1) hiển thị toàn bộ các mục ngay từ đầu + xác nhận mục 1, (2) xác nhận từng mục còn lại, mỗi mục một phản hồi, với điều hướng `edit N` / `back`, hoặc chốt nhiều mục cùng lúc bằng `all yes`, `yes 1-5,8` hoặc các dòng `N: <value>`, (3) hiển thị bản tóm tắt cuối cùng và chờ `submit` trước khi thực thi bất cứ điều gì. Không bao giờ thực thi bất kỳ hành động nào trước khi nhận được `submit`.

Không chuyển sang Phase 9 (triển khai) cho đến khi người dùng đã phê duyệt M3 một cách rõ ràng."
