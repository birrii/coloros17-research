# Nguồn gốc bộ phân loại LightOS & Kiểm định giả thuyết kiến trúc (H1–H4)

> **Phase:** 05.2 — Dependency Resolution & Capability Validation
> **Thiết bị mục tiêu:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), hồ sơ `GDPR_realme-Light`, SoC `MT6835`
> **Phạm vi bằng chứng:** Chỉ đọc từ các artifact có sẵn trong repo (`phase-01` → `phase-05-lightos-architecture/`). APK/JAR thô của `RMX3943` và `dump/` gốc **không** được lưu trong kho mã nguồn này. Mọi tên gốc và đoạn trích đều giữ nguyên chính tả OEM (`oplus.software.windowanimaiton.light`, `HIGN_END`).

---

## 1. Mục tiêu và nguyên tắc phân tách cạnh

Theo Spec §5, báo cáo này kiểm định 4 mô hình kiến trúc cạnh tranh (**H1–H4**) nhằm trả lời câu hỏi cốt lõi: *khi một consumer thấy giá trị phân loại LightOS khác đi, quyết định nào thực sự đổi theo, quyết định nào vẫn bị khóa độc lập?*

Bốn loại quan hệ phải được **tách biệt tuyệt đối** (cùng tên biến hoặc cùng giá trị không đủ để kết luận có cạnh):

| Loại quan hệ | Định nghĩa | Ví dụ đã xác minh trên `RMX3943` |
|---|---|---|
| **Build-time co-selection** | Nhiều file/cờ cùng được đóng gói vào cùng một SKU image lúc build, nhưng không gọi nhau lúc runtime | `ro.oplus.lightos=true` (`my_product/build.prop`), `ro.oplus.os_type=light_low` (`my_stock/build.prop`), `com.oplus.wallpapers.wallpaper_blur=int:0` |
| **Runtime derivation** | Một hàm hoặc `<clinit>` đọc một input và tính ra một trạng thái mới lúc chạy | `OplusPlatformLevelUtils.getPlatformAnimationLevel()` đọc `ro.oplus.animationlevel` (0) → fallback `IS_LIGHT_OS` (`ro.oplus.lightos=true`) → trả về `1` (`LEVEL_LOW`) |
| **Shared defaults** | Nhiều consumer độc lập cùng rơi vào cùng một nhánh mặc định khi khóa cấu hình vắng mặt hoặc không hợp lệ | `com.oplus.appcompat.texture_effect.Enable` không được khai báo → cả 5 điểm đọc (SystemUI, SystemUIPlugin, UXDesign, ColorfulEngine, OplusLauncher) đều dùng default `false` |
| **Direct calls** | Một lớp trực tiếp gọi API/phương thức của lớp/provider khác | `OplusBlurStartable.start()` → `Blur.initBlur()` → `BlurDrawableManager.init()` → `ServiceConnector.bindService(com.oplus.BlurService)` |

---

## 2. Sơ đồ tập trung bộ phân loại LightOS trên `RMX3943`

> **Quy ước:** Mũi tên liền (`-->`) là cạnh **đã xác minh** từ bằng chứng tĩnh/runtime trong Phase 03–04. Mũi tên nét đứt (`-.->`) là cạnh **suy luận (`INFERRED`)** hoặc thiếu mã nguồn parser/consumer trực tiếp trong repo.

