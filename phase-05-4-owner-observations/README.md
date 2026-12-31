# Phase 05.4 — Ghi nhận quan sát mới từ chủ sở hữu (Đóng `ME-10` & Đối chứng `anim_level`)

> **Ngày ghi nhận:** 2026-12-31 (UTC)  
> **Mục đích:** Lưu giữ bằng chứng runtime mới do chủ sở hữu cung cấp mà **không** sửa đổi các tệp đã kiểm toán và băm SHA-256 ở Phase 05.1–05.3 (`main` @ `29888ce`).  
> **Mức bằng chứng:** `owner runtime observation` (dữ liệu do chủ sở hữu gửi trực tiếp từ thiết bị `RMX3943`, không phải phiên kiểm thử tự động hay đối chứng lạnh cùng cảnh).  
> **Chính tả gốc OEM được giữ nguyên:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Đóng khoảng trống `ME-10` — Xác minh RAM vật lý, `anim_level`, và `com.oplus.blur`

### 1.1. Output Termux nguyên văn

```text
~ $ cat /proc/meminfo
MemTotal:        7828580 kB
MemFree:          473004 kB
MemAvailable:    3623228 kB
Buffers:            4208 kB
Cached:          3290016 kB
SwapCached:         4108 kB
Active:          2648584 kB
Inactive:        2350500 kB
Active(anon):     528516 kB
Inactive(anon):  1373828 kB
Active(file):    2120068 kB
Inactive(file):   976672 kB
Unevictable:      182388 kB
Mlocked:          182388 kB
SwapTotal:       7864316 kB
SwapFree:        7038736 kB
Dirty:               348 kB
Writeback:             0 kB
AnonPages:       1884232 kB
Mapped:          1461628 kB
Shmem:             28968 kB
KReclaimable:     185168 kB
Slab:             599484 kB
SReclaimable:     173680 kB
SUnreclaim:       425804 kB
KernelStack:       87584 kB
ShadowCallStack:   22100 kB
PageTables:       134676 kB
SecPageTables:         0 kB
NFS_Unstable:          0 kB
Bounce:                0 kB
WritebackTmp:          0 kB
CommitLimit:    11778604 kB
Committed_AS:   247113744 kB
VmallocTotal:   261087232 kB
VmallocUsed:      337544 kB
VmallocChunk:          0 kB
Percpu:            12544 kB
AnonHugePages:         0 kB
ShmemHugePages:        0 kB
ShmemPmdMapped:        0 kB
FileHugePages:         0 kB
FilePmdMapped:         0 kB
CmaTotal:         475136 kB
CmaFree:               0 kB
IonTotalCache:     11488 kB
IonTotalUsed:      96900 kB
RsvPool:          158072 kB
GPUTotalUsed:      75100 kB
ZramUsed:              0 kB
ShmemSwapped:      18452 kB
UxPool:            98304 kB
Balloon:               0 kB
~ $ getprop persist.sys.oplus.anim_level
3
~ $ pm path com.oplus.blur
~ $
```

### 1.2. Kết luận cập nhật cho `ME-10`

| Hạng mục | Kết quả | Tác động tới các phát hiện trước |
|---|---|---|
| **`MemTotal`** | `7,828,580 kB` (≈ **7.47 GiB**) | **ĐÓNG `ME-10`:** xác nhận thiết bị là lớp **8 GB RAM vật lý**, khớp `ro.oplus.memory.size=8` trong `prop.txt`. **Bác bỏ** ghi chú văn xuôi `"6 GB class"` trong `phase-04-runtime/findings.md` (`F-4.01`). |
| **`SwapTotal` / `ZramUsed`** | `7,864,316 kB` (≈ **7.50 GiB**) / `ZramUsed: 0 kB` | Phù hợp với swap/RAM mở rộng (`nandswap`) bật thêm ~8 GB ngoài RAM vật lý. **Chưa** giải quyết được việc parser `app_v2.xml` có tính `nandswap` hay không (`ME-01` vẫn mở). |
| **`persist.sys.oplus.anim_level`** | `3` | Tái xác nhận baseline runtime đang ở mức `3`. |
| **`pm path com.oplus.blur`** | *(trống)* | Xác nhận `com.oplus.blur` **vẫn không được PMS đăng ký** trên đúng bản **8 GB RAM**, khớp quy tắc `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` trong `/my_stock/etc/config/app_v2.xml`. |

### 1.3. Xác nhận `getprop ro.oplus.*` trực tiếp (quyền `su`, chỉ đọc)

```text
:/data/data/com.termux/files/home # getprop ro.oplus.memory.size
8
:/data/data/com.termux/files/home # getprop ro.oplus.gaussianlevel
1
:/data/data/com.termux/files/home # getprop ro.oplus.lightos
true
:/data/data/com.termux/files/home # getprop ro.oplus.animationlevel

:/data/data/com.termux/files/home # getprop ro.oplus.os_type
light_low
:/data/data/com.termux/files/home # getprop ro.oplus.image.my_stock.type
GDPR_realme-Light
:/data/data/com.termux/files/home # getprop ro.oplus.lightos.ams

```

