# Verification — Phase 05.6C Part 3

| Hạng mục kiểm tra | Kết quả |
|---|---|
| Hash firmware gốc không đổi | **PASS** — SystemUI.apk = `c4a87e39...1261d`, trùng `inputs.csv` IN-02 |
| Đủ container DEX liên quan | **PASS** — 9/9 SystemUI (classes..classes9) đã extract + baksmali; Launcher kiểm qua jadx (không có smali) |
| Tham chiếu evidence phân giải | **PASS** — 35 dòng, EV-001..EV-035, không trùng ID |
| JSON checklist parse được | **PASS** — `tools/blurnie_knowledge.py validate` → OK |
| ID bắt buộc có đúng một lần | **PASS** — 184/184, không thiếu, không trùng |
| Phụ thuộc phân giải | **PASS** — 0 dependency trỏ ra ngoài |
| Markdown và JSON đồng bộ | **PASS** — mọi ID xuất hiện trong .md, tổng khớp dashboard |
| Liên kết tài liệu cũ còn hiệu lực | **PASS** — không xoá/đổi tên file cũ; chỉ thêm mới |
| Git chỉ chứa tài liệu nghiên cứu | **PASS** — không APK/JAR/DEX/SO/odex/vdex trong commit |
| Không có firmware binary staged | **PASS** — `git ls-files` không có đường dẫn dump/ hay binary |
| Không có kết quả PASS giả | **PASS** — mọi mục UNKNOWN/CHƯA GIẢI đều ghi rõ |

## Ghi chú coverage

- `TaskViewSimulator` **không** có trong SystemUI (0/9 DEX) ⇒ U3 per-frame vẫn mở.
- `setFinishTransactionSupplier` chỉ có định nghĩa ⇒ U5 kết luận nhánh null là hành vi thực tế.
- Plugin SystemUI và thư viện native chưa kiểm kê ⇒ giới hạn ghi trong `systemui/dex-inventory.md`.