```mermaid
flowchart TD
    subgraph BUILD["Build / SKU Provisioning (GDPR_realme-Light)"]
        B1["my_stock/etc/config/app_v2.xml"]
        B2["my_product & my_stock build.prop"]
        B3["com.oplus.app-features.xml / oplus-feature.xml"]
        B4["Absence: texture_effect.Enable"]
    end

    subgraph INIT["Boot / PMS / system_server"]
        I1["PMS Package Scan (parser UNKNOWN)"]
        I2["OplusPlatformLevelUtils.<clinit>"]
        I3["AppFeatureProvider / config_feature.db"]
        I4["OplusFeatureConfigManager"]
        I5["AdaptiveSmoothAnimUtils / NMS / ViewCacheRus"]
    end

    subgraph CONSUMERS["Subsystem Consumers (Independent Gates)"]
        C1["com.oplus.blur (BlurService)"]
        C2["OplusAnimationUtils (*_low)"]
        C3["OplusBlurViewUtils.isSupportBlur()"]
        C4["OplusWindowAnimationManager (0.0f)"]
        C5["SystemUI: OplusBlurStartable / ScrimUtil / MaterialColorManager"]
        C6["COUI: COUIMaterialStateManager"]
        C7["Launcher: ui.gdg / ui.gdc / jj.gdd.gde"]
        C8["RenderNode.setBackgroundRenderEffect()"]
    end

    P_ANIM["persist.sys.oplus.anim_level (build=4, live=3)"]
    SET["Settings.System (material_blur=1, stroke=0, animBlurry=1)"]

    B1 -.->|"memory=4,6,8"| I1
    I1 -->|"exclude"| C1
    B2 -->|"ro.oplus.lightos=true, ro.oplus.gaussianlevel=1"| I2
    B3 -->|"boot re-import"| I3
    B3 --> I4
    B4 -.->|"default false (shared defaults)"| C6

    I2 -->|"platformAnim=1 (inverted)"| C2
    I2 -->|"platformGauss=1"| C3
    I4 -->|"windowanimaiton.light=true"| C4
    I3 -->|"gauss_blur_disabled"| C5
    I3 -->|"light_weight_os=true"| C7
    I3 -.->|"absent -> false"| C6

    P_ANIM -->|"static <clinit>"| I5
    P_ANIM -->|"static <clinit>"| C5
    P_ANIM -->|"static <clinit>"| C6
    P_ANIM -->|"static <clinit>"| C7
    P_ANIM -->|"dynamic per-call"| C8
    SET --> C6
    SET --> C7

    C5 -.->|"ServiceConnector bind"| C1
```

---

## 3. Kiểm định 4 mô hình cạnh tranh (H1–H4)

### H1 — Một bộ phân loại runtime trung tâm lan truyền trạng thái LightOS tới hầu hết consumer UI
- **Dự đoán của H1:** Mọi consumer UI quan trọng (SystemUI, Launcher, Framework transitions, Blur, Corner geometry, COUI) đều truy vấn một lớp/service trung tâm duy nhất; thay đổi nguồn phân loại đó sẽ đồng bộ toàn bộ stack UI.
- **Bằng chứng ủng hộ (giới hạn):**
  - `OplusPlatformLevelUtils` (`oplus-framework.jar`, `F-3.3-02/03`) thực sự tập trung hóa hai phép phân loại `getPlatformAnimationLevel()` (từ `ro.oplus.animationlevel` / `ro.oplus.lightos`) và `getPlatformGaussianLevel()` (từ `ro.oplus.gaussianlevel`).
  - `AdaptiveSmoothAnimUtils` (`oplus-services.jar`, `F-3.3-04`) tập trung một số cờ `LIGHT_OS_ANIM_LEVEL` cho WM/dimmer/ViewCache/UniRender.
- **Bằng chứng phản bác (quyết định):**
  - `OplusPlatformLevelUtils` **không đọc** `persist.sys.oplus.anim_level` (`ws3.3-framework.md:44`).
  - `RenderNode.setBackgroundRenderEffect()`, `OplusViewSeamlessTransition`, `InternalPopupWindowExtImpl`, `NotificationManagerService` đọc thẳng `persist.sys.oplus.anim_level` mà không qua `OplusPlatformLevelUtils`.
  - `OplusWindowAnimationManager` đọc feature `oplus.software.windowanimaiton.light` (`F-3.3-08`), độc lập với cả hai property trên.
  - Launcher `jj.gdd.gde()` đọc AppFeature `com.android.launcher.light_weight_os` (`F-3.2-05`); SystemUI `OplusBlurStartable` đọc `com.android.systemui.gauss_blur_disabled` (`F-3.1-05`, `F-4.02`).
  - `ro.oplus.os_type` trên `RMX3943` là `light_low`, nhưng toàn bộ gate được kiểm tra trong SystemUI/framework/services chỉ so sánh `== "light_base"` (`F-3.3-12`).
