<!-- vi-source: commands/iconix-promote.md sha256=00ed396dc082baaec36d22f3e0440ae8703956bdcd4e41393a41220613256f57 -->
---
description: "Promote reviewed migration DRAFTs to permanent ICONIX IDs. Run after human review of UC/RB/SD/domain-model/class-model DRAFTs produced by iconix-migration. Invokes the Traceability agent in DRAFT-promotion mode."
argument-hint: "[<DRAFT-slug>|all]   # optional: a specific DRAFT slug to promote, or 'all' for all confirmed DRAFTs"
---

Gọi agent iconix-traceability ở **chế độ thăng cấp DRAFT** với: $ARGUMENTS

Agent chạy quy trình `# DRAFT promotion` của mình, quy trình này gọi script thăng cấp:

```bash
python3 .claude/scripts/promote.py --args "$ARGUMENTS"   # add --dry-run to preview
```

Script thực hiện toàn bộ một cách tất định: quét các DRAFT (giới hạn trong một slug khi `$ARGUMENTS` là một slug, nếu không thì quét tất cả), bỏ qua mọi tệp còn marker `[VERIFY]` chưa được giải quyết (so khớp theo `[VERIFY`, nên `[VERIFY:HIGH]` / `[VERIFY — …]` đều bị phát hiện) và mọi slug đã có trong `ids.registry.md`, gán ID vĩnh viễn (giá trị cao nhất + 1 cho mỗi loại, prefix dự án lấy từ `iconix.config.yaml`), đổi tên tệp, viết lại các ID nội bộ và tham chiếu chéo (giữ nguyên các dòng `Source-container:`), và ghi bổ sung vào registry. Agent trình bày bản tóm tắt (đã thăng cấp / bỏ qua do [VERIFY] / bỏ qua do đã có / đa container) từ JSON của script và tin cậy nó; agent chỉ quay về các bước thủ công trong `docs/iconix/templates/promote-fallback-reference.md` khi không có `python3`.

Sau khi thăng cấp, các artifact đã sẵn sàng cho pipeline ICONIX thông thường. Chạy `/iconix-next` để tiến tới M1. Mọi UC được thăng cấp đều phải qua M1 trước; UC có RB cũng được thăng cấp thì sau đó không cần vẽ RB mới, chỉ cần Analyst kiểm tra RB đó trước Architect và M2.
