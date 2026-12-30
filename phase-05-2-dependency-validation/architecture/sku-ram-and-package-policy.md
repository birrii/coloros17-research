# Kiểm toán RAM, SKU (`app_v2.xml`) & Chính sách gói (`com.oplus.blur`)

> **Phase:** 05.2 — Dependency Resolution & Capability Validation
> **Mục tiêu:** Đối chiếu sâu `/my_stock/etc/config/app_v2.xml`, giải quyết mâu thuẫn RAM (`8 GB` vs `"6 GB class"`), tách biệt 10 trạng thái vòng đời gói/dịch vụ, và rà soát nghiêm ngặt `F-4.04` / `F-4.05` mà **không** suy đoán cơ chế nội bộ thiếu trace.

---

## 1. Kiểm toán `/my_stock/etc/config/app_v2.xml`

### 1.1 Bằng chứng trực tiếp và đối chiếu chéo 4 build

Trên `RMX3943` (Phase 04 `F-4.01`, `evidence-log.md:115-116`, tệp 31 dòng / 1,608 bytes — **chỉ đoạn trích được lưu trong repo, toàn văn chưa được commit**):
```xml
<app version="1.0">
  <disable pkg="com.android.contacts" priority="10"/>
  ...
  <del_disable pkg="com.heytap.wallet" priority="10" name="GlobalWallet.apk"/>
  ...
  <disable pkg="com.oplus.beaconlink" priority="10" memory="4"/>
  ...
  <disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>
  ...
</app>
```

So sánh trực tiếp với 3 file `app_v2.xml` đầy đủ có sẵn trong `phase-02-configuration-discovery/source-acquisition/external_dumps/`:

| Build | Hồ sơ (`my_stock.type`) | Số rule | Có `<disable pkg="com.oplus.blur">`? | Rule có `memory=` | Có `<enable>`? |
|---|---|---|---|---|---|
| `RMX3943` (ColorOS 17) | `GDPR_realme-Light` | 31 dòng | **CÓ (`priority="10" memory="4,6,8"`)** | `com.oplus.blur` (`4,6,8`), `com.oplus.beaconlink` (`4`) | Không thấy trong đoạn trích |
| `PMX110` (ColorOS 17) | `domestic_OPPO` | 8 rule | **KHÔNG** | `com.oplus.beaconlink` (`4`) | KHÔNG |
| `CPH2767` (OxygenOS 16) | `export_OnePlus` | 30 rule | **KHÔNG** | Không có | **CÓ** (`compass2` prio `10`, `euicc` prio `6` đi cặp với `disable` prio `10`) |
| `oplus_ossi_dump` (ColorOS 15) | `export_realme-Light` | 30 rule | **KHÔNG** | Không có | KHÔNG |

### 1.2 Giới hạn bằng chứng về parser `app_v2.xml`
- **Review Verdict:** **`NARROWED`** (tồn tại dòng cấu hình & vắng mặt gói trong PMS là `CONFIRMED`; thuật toán parser là `UNRESOLVED`).
- **Chiều ưu tiên (`priority`):** `CPH2767` có cặp `<disable pkg="com.google.android.euicc" priority="10"/>` và `<enable pkg="com.google.android.euicc" priority="6"/>`. Không có bytecode parser trong repo nên **không thể khẳng định** số nhỏ thắng số lớn hay `enable` thắng `disable`.
- **Phân biệt `enable` / `disable` / `del_disable`:** Dựa trên XML, `del_disable` luôn kèm `name="...apk"` (`GlobalWallet.apk`, `Fineasy.apk`, `RMCommEXP.apk`, `RMStoreExp.apk`, `INOnePlusStore.apk`). Ý nghĩa chính xác trong PMS (`UNRESOLVED` khi thiếu mã parser).

---

## 2. Đối chiếu mâu thuẫn RAM (`ro.oplus.memory.size=8` vs `"6 GB class"`)