- **Quan sát phân biệt:** Nếu H1 đúng, việc đổi `persist.sys.oplus.anim_level` từ `3`→`1` phải đồng thời đổi `OplusAnimationUtils` (`*_low`), `OplusWindowAnimationManager` (`0.0f`), `OplusBlurViewUtils.isSupportBlur()`, và `jj.gdd.gde()`. Thực tế tĩnh cho thấy **không** có gate nào trong 4 gate này đổi theo.
- **Verdict:** **`CONTRADICTED`** ở cấp toàn hệ thống; chỉ **`NARROWED`** đúng trong phạm vi nội bộ của `OplusPlatformLevelUtils` (cho `*_low` anim và `OplusBlurViewUtils`) và `AdaptiveSmoothAnimUtils` (cho một nhóm WM/dimmer).

### H2 — Lựa chọn SKU tạo ra nhiều giá trị mặc định độc lập lúc build/provisioning (tương quan nhưng không có phụ thuộc runtime)
- **Dự đoán của H2:** Các cờ LightOS đồng thời mang giá trị "light" trên `RMX3943` vì cùng thuộc một cấu hình SKU (`GDPR_realme-Light`), chứ không suy diễn runtime từ nhau.
- **Bằng chứng ủng hộ:**
  - `ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.oplus.gaussianlevel=1`, `ro.vendor.oplus.config.go=true`, `persist.sys.oplus.anim_level=4` (stock), `com.android.systemui.gauss_blur_disabled`, `com.android.launcher.light_weight_os`, `oplus.software.windowanimaiton.light`, `com.oplus.wallpapers.wallpaper_blur=int:0`, và `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` đều được đóng gói tĩnh vào `my_product`/`my_stock`.
  - Bằng chứng chéo từ `PMX110` (`domestic_OPPO`) và `oplus_ossi_dump` (`export_realme-Light`, C15) cho thấy ngay cả khi đều là LightOS (`RMX3943` vs `oplus_ossi_dump`), chỉ `RMX3943` mới có dòng loại trừ `com.oplus.blur` trong `app_v2.xml` (`L-CLS-10`).
  - `ro.oplus.fusionlight=true` và `oplus.software.adaptive_smooth_animation=true` cùng tồn tại trên cả `RMX3943` lẫn `PMX110`, chứng tỏ build-time co-selection có thể trộn lẫn cờ "light" và cờ "full".
- **Bằng chứng phản bác (một phần):**
  - H2 một mình không giải thích được các phụ thuộc runtime có thật: `OplusBlurStartable` thực sự phụ thuộc `gauss_blur_disabled` → nếu xóa dòng DB này và restart SystemUI thì gate mở ra rồi thất bại khi bind `com.oplus.blur` (`F-4.02`, `S1b–S1d`). Tương tự `OplusPlatformLevelUtils` thực sự lấy `ro.oplus.lightos` để fallback khi `ro.oplus.animationlevel` vắng mặt.
- **Quan sát phân biệt:** Xóa `gauss_blur_disabled` lúc runtime làm thay đổi hành vi SystemUI (`ServiceConnector` retry/fail), chứng tỏ có phụ thuộc runtime chứ không chỉ là giá trị build-time độc lập.
- **Verdict:** **`CONFIRMED`** đối với sự tương quan giữa các cờ SKU (`app_v2.xml`, `os_type`, `light_os_level=2`, `windowanimaiton.light`), nhưng **`NARROWED`** vì không giải thích hết tầng runtime derivation và direct call.

