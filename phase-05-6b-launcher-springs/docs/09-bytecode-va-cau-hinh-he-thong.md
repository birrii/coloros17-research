# 05.6B / 09 — Bytecode Launcher và hai mục cấu hình hệ thống

## 1. Hình dạng bytecode

| Trường | Giá trị |
|---|---|
| Dex | 6 file, 47.145.608 byte |
| Smali | 39.474 file (classes2–6) |
| Obfuscator | R8, scheme `gda/gdb/gdc…` theo thứ tự khai báo |
| Metadata Kotlin | **còn nguyên** (`compiled from: Xxx.kt`) → dùng để khôi phục tên gốc |
| Debug info | phần lớn còn `.line` (jadx dựng lại được số dòng) |

Vì metadata Kotlin còn, việc ánh xạ `gdc` → `AnimParamResolver.kt` là **chắc chắn**, không phải phỏng đoán. Ngược lại, tên hàm (`gda`, `gdb`…) **không** giữ ngữ nghĩa — mọi kết luận trong báo cáo này dựa trên **thân hàm**, không dựa trên tên.

## 2. Dấu vết "product-specific" trong bytecode

| Vị trí | Nội dung | Ý nghĩa |
|---|---|---|
| `ta.gdc.gda()` | so `b5.f12695gda` với `25811/25861/25862/25863/26871` | 5 mã sản phẩm dùng bảng mở app riêng (`ti.gdc`) |
| `ui.gdg.gda()` | product `24749` + RAM 8 GB → mức 2 | nhánh đặc biệt cho một máy 8 GB |
| `ui.gdc.gdh()` | `jj.gdd.gdk` = feature `com.android.launcher.light_launch_app_animation` | bật đường "light" |
| `ui.gdc.gda()` | `jj.gdd.gdn` = `light_weight_os` ∨ `light_animator` ∨ `ui.gdg.gdk()` | cờ light animation |

RMX3943 **không** thuộc 5 mã trên ⇒ đường mở app dùng `ti.gdb` (1000/600).

## 3. Hằng số chết (không có mã đọc)

| Hằng số | File | Ghi chú |
|---|---|---|
| `ti.gdd.f55574gdi` = `{4000,4000}` | `ti/gdd.java` | không method nào trả về (8/9 mảng được dùng) |
| `ti.gdu.f55722…f55731` (10 mảng) | `ti/gdu.java` | dư lượng từ bản trước |
| `ti.gdn.f55655…f55658` (4 mảng) | `ti/gdn.java` | không dùng |
| `PATH_FILE_APPXML_V2` | `OplusAppConfigManager` | xem mục 4 |

Đây là bằng chứng định lượng rằng OPlus **cắt bớt** tính năng theo máy bằng cách bỏ tham chiếu, không xoá hằng số — nghĩa là bảng số trong dex **không** phản ánh đủ mọi biến thể từng tồn tại.

## 4. ME-01 — `app_v2.xml` được parse thế nào?

**Kết quả: KHÔNG được parse trong bản này.**

- Lớp: `com.android.server.pm.OplusAppConfigManager` (trong `oplus-services.jar`, `classes2.dex`), chuỗi version `Version[1.0.12]`.
- Khai báo: `private static final String PATH_FILE_APPXML_V2 = "/etc/config/app_v2.xml"`.
- **Không có** lệnh `sget-object` nào đọc field này trong toàn bộ lớp 6.380 dòng ⇒ hằng số **chết**.

Đường đọc thật:

| Đường dẫn | Vai trò |
|---|---|
| `/etc/config/app.xml` | file cấu hình chính |
| `/etc/config/*.xml` | quét thư mục (`initAppListLoadPath`, `initBlackAppsLoadPath`) |
| `/etc/disablelist`, `/applist/applist.txt` | danh sách disable |
| `/my_manifest`, `/cust` | biến thể theo vùng/manifest |

Cú pháp XML (`parseAppState` + `parseOneItem`):

- phần tử: `enable`, `disable`, `black`;
- thuộc tính: `pkg`, `name`, `memory`;
- `memory` so với `MemTotal` (`getTotalProcMemInfoGB()` đọc `/proc/meminfo`) — item có thể bị **bỏ qua theo dung lượng RAM**.

Xử lý lỗi: `parseSingleAppConfigXml` bọc `parseAppState` trong `try/catch Exception` → `Slog` → `IoUtils.closeQuietly` → **đi tiếp file sau**. Riêng `parseAppListFromFile` gặp `IOException` thì `printStackTrace()` rồi **rethrow**.

⇒ Trả lời câu hỏi "XML hỏng có làm bootloop không": **không** ở mức parser (lỗi bị nuốt và log). Rủi ro còn lại nằm ở phía gọi `loadAppConfigFromFiles()` (system_server), chưa đọc.

## 5. ME-02 — có ghi đè `exported` không?

**Không tìm thấy bằng chứng** trong `oplus-services.jar`:

| Kiểm tra | Kết quả |
|---|---|
| Chuỗi `setExported` trong `classes3.dex` | 0 |
| Chuỗi `exported` trong `classes2.dex` | 1 file (`BroadcastHelperExtImpl` — broadcast, không phải component) |
| Chuỗi `exported` trong `classes3.dex` | 1 lần, không thuộc PMS |

Giới hạn: `services.jar` (AOSP PMS + hook OPlus) **chưa** được decompile. Nếu có ghi đè `exported`, nó nằm ở đó.
