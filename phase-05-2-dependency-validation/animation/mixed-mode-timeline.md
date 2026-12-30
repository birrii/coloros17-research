# Dòng thời gian chế độ hỗn hợp (Mixed-Mode Timeline) — `transparent-without-blur` tại `persist.sys.oplus.anim_level=1`

**Thiết bị / Firmware mục tiêu:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`  
**Phase:** 05.2 — Dependency Resolution & Capability Validation (phân tích ngoại tuyến, tách bạch bằng chứng thật và **mô phỏng lý thuyết**)  
**Bằng chứng chính:** `F-3.1-01`..`F-3.1-13`, `F-3.2-01`..`F-3.2-08`, `F-3.3-01`..`F-3.3-10`, `F-3.5-01`..`F-3.5-04`, `phase-04-runtime/findings.md` (`F-4.01`, `F-4.02`, `F-4.03`).

> [!IMPORTANT]
> **Tách bạch hai nguyên nhân gốc:** Hiện tượng *"nền trong suốt nhưng không có blur"* ở `persist.sys.oplus.anim_level=1` **không phải một lỗi đơn lẻ**. Nó là giao điểm của hai chuỗi quyết định độc lập:
> 1. **Nguyên nhân gây trong suốt (Transparency):** `ScrimUtil.<clinit>` đọc `anim_level=1` → `isMiddleOrHighAnimLevel=true` → `MaterialColorManager.access$shouldSetTransparentColors()` trả `true` → ghi màu nền `0` (trong suốt); đồng thời `ScrimControllerExImp` **gỡ bỏ `WallpaperBlurDrawable`**.
> 2. **Nguyên nhân vắng bóng blur (Absent Blur):** **Không phụ thuộc `anim_level`!** Trên `RMX3943`, `/my_stock/etc/config/app_v2.xml` chặn cài `com.oplus.blur` (`memory="4,6,8"`), `com.android.systemui.gauss_blur_disabled=true` khiến `OplusBlurStartable.start()` bỏ qua `Blur.initBlur()`, `PlatformBlurManagerImpl.useMotionBlur()` trả `false`, và `ro.oplus.gaussianlevel=1` khóa `OplusBlurViewUtils.isSupportBlur()=false`.

---

## 1. Sơ đồ phân kỳ chế độ hỗn hợp (Mermaid)

*(Mũi tên liền `-->` biểu thị quan hệ đã xác minh tĩnh/runtime; mũi tên chấm `-.->` biểu thị quan hệ suy luận hoặc chưa xác minh đầy đủ ở runtime.)*

```mermaid
flowchart TD
    A["persist.sys.oplus.anim_level = 1"] --> B["ScrimUtil.&lt;clinit&gt; (SystemUI)"]
    A --> C["ui.gdg.gda() (OplusLauncher)"]
    A --> D["OplusSmoothRoundedManager (framework)"]
    A --> E["OplusViewCacheRusHelper / NMS (system_server)"]

    F["com.android.systemui.gauss_blur_disabled = true"] --> G["OplusBlurStartable: bỏ qua Blur.initBlur()"]
    H["app_v2.xml: disable com.oplus.blur memory=4,6,8"] --> I["PackageManager: không cài BlurService"]
    J["ro.oplus.lightos = true; ro.oplus.animationlevel unset"] --> K["getPlatformAnimationLevel() = 1 (LEVEL_LOW)"]
    L["ro.oplus.gaussianlevel = 1"] --> M["OplusBlurViewUtils.isSupportBlur() = false"]
    N["oplus.software.windowanimaiton.light = true"] --> O["OplusWindowAnimationManager = 0.0f"]

    B -->|"isMiddleOrHigh=true (điểm phân kỳ sớm nhất)"| P["MaterialColorManager: fill = 0 (trong suốt)"]
    B -->|"isLow=false"| Q["ScrimControllerExImp: gỡ WallpaperBlurDrawable"]
    Q --> R["Gắn AutoBlurDrawable -> BlurTypeNon"]
    F --> R
    G -.->|"engine chưa init"| R
    I -.->|"bindService thất bại nếu mở cổng"| R

    C -->|"ui.gdc.gdb()=false"| S["Spring table: ta.gdx (160/250, d=0.84)"]
    C -->|"gdi()=true (switch=1)"| T["OplusDepthController: gọi setBackgroundBlurRadius"]
    T -.->|"client gate deny"| M

    K --> U["OplusAnimationUtils: *_low (283/162/183 ms, linear exit)"]
    D --> V["SMOOTH_ON = true (G2 smooth corners)"]
    O --> W["Window corner = 0.0f (vuông)"]
    E --> X["ViewCache OFF (chỉ mức 1); NMS UX boost OFF (1/2)"]

    P --> Y["Hiện tượng: Nền trong suốt không có blur"]
    R --> Y