### H3 — Các bộ phân loại runtime dùng chung đồng tồn tại với gói, feature, resource và thiết lập app bị gate độc lập
- **Dự đoán của H3:** Có nhiều hơn một bộ phân loại runtime dùng chung (`OplusPlatformLevelUtils`, `ScrimUtil`, `AdaptiveSmoothAnimUtils`, `ui.gdg`), nhưng chúng hoạt động song song với các gate độc lập (`app_v2.xml`, `AppFeatureProvider`, `OplusFeatureConfigManager`, `Settings.System`, `res/values/bools.xml`). Do đó đổi một input duy nhất có thể gây ra trạng thái lai (mixed-mode).
- **Bằng chứng ủng hộ:**
  - Khớp **tất cả** 18 gate đã kiểm chứng qua 9 package trong Phase 03.2 (`ws3.6-reconciliation.md:129`) và chuỗi runtime Phase 04 (`F-4.01`–`F-4.07`).
  - Giải thích chính xác tại sao `persist.sys.oplus.anim_level=3/4` nhất quán, còn `1/2` rơi vào trạng thái lai (SystemUI/COUI/Launcher nâng cấp một phần trong khi `OplusPlatformLevelUtils`, `windowanimaiton.light`, `light_weight_os`, `gauss_blur_disabled`, `texture_effect.Enable`, và `com.oplus.blur` giữ nguyên).
  - Được củng cố bởi `RMX3951` (spec §5.6) nơi `ro.oplus.os_type=light_low`, `ro.oplus.lightos=true`, `light_weight_os` và `oplus.software.adaptive_smooth_animation` cùng tồn tại.
- **Bằng chứng phản bác / khoảng trống:**
  - Chưa loại trừ hết vai trò của các APK chưa có trong repo (vd. consumer tiềm ẩn của `ro.oplus.display.disable.volume_blur`, `sys.oplus.blur_enable`, `sys.oplus.live_blur`, `sys.oplus.support_blur`, `ro.oplus.lightos.ams`).
- **Quan sát phân biệt:** Thay đổi độc lập từng lớp (xem mô hình 8 kịch bản trong `model/scenarios.jsonl`) tạo ra các chữ ký lỗi khác nhau rõ rệt thay vì bật/tắt toàn bộ cùng lúc.
- **Verdict:** **`CONFIRMED`** (mô hình phù hợp nhất với toàn bộ bằng chứng hiện có trên `RMX3943`).

### H4 — Sự thiếu nhất quán một phần đến từ trạng thái process cũ (stale cache), khởi tạo dịch vụ bất đồng bộ, chọn theme, lệch resource hoặc quy chụp nhầm screenshot
- **Dự đoán của H4:** Hiện tượng trong suốt không có blur có thể là do các process giữ giá trị cache lệch nhau (`system_server`, `SystemUI`, `Launcher`), `BlurService` bind chậm/bất đồng bộ, theme bên thứ ba (`isThirdTheme`, `is_immersive_theme`), hoặc resource overlay.
- **Bằng chứng ủng hộ (vai trò khuếch đại/phụ):**
  - `lifecycle/caching.md` đã xác minh phần lớn consumer cache giá trị trong `<clinit>` (SystemUI `ScrimUtil`, `NotificationFeatureOption`, Launcher `ui.gdg.gda`, `system_server` `AdaptiveSmoothAnimUtils`/`NMS`/`ViewCacheRus`), trong khi `RenderNode.setBackgroundRenderEffect`, `OplusViewSeamlessTransition`, và `InternalPopupWindowExtImpl` đọc động mỗi lần gọi → **đổi `persist.sys.oplus.anim_level` mà không reboot chắc chắn tạo ra trạng thái split-brain giữa các process**.
  - `ServiceConnector.bindService()` trong Phase 04 `S1d` là bất đồng bộ (`wait for retry` ×2 trước khi `success=false`).
