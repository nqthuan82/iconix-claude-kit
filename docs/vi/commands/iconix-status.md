<!-- vi-source: commands/iconix-status.md sha256=c8472575b3e7137786c4344ac5c51020a6146a897b81e713cc881ab3d65d37e8 -->
---
description: Show ICONIX project status and milestone readiness
---

Gọi agent iconix-traceability. Yêu cầu nó tạo một báo cáo trạng thái chỉ đọc gồm các phần sau — không tạo hoặc sửa đổi bất kỳ artifact nào:

## 0. Release hiện tại

Đọc `project.current_release` từ `iconix.config.yaml` và trường `**Release:**` của mọi `use-cases/*.md` (để trống được tính là release hiện tại). Mỗi UC một hàng, nhóm theo: **release hiện tại** trước, sau đó là **backlog**, rồi đến mọi release khác.

| UC | Tiêu đề | Release | RB | SD | TC | Gate gần nhất | Bước tiếp theo |
|---|---|---|---|---|---|---|---|

- **RB / SD / TC:** ID khi artifact tồn tại, nếu không thì `—`.
- **Gate gần nhất:** file `milestone-reports/M*.md` mới nhất có `Scope` liệt kê UC đó: tên file của nó, kết luận cho UC (hàng `## Verdict per UC`, nếu không có thì dòng Recommendation) và `approved` khi một hàng `## Dispositions` ghi nhận sự phê duyệt của người dùng; `—` khi không có báo cáo nào liệt kê UC đó.
- **Bước tiếp theo:** bước mà `# UC selection order` trong `.claude/agents/iconix-orchestrator.md` chỉ định cho UC đó (hoàn tất gate đang mở / RB + M2 / SD + M3 / sẵn sàng cho Phase 9); `stub — outside the current release` cho các UC trong backlog. Đánh dấu ★ cho UC mà `/iconix-next` sẽ chọn, và nêu lý do trong một dòng (ví dụ: "được gọi bởi SH-UC-001").

Kết thúc bằng một dòng: `<N> UCs in <release>: <n> need work, <n> ready for Phase 9; <n> in backlog.`

## 1. Kiểm kê artifact

Đếm tất cả artifact theo loại. Đánh dấu mọi artifact thiếu artifact hạ nguồn được kỳ vọng.

| Loại | Số lượng | Mồ côi / thiếu hụt |
|---|---|---|
| REQ | | |
| UC | | |
| RB | | |
| SD | | |
| CLS | | |
| TC | | |
| ADR | | |
| BR | (EXTRACTED: N, INFERRED: N) — bỏ hàng này khi không có `docs/business-rules.md` | Trích dẫn ADR bị hỏng: N |
| [VERIFY] | Tổng trên tất cả các file DRAFT (UC-DRAFTs + RB-DRAFTs + domain-glossary.md + BDD-DRAFTs + business-rules.md) — bỏ hàng này khi không có file DRAFT nào | File có số lượng cao nhất: `<filename> (N)` |
| Kế hoạch kiểm thử (`test-plan/test-plan-<date>.md`) | có tồn tại không? | — |
| Báo cáo tác động thay đổi (`change-impact/CI-*.md`) | số lượng đang mở | — |

## 2. Độ bao phủ NFR

Từ `iconix.config.yaml` `nfr_catalog`: có bao nhiêu NFR được trích dẫn bởi ≥1 ADR hoặc chú thích ánh xạ container? Liệt kê mọi NFR chưa được bao phủ dưới dạng mồ côi.

## 2b. Độ bao phủ quy tắc nghiệp vụ

Bỏ qua phần này khi không có `docs/business-rules.md`.

Khi có, đọc `docs/business-rules.md` và báo cáo:

- **Tổng số quy tắc:** N — EXTRACTED: N | INFERRED [VERIFY]: N | AMBIGUOUS: N
- **⚠ Các danh mục cần điều tra chưa có ADR bao phủ** (Invariant / Authorization / Transition guard / Workflow / Calculation): N quy tắc — liệt kê các BR-ID. Đây là các ứng viên ADR mà Architect chưa xử lý.
- **Trích dẫn ADR bị hỏng** (kiểm tra Traceability #17): quét `## Context` của mọi `adrs/*.md` để tìm mẫu `BR-\d+`; đối chiếu từng mẫu với `business-rules.md`. Báo cáo: N bị hỏng — liệt kê `ADR-ID cites BR-NNN (not found)`.
- **Quy tắc chưa liên kết** (không UC nào tham chiếu BR-ID này trong `## Business rules cross-reference`): N quy tắc — liệt kê các BR-ID. Điều tra xem có phải tên entity ở Phase 5d không khớp với UC nào hay không.

## 3. Tóm tắt độ bao phủ kiểm thử

Từ `test-matrix.md` (nếu tồn tại):
- Tổng số TC so với số UC có ≥1 TC
- Số TC tự động so với số TC thủ công
- Mọi UC không có TC (yếu tố chặn gate)

## 4. Các báo cáo tác động thay đổi đang mở

Liệt kê mọi file `change-impact/CI-*.md` hiện có. Với mỗi file, ghi chú: REQ nào đã kích hoạt nó, những artifact nào nằm trong phạm vi ảnh hưởng, và pipeline theo phạm vi đã được chạy lại hay chưa.

## 5. Mức độ sẵn sàng của milestone

Chạy các kiểm tra gate M1 / PDR / CDR tiêu chuẩn trong phạm vi trạng thái artifact hiện tại. Báo cáo READY hoặc NOT READY kèm các yếu tố chặn cụ thể.

Đối với M2, đưa kiểm tra BR-NNN #17 vào danh sách yếu tố chặn khi `docs/business-rules.md` tồn tại:
- **Tính toàn vẹn của trích dẫn BR-NNN:** N trích dẫn bị hỏng (ADR trích dẫn BR-ID không có trong `business-rules.md`) — liệt kê từng trích dẫn. Mỗi trích dẫn bị hỏng là một yếu tố chặn M2.

## 6. Hành động tiếp theo được đề xuất

Một bước tiếp theo cụ thể dựa trên trạng thái hiện tại của dự án. Khi bước đó liên quan đến một UC, đó là UC được đánh dấu ★ ở phần 0.
