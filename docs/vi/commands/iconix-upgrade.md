<!-- vi-source: commands/iconix-upgrade.md sha256=b2b4870d920b22e999dbdca91d84d9cdb35781d7221c49badcbab128d505ef70 -->
---
description: "Migrate an existing iconix-kit installation to the current version. Auto-applies safe additive changes (folders, config sections with conservative defaults, reference templates, CI files); produces a detect-and-report for project artifacts. Read-only on UCs / source / tests / bug reports."
argument-hint: "[--dry-run] [--from <version>] [--source <kit-path>] [--layers <A,B,C,D,E,F>]"
---

Gọi agent iconix-upgrade với: $ARGUMENTS

Agent cần:

1. Xác định phiên bản kit đích (từ `--source <kit-path>` nếu được cung cấp, nếu không thì từ đường dẫn nguồn kit đã dùng trong lần cài đặt ban đầu). Đọc `CHANGELOG.md` của kit để lấy phiên bản mới nhất và `templates/iconix.config.yaml` để lấy cấu trúc config hiện tại.

2. Phát hiện phiên bản đang được cài đặt của dự án:
   - Đọc trường `kit_version: "X.Y.Z"` trong `iconix.config.yaml` nếu có
   - Nếu không, dùng phát hiện theo heuristic (có `phase9-cycles/` → v0.9.8+; `metrics/` → v0.9.7+; `concurrent-touch-template.md` → v0.9.6+; `.ci/validate-traceability.sh` → v0.9.5+; `bug-report-template.md` → v0.9.4+; v.v.)
   - Nếu `--from <version>` có trong `$ARGUMENTS`, dùng giá trị đó một cách tường minh

3. Tính toán phần chênh lệch và áp dụng (hoặc chạy thử):
   - **Layer A — thư mục:** `mkdir -p` cho mọi thư mục cấu trúc còn thiếu (ví dụ: `metrics/`, `phase9-cycles/`)
   - **Layer B — các section config:** thêm các section còn thiếu vào `iconix.config.yaml` với **giá trị mặc định thận trọng** (mọi công tắc boolean mới đều mặc định là `false`, kể cả khi template gốc của kit đặt `true`); `kit_version` được đặt ở cuối, chỉ khi Layer F đã đồng bộ
   - **Layer C — template tham chiếu:** làm mới các file trong `docs/iconix/templates/`; cảnh báo trước khi ghi đè bất kỳ bản sao nào người dùng đã chỉnh sửa (cân nhắc hậu tố `.backup`)
   - **Layer D — artifact của dự án:** **CHỈ PHÁT HIỆN** — không bao giờ sửa UC, RB, SD, file mã nguồn, test hay báo cáo lỗi; đưa các phát hiện vào báo cáo
   - **Layer E — CI / tích hợp git:** áp dụng dựa trên `git.provider` (github / azure-devops / generic); không ghi đè các file workflow CI đã có (thay vào đó cảnh báo về drift)
   - **Layer F — các tệp kit:** so sánh agent, command, script và `.ci/validate-traceability.sh` đã cài với kit; nếu có tệp khác, hiển thị lệnh `iconix-init --force` và dừng cho tới khi người dùng chạy nó (hoặc trả lời `run`). `kit_version` chỉ được đặt thành phiên bản đích khi chúng khớp.

4. Tạo `upgrades/upgrade-<from>-to-<to>-<today>.md` từ `templates/upgrade-report-template.md`. Các section: Đã tự động áp dụng / Đã phát hiện, cần xem xét / Đề xuất thay đổi config / Hành động thủ công được khuyến nghị / Ghi chú rollback.

5. In tóm tắt ra terminal: từ→đến, số lượng theo từng layer, 3 hành động thủ công quan trọng nhất, đường dẫn tới báo cáo đầy đủ.

Nếu `$ARGUMENTS` có `--dry-run`, thực hiện toàn bộ phân tích nhưng không áp dụng gì — chỉ ghi báo cáo. Hữu ích để xem trước.

Nếu `$ARGUMENTS` có `--layers <list>` (tập con các giá trị `A,B,C,D,E,F`, phân tách bằng dấu phẩy), chỉ giới hạn phần chênh lệch ở các layer đó. Mặc định: tất cả các layer. Các tổ hợp hữu ích:
- `--dry-run --layers D` — xem trước chỉ phát hiện (quét CI theo lịch)
- `--layers A,B` — chỉ thiết lập cấu trúc (thư mục + config); bỏ qua template, artifact, CI
- `--layers A,B,C,D` — mọi thứ trừ CI (khi CI được xử lý riêng)

Nếu phiên bản phát hiện được cũ hơn v0.9.0, từ chối và yêu cầu người dùng chạy `iconix-init` mới thay thế. Phạm vi nâng cấp được hỗ trợ là từ v0.9.0 trở về sau.

Nếu không tìm thấy `iconix.config.yaml` ở thư mục gốc của dự án, từ chối kèm thông báo rõ ràng — xem Step 1a của agent để biết quy tắc xử lý. Agent nâng cấp chỉ hoạt động trên các dự án đã cài đặt; các ví dụ của kit (`iconix.config.example.yaml`) không phải là đích hợp lệ.

Không sửa bất kỳ artifact nào của dự án. Cam kết an toàn của agent là: chạy `/iconix-upgrade` không thể làm hỏng các UC, mã nguồn, test hay báo cáo lỗi do bạn tạo ra.