- **Bằng chứng phản bác (không phải nguyên nhân gốc trên `RMX3943`):**
  - Ngay cả khi đồng bộ tuyệt đối (cold boot với `anim_level=1`), `com.oplus.blur` **không hề được cài đặt** (`F-4.01`), `gauss_blur_disabled` vẫn bật (`F-4.02`), `OplusBlurViewUtils.isSupportBlur()` vẫn `false` (`F-3.3-07`), `texture_effect.Enable` vẫn vắng mặt (`F-3.5-01`), và `MaterialColorManager` vẫn gán màu `0` (trong suốt).
  - RRO overlays (`ws3.5-overlays-config.md:52-61`) **không** ghi đè `coui_blur_enable` (`true`) hay `is_immersive_theme` (`false`), và `com.oplus.framework.rro.devicecase` không được cài đặt.
- **Quan sát phân biệt:** Reboot sạch sau khi đặt `persist.sys.oplus.anim_level=1` có thể loại trừ split-brain cache; nếu hiệu ứng trong suốt không blur vẫn còn, đó là hệ quả của **H3**, không phải stale cache.
- **Verdict:** **`NARROWED`** — stale cache là **yếu tố khuếch đại có thật** khi đổi property lúc runtime không reboot, **không** giải thích được sự vắng mặt của blur trên máy sau cold boot; giả thuyết lệch RRO bị **`CONTRADICTED`** (`ws3.5-overlays-config.md`).

---

## 4. Ma trận Verdict theo từng Subsystem

| Subsystem | H1 (Trung tâm) | H2 (Build-time SKU) | H3 (Hybrid + gate độc lập) | H4 (Cache / theme / RRO) | Ghi chú bằng chứng |
|---|---|---|---|---|---|
| **Framework Platform Level (`OplusPlatformLevelUtils`)** | `NARROWED` | `CONFIRMED` | `CONFIRMED` | `CONTRADICTED` (là `ro.*`) | `F-3.3-02/03`, `F-3.5-03` |
| **WindowManager / Transitions (`AdaptiveSmoothAnimUtils`, `OplusWindowAnimationManager`)** | `CONTRADICTED` | `CONFIRMED` | `CONFIRMED` | `NARROWED` (cache boot) | `F-3.3-04/08/10` |
| **SystemUI Blur & Material (`OplusBlurStartable`, `ScrimUtil`, `MaterialColorManager`)** | `CONTRADICTED` | `CONFIRMED` | `CONFIRMED` | `NARROWED` (`<clinit>` cache) | `F-3.1-01..11`, `F-4.02` |
| **COUI Material Stack (`COUIMaterialStateManager`)** | `CONTRADICTED` | `CONFIRMED` | `CONFIRMED` | `CONTRADICTED` (RRO không override) | `F-3.5-01`, `ws3.5:55-57` |
| **OplusLauncher (`ui.gdg`, `ui.gdc`, `jj.gdd.gde`)** | `CONTRADICTED` | `CONFIRMED` | `CONFIRMED` | `NARROWED` (cache process) | `F-3.2-01..05` |
| **Package Availability (`app_v2.xml` → `com.oplus.blur`)** | `CONTRADICTED` | `CONFIRMED` | `CONFIRMED` | `CONTRADICTED` (không cài trong PMS) | `F-4.01`, `F-4.04`, `F-4.05` |
| **HWUI Rendering (`RenderNode.setBackgroundRenderEffect`)** | `CONTRADICTED` | `UNRESOLVED` | `CONFIRMED` | `CONTRADICTED` (đọc động mỗi call) | `F-3.3-01` |

---

## 5. Giới hạn bằng chứng & Tệp thiếu hẹp nhất

1. **Không có APK/JAR thô của `RMX3943`** trong repo để tự động quét lại các tham chiếu chéo ẩn (reflection, native JNI).
2. **`ro.oplus.lightos.ams`** không xuất hiện trong bất kỳ file nào của repo hoặc `external_dumps/` (chỉ được trích dẫn cho `RMX3951` trong spec §5.6).
3. **Parser của `/my_stock/etc/config/app_v2.xml`** chưa được trích xuất, nên không thể chứng minh có nhánh runtime nào ngoài package scan đọc file này hay không.