| Property | Giá trị runtime thực tế | Đối chiếu với baseline Phase 02–05.3 |
|---|---|---|
| `ro.oplus.memory.size` | `8` | Khớp 100% `prop.txt` và `MemTotal: 7,828,580 kB` (đóng dứt điểm `ME-10`). |
| `ro.oplus.gaussianlevel` | `1` | Khớp 100% (`OplusBlurViewUtils.isSupportBlur()` luôn `false`). |
| `ro.oplus.lightos` | `true` | Khớp 100%. |
| `ro.oplus.animationlevel` | *(rỗng / unset)* | Khớp 100% (`getPlatformAnimationLevel()` cố định `1` → transition `*_low`). |
| `ro.oplus.os_type` | `light_low` | Khớp 100%. |
| `ro.oplus.image.my_stock.type` | `GDPR_realme-Light` | Khớp 100%. |
| `ro.oplus.lightos.ams` | *(rỗng / unset)* | Khớp ghi nhận trước đó (chỉ xuất hiện ở mẫu so sánh `RMX3951`; `ME-14` vẫn chưa chốt ý nghĩa runtime). |

---

## 2. Cặp ảnh đối chứng Control Center (`anim_level = 1–2` vs `anim_level = 3`)

### 2.1. Tệp bằng chứng & SHA-256

| Tệp trong repo | Nguồn upload gốc | Kích thước | SHA-256 | Nhãn chủ sở hữu |
|---|---|---|---|---|
| `evidence/control-center-anim-level-1-2.jpg` | `photo-20261231-093744-mq1530.jpg` | 28 KB | `ccee82befb9cdecac73c0545617710a63942132f23dc6c74979f5a677583d235` | Control Center khi buộc `anim_level` về `1–2` |
| `evidence/control-center-anim-level-3.jpg` | `photo-20261231-094040-nlm69p.jpg` | 41 KB | `1983d0081357e494e0027bb2dca74438594b16cd427e9169aa3c50d59e10c6e5` | Control Center ở `anim_level = 3` |

### 2.2. Đối chiếu trực quan với mô hình mã tĩnh (`C1` & `C6`)

| Thành phần | `anim_level = 1–2` | `anim_level = 3` | Nhánh mã khớp |
|---|---|---|---|
| **Nền phía sau** | Xám đậm **phẳng, đặc hoàn toàn** | **Nền tím mờ** (`WallpaperBlurDrawable`) | Mức `3`: `ScrimControllerExImp.refreshBehindDrawable()` giữ `WallpaperBlurDrawable` (`isLowGaussianLevel()=true`) / `BlurTypeBlendWallpaper`. Mức `1–2`: thả `WallpaperBlurDrawable`, đổi sang `AutoBlurDrawable` nhưng bị `gauss_blur_disabled` ép `BlurTypeNon`. |
| **Card Wi-Fi / Bluetooth / Media / SIM1 / Ringer** | **Mất hoàn toàn khung card/pill**, icon & chữ trôi trực tiếp trên nền xám | Đầy đủ khung bo tròn tối mờ | Mức `1–2`: `MaterialColorManager.access$shouldSetTransparentColors()` + `QsViewBackgroundKt.isMixColorSupport()` ghi màu vật liệu về `0` (trong suốt). |
| **Thanh độ sáng / âm lượng** | Độ sáng mất rãnh; âm lượng mất khung nền ngoài | Đầy đủ rãnh tối + phần mức trắng đặc | Same (`fill = 0` ở mức `1–2`). |
| **QS tiles TẮT / BẬT** | Mất nền tròn; các ô BẬT (**Vị trí**, **Wallet**, **Chế độ tối**, **Im lặng**) mất nền tròn trắng → icon **Chế độ tối** (xám đậm) gần như chìm vào nền xám | Có đủ nền tròn tối mờ (TẮT) và nền tròn trắng đặc rõ nét (BẬT) | Khẳng định nguyên nhân "tàng hình" ô *Chế độ tối* là do mất nền trắng (`fill = 0`), không phải thiếu icon. |
| **Nút Edit / Cài đặt (góc trên)** | Mất nền tròn tối | Có nền tròn tối mờ | Same. |

### 2.3. Giới hạn bằng chứng (tại sao `ME-11` / `ME-13` VẪN MỞ)

- Hai ảnh chụp **khác thời điểm, ngôn ngữ và mạng Wi-Fi** (`68%`, tiếng Việt, `BUI THANH BA` vs `23%`, tiếng Anh, `WIFI KHU B`; vị trí `SIM1` và cụm `Ringer` đổi chỗ giữa 2 ảnh).
- Ảnh `1–2` **không** kèm `getprop` / `dumpsys SurfaceFlinger` / `pm path com.oplus.blur` tại đúng thời điểm chụp, nên chưa phân biệt được giữa `anim_level = 1` vs `2` hoặc trạng thái `gauss_blur_disabled` lúc đó.
- Cặp ảnh củng cố rất mạnh dự đoán **`C1` (trong suốt mồ côi)** và **`C6`**, nhưng **không** thay thế cho phép đo đối chứng lạnh cùng cảnh (`ME-11`), `dumpsys SurfaceFlinger` khi mở shade (`ME-13`), hay kiểm định `OplusLauncher.apk` cho `CAP-01`.

---

## 3. Tác động tới các quyết định hiện hành

- **`CAP-01` (Advanced springs):** **KHÔNG đổi** — vẫn `DEFER FOR SPECIFIC EVIDENCE` (cần smali/Java `CustomRectFSpringAnim`, `ta.gdc`, `ta.gdx`, `ui.gdc.gdb()` từ `OplusLauncher.apk`).
- **`CAP-04` (Window corners):** **KHÔNG đổi** — vẫn `DEFER FOR SPECIFIC EVIDENCE`.
- **`CAP-12` (COUI lighting):** **KHÔNG đổi** — vẫn `PRESERVE STOCK`.
- **`ME-10`:** **ĐÃ ĐÓNG** (lớp **8 GB RAM vật lý**; khớp `ro.oplus.memory.size=8`).
- **`ME-01`–`ME-09`, `ME-11`–`ME-15`:** **Vẫn mở** (chưa có dữ liệu mới để đóng).