```

**Điểm phân kỳ sớm nhất (Earliest Divergent Branch):** Trong chuỗi SystemUI, nhánh sớm nhất cho phép foreground giả định có backdrop mờ là **`MaterialColorManager.access$shouldSetTransparentColors()`** (cùng cặp với `ScrimControllerExImp.refreshBehindDrawable()` khi `isLowGaussianLevel` lật từ `true` → `false`). Quyết định này xảy ra ngay khi `ScrimUtil.<clinit>` nạp `anim_level = 1` mà **không kiểm tra** `GaussBlurUtils.isGaussBlurDisabled()` hay trạng thái cài đặt của `com.oplus.blur`.

---

## 2. Dòng thời gian so sánh mức `1`–`4` dưới cùng đầu vào mô phỏng

*(Tất cả đầu vào phụ giữ cố định theo `RMX3943`: `ro.oplus.lightos=true`, `ro.oplus.gaussianlevel=1`, `gauss_blur_disabled=true`, `com.oplus.blur` không được cài, `texture_effect.Enable` không khai báo, `oplus.software.windowanimaiton.light=true`, `light_weight_os=true`, `animationBlurrySwitch=1`, `system_material_blur_enable=1`, `system_material_stroke_enable=0`.)*

| Bước / Thành phần | `anim_level = 1` (A+) | `anim_level = 2` (A) | `anim_level = 3` (B+, live) | `anim_level = 4` (B, stock) |
|---|---|---|---|---|
| **1. `ScrimUtil.<clinit>`** | `isHigh=T, isMidOrHigh=T, isLow=F` | `isMid=T, isMidOrHigh=T, isLow=F` | `isLow=T, isBP=T, isB=F` | `isLow=T, isBP=F, isB=T` |
| **2. `OplusBlurStartable.start()`** | Bỏ qua `Blur.initBlur()` | Bỏ qua | Bỏ qua | Bỏ qua |
| **3. `ScrimControllerExImp`** | Gỡ `WallpaperBlurDrawable`, gắn `AutoBlurDrawable` → `BlurTypeNon` | Gỡ `WallpaperBlurDrawable` → `BlurTypeNon` | Giữ **`WallpaperBlurDrawable`** | Giữ **`WallpaperBlurDrawable`** |
| **4. `MaterialColorManager`** | **`0` (trong suốt)** | **`0` (trong suốt)** | `0` nếu `!isKeyguardMaterialColorState()`, có backdrop wallpaper | **Opaque** (mặc định) |
| **5. `ViewBlurManager` (shade)** | `BlurTypeNon` | `BlurTypeNon` | **`BlurTypeBlendWallpaper`** | `BlurTypeNon` |
| **6. `NotificationMaterialColorExImpl`** | `NO_BLUR_*` | `NO_BLUR_*` | `NO_BLUR_*` | `NO_BLUR_*` |
| **7. `COUIMaterialStateManager`** | `BLUR=T, FEATURE=F, STROKE=F` | `BLUR=T, FEATURE=F, STROKE=F` | Tắt (early return) | Tắt (early return) |
| **8. `Launcher` spring table** | **`ta.gdx`** (`160/250, d=0.84`, alpha `110–140 ms`) | **`ta.gdx`** | `ta.gdc` (`550/750, d=1.0`, alpha `20/85 ms`) | `ta.gdc` |
| **9. `Launcher` `OplusDepthController`** | Gọi `setBackgroundBlurRadius`, bỏ `OplusStaticBlurView` | `OplusStaticBlurView` | `OplusStaticBlurView` | `OplusStaticBlurView` |
| **10. `OplusAnimationUtils` (WM)** | `_low` (`283/162/183 ms`, linear exit) | `_low` | `_low` | `_low` |
| **11. Góc bo (App / WM / Popup)** | G2 ON / **`0.0f`** / Popup `false` | G2 ON / **`0.0f`** / Popup `false` | G2 OFF / **`0.0f`** / Popup `false` | G2 OFF / **`0.0f`** / Popup **`true`** |
| **12. `OplusViewCacheRusHelper`** | **TẮT** (duy nhất mức 1) | BẬT *(nếu `sDebugViewCache=true`)* | BẬT *(nếu `sDebugViewCache=true`)* | BẬT *(nếu `sDebugViewCache=true`)* |
| **13. `NMS.IS_LOW_ANIM_LEVEL` (UX boost)** | **TẮT** (`false`) | **TẮT** (`false`) | **BẬT** (`true`) | **BẬT** (`true`) |
| **14. `DimmerExtImpl.shouldSkipDimAnimation`** | **KHÔNG bỏ qua dim** (`false`) | **KHÔNG bỏ qua dim** (`false`) | Bỏ qua dim (`true`) | Bỏ qua dim (`true`) |
| **15. Kết quả thị giác (tổng hợp)** | **Hỗn hợp vỡ**: trong suốt không nền mờ, `ta.gdx` trên `_low`, góc lệch | **Hỗn hợp một phần** (giữ static blur Launcher & ViewCache) | **Nhất quán** (LightOS cao) | **Nhất quán** (LightOS gốc) |

---

## 3. Phân biệt 3 kịch bản vòng đời cache *(Nhãn: Mô phỏng ngoại tuyến)*

| Kịch bản | Process nào đọc `anim_level = 1`? | Process nào còn giữ giá trị cũ (`3` / `4`)? | Hệ quả hỗn hợp |
|---|---|---|---|
| **(a) Cold boot** *(mô phỏng sau khi đặt `persist.sys.oplus.anim_level=1` trước boot)* | Tất cả: `system_server`, `SystemUI`, `OplusLauncher`, `app_process` | Không có (ngoài các cổng cố định `ro.oplus.*` / XML) | Cả 15 dòng ở cột `1` bảng §2 cùng kích hoạt; đồng thời mất `ViewCache`, mất `NMS` UX boost, và `DimmerExtImpl` ngừng bỏ dim |
| **(b) Restart riêng `SystemUI`** *(mô phỏng runtime với `Launcher` & `system_server` đang sống)* | `SystemUI` (`ScrimUtil`, `COUIMaterialStateManager`, `RoundCornerUtil`, `QSPanelAnimatorManager`) + các lời gọi **dynamic** (`RenderNode`, `OplusViewSeamlessTransition`, `InternalPopupWindowExtImpl`) | `OplusLauncher` (`ui.gdg`, vẫn chạy `ta.gdc` & `OplusStaticBlurView`) và `system_server` (`AdaptiveSmoothAnimUtils`, `OplusViewCacheRusHelper`, `NMS`) | **Gây hiện tượng "SystemUI trong suốt mất blur" ngay lập tức** trong khi `Launcher` và `system_server` chưa hề đổi tier — giải thích tại sao lỗi xuất hiện tức thì khi chỉ khởi động lại SystemUI |
| **(c) Trạng thái đồng bộ giả định** *(mô phỏng lý thuyết)* | Tất cả reader `anim_level` đều thấy `1`, **VÀ** giả định `ro.oplus.*` giữ nguyên như `RMX3943` | Không còn lệch cache giữa các process | **Lỗi vẫn không biến mất**, vì nguyên nhân gốc (`gauss_blur_disabled=true`, `com.oplus.blur` vắng mặt, `ro.oplus.lightos=true`, `ro.oplus.gaussianlevel=1`, `oplus.software.windowanimaiton.light=true`) là **độc lập với `persist.sys.oplus.anim_level`** |

---

## 4. Kiểm tra các giải thích thay thế (Mô hình H4)

| Giả thích thay thế | Có thể giải thích hiện tượng trên `RMX3943` không? | Đánh giá dựa trên bằng chứng |
|---|---|---|
| **Opacity / alpha cứng** | Không giải thích được việc `3`/`4` ổn định | `MaterialColorManager` chỉ ghi `0` ở `<=2` (và `3` khi `!isKeyguardMaterialColorState()`) |
| **Clipping / vùng cắt sai** | Chưa đủ bằng chứng | Không có bằng chứng clip trong Phase 03/04; góc `0.0f` đến từ `oplus.software.windowanimaiton.light` |
| **Wallpaper tắt zoom / không blur** | **Góp phần phụ** | `com.oplus.wallpapers.wallpaper_blur=int:0` và `isDisableWallPaperZoomOut()=true` ở **mọi tier**, nhưng tier `3` vẫn có `WallpaperBlurDrawable` ổn định |
| **Tint / Theme bên thứ ba (`isThirdTheme`)** | **Có thể tái tạo hiệu ứng tương tự**, nhưng chưa có chứng cứ kích hoạt trên ảnh gốc | `MaterialColorManager` có nhánh `isThirdTheme` / `superPowerSave`; cần log theme khi chụp màn hình để loại trừ hoàn toàn |
| **Lệch thời điểm cache (kịch bản b)** | **Có** (tạo lỗi tức thì ngay khi chưa reboot) | Nhưng ngay cả khi cold boot đồng bộ (kịch bản a/c), xung đột `anim_level=1` vs `gauss_blur_disabled` / `com.oplus.blur` vẫn tồn tại |
| **Thiếu khung hình / drop frame GPU** | **Không cần thiết** | Mọi nhánh lỗi ở §1 là điều kiện boolean/số nguyên trong mã nguồn; hiện tượng xảy ra kể cả khi mọi frame đều đạt chuẩn 120 Hz |

---

## 5. Xác minh các thông số kỹ thuật đã báo cáo

| Hạng mục | Giá trị xác minh | Nguồn |
|---|---|---|
| `_low` transition durations | `open_slide_enter`: **`283 ms`** (25% travel, alpha 100 ms `0→1`); `open_slide_exit`: **`283 ms`** (`-6.5%`, alpha `1→0.7`); `close_slide_enter`: **`162 ms`** (`-6.5%→0%`); `close_slide_exit`: **`183 ms`** (`0→50%`, `@android:interpolator/linear`, alpha 105 ms offset 78 ms) | `F-3.5-03`, `ws3.5-overlays-config.md` §4 |
| Launcher flagship spring table | **`ta.gdx`**: open `420.0f, d=1.04/1.12`; close **`250.0f/160.0f, d=0.84`** (underdamped), alpha delay **`110/140 ms`** (so với `ta.gdc` `550/750, d=1.0`, delay `20/85 ms`) | `F-3.2-03`, `ws3.2-launcher.md` §2.2 |
| WM window corner radius | **`0.0f`** (vô điều kiện do `oplus.software.windowanimaiton.light`) | `F-3.3-08`, `ws3.3-framework.md` §3.8 |
| `OplusViewCacheRusHelper` | Tắt **duy nhất** ở `anim_level=1`; bật ở `{2,3,4}` *(nếu `sDebugViewCache=true`)* | `F-3.3-10`, `ws3.3-framework.md` §3.7 |
| `NMS.IS_LOW_ANIM_LEVEL` | `anim_level >= 3` → bật `OplusUIFirstManager.setBinderThreadUxFlag(-1, 1)`; **mất boost** ở `1`/`2` | `F-3.3-05`, `ws3.3-framework.md` §3.4 |
| `DimmerExtImpl.shouldSkipDimAnimation` | Bám `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` (`3\|\|4`); ở `1`/`2` ngừng bỏ qua dim | `F-3.3-04`, `ws3.3-framework.md` §3.3 |