| Khái niệm RAM | Giá trị trong repo | Nguồn | Trạng thái |
|---|---|---|---|
| **Marketed capacity (thương mại)** | realme 14x 5G có nhiều SKU RAM (6 GB / 8 GB) | Ngữ cảnh phần cứng | Chưa chốt theo serial thiết bị |
| **OEM property (`ro.oplus.memory.size`)** | **`8`** (`ro.oplus.4gb_device=false`) | `findings-index.md:21`, `research.db:occurrences` (từ `prop.txt`) | `CONFIRMED` trong snapshot `prop.txt` |
| **Mô tả Phase 04 `F-4.01`** | **`"6 GB class"`** | `phase-04-runtime/findings.md:28` (văn xuôi, không có output `MemTotal` / `getprop ro.oplus.memory.size` trong `evidence-log.md`) | `CONTRADICTED` với `prop.txt` / cần kiểm chứng |
| **Usable RAM (`/proc/meminfo` `MemTotal`)** | **Không có trong repo** | — | **`UNRESOLVED`** |
| **Virtual RAM expansion (`nandswap`)** | `persist.sys.oplus.nandswap=true`, `cfg=4,6,10`, `swapsize=10` | `system-properties.md:55` | `CONFIRMED` (props); **ảnh hưởng tới parser `app_v2.xml` là `UNRESOLVED`** |
| **OEM bucket trong `app_v2.xml`** | `memory="4,6,8"` | `evidence-log.md:116` (`S1i`) | `CONFIRMED` |

### Điều gì BẤT BIẾN vs CHƯA GIẢI QUYẾT?
- **Bất biến:** Dù thiết bị là **6 GB** hay **8 GB** vật lý, **cả hai giá trị đều nằm trong tập `memory="4,6,8"`**. Do đó kết luận `com.oplus.blur` bị rule này khớp không đổi trên cả hai giả thuyết RAM.
- **Chưa giải quyết:** Không biết (a) máy chạy Phase 04 có đúng là máy 8 GB (`prop.txt`) hay bản 6 GB khác, (b) parser `app_v2.xml` đọc `ro.oplus.memory.size` hay làm tròn `MemTotal`, và (c) `nandswap` có từng cộng vào phép phân loại hay không.

---

## 3. Rà soát 10 trạng thái của `com.oplus.blur` & Xem xét lại `F-4.04` / `F-4.05`

| # | Trạng thái | Kết quả trên `RMX3943` | Nguồn | Review Verdict |
|---|---|---|---|---|
| 1 | **File presence** | Có `/system_ext/priv-app/BlurService/BlurService.apk` (1,221,953 B + `oat/`), nhãn SELinux `u:object_r:system_file:s0` | `S1f/S1g/S1i` | `CONFIRMED` |
| 2 | **Scan acceptance** | Bị loại ở bước quét/cài (hoặc bởi `app_v2.xml`, hoặc yếu tố chưa thấy — parser chưa có trong repo) | `S1f–S1i`, `F-4.01` | `NARROWED` |
| 3 | **Package registration (PMS)** | Vắng mặt: `pm path com.oplus.blur` rỗng, `dumpsys package` → `Unable to find package`, `pm list packages -u` rỗng (119 gói `/system_ext` khác có mặt) | `S1f/S1g` | `CONFIRMED` |
| 4 | **Per-user installation** | Thử nghiệm `pm install -r` vào `/data/app` thành công (`uid=10382`, sau đó đã hoàn tác) | `S1k` | `CONFIRMED` |
| 5 | **Enabled state** | Bản `/data/app` báo `enabled=true` | `S1k` (`pm query-services`) | `CONFIRMED` |
| 6 | **Component resolution (`exported`)** | Manifest AXML gốc: `exported=true`; sau khi cài vào `/data/app`: `pm query-services` báo **`exported=false`** | `S1j`, `S1k` | `CONFIRMED` (trạng thái quan sát) / **`UNRESOLVED` (cơ chế)** |
| 7 | **Service startup** | Không có tiến trình `com.oplus.blur` hay service nào chạy lúc bình thường | `S0.2`, `S1d`, `S1l` | `CONFIRMED` |
| 8 | **Authorization / Permissions** | Service yêu cầu `oplus.permission.OPLUS_COMPONENT_SAFE`; APK yêu cầu `READ_FRAME_BUFFER` (`signature|privileged`), `com.oplus.permission.safe.{PROTECT,POWER,APP_MANAGER}`, `INTERACT_ACROSS_USERS_FULL`; ký v2/v3 (không có v1) | `F-4.05`, `S1j` | `CONFIRMED` (manifest) |
| 9 | **Successful binding** | Stock: `Unable to start service ... : not found`. Bản `/data/app`: `SecurityException: Not allowed to bind to service` | `S1f/S1g`, `S1l` | `CONFIRMED` |
| 10 | **Rendering output** | `backgroundBlurRadius=0` ở 160/160 layer trong snapshot `anim_level=3` | `S0.2`, `S1d` | `CONFIRMED` (snapshot tại mức `3`, không suy rộng cho mọi cảnh/mọi backend) |

### Đánh giá phản biện `F-4.04` (Không kết luận vội "PMS rewrite")
- **Phase 04 `F-4.04` nói:** *"a data-app copy of the service is forced `exported=false` by the platform/OEM policy... There is no flag, appop or `pm` command that can promote a data-app service to exported."*
- **Điểm mạnh đã kiểm chứng:** `F-4.04` **không** chỉ dựa vào `SecurityException` — bước `S1k` có kết quả trực tiếp từ `pm query-services -a com.oplus.BlurService` cho thấy `exported=false` dù AXML gốc là `exported=true` và `seinfo=platform:targetSdkVersion=37`.
- **Điểm bị `NARROWED` / `UNRESOLVED`:**
  1. Không có mã nguồn/smali của `PackageManagerService` hay class OPlus nào trong repo chứng minh **chính xác đoạn code nào** đổi `exported=true` thành `false` (chỉ có thể nói hiện tượng `exported=false` xảy ra trên bản cài `/data/app`, **chưa** có trace quyết định để quy kết tên class "PMS rewrite").
  2. Chữ ký nền tảng (`seinfo=platform`) một mình **không** tự động cấp quyền `privileged` hay chứng minh toàn bộ mô hình quyền (`READ_FRAME_BUFFER` là `signature|privileged`, cần privapp-permissions allowlist/vị trí priv-app).
  3. Nghiên cứu chỉ quan sát kiến trúc, **không** thử nghiệm vượt qua kiểm soát truy cập hay hạ cấp bảo mật.

---

## 4. Các giải thích thay thế đã kiểm tra cho lỗi lookup rỗng

| Giải thích thay thế | Bằng chứng | Kết luận |
|---|---|---|
| Lỗi nhãn SELinux của `BlurService.apk` | `S1i`: nhãn bình thường `u:object_r:system_file:s0` | `CONTRADICTED` |
| APK bị hỏng hoặc thiếu file | `S1f/S1g/S1j`: 1,221,953 B, có `oat/`, AXML và chữ ký v2/v3 hợp lệ, cài tay `/data/app` thành công | `CONTRADICTED` |
| Toàn bộ `/system_ext` không được quét | `S1f/S1g`: 119 gói `/system_ext` khác cài bình thường | `CONTRADICTED` |
| Chỉ bị disable per-user (`pm disable-user`) | `S1f/S1g`: `pm list packages -u` vẫn rỗng | `CONTRADICTED` |
| Bị loại do `app_v2.xml` (`memory="4,6,8"`) | `S1i` + `PMX110`/`CPH2767`/`oplus_ossi_dump` đều không có rule `com.oplus.blur` | `CONFIRMED` (nguyên nhân chính có bằng chứng mạnh nhất; vẫn cần parser bytecode để đạt mức 100% tuyệt đối) |
