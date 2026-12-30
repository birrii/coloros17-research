# Vòng đời cấu hình & Thứ tự ưu tiên (Lifecycle & Precedence)

> **Phase:** 05.2 — Dependency Resolution & Capability Validation
> **Mục tiêu:** Dựng lại chuỗi đầy đủ `declaration/writer → parser → normalization → storage → accessor → cache → branch → outcome` cho các định danh quyết định trên `RMX3943_17.0.0.110(EX01)`, kiểm định lại đường nạp/làm mới `/data/system/config_feature.db`, và tách bạch 9 cơ chế cấu hình mà **không** suy diễn thứ tự ưu tiên từ tên partition.

---

## 1. Phân biệt 9 cơ chế cấu hình (Không gộp theo tên chuỗi)

| Cơ chế | Ví dụ tiêu biểu trên `RMX3943` | Nơi lưu / Kênh truy cập | Khả năng ghi runtime | Ghi chú quan trọng |
|---|---|---|---|---|
| **1. Android system properties** | `ro.oplus.lightos`, `ro.oplus.gaussianlevel`, `persist.sys.oplus.anim_level`, `debug.systemui.gaussblur_level` | `build.prop` → `init` property service → `SystemProperties.get*()` | `ro.*`: bất biến sau `init`; `persist.sys.*`: lưu `/data/property`; `debug.*`: mất sau reboot | Trùng khóa trong cùng `build.prop` theo quy tắc **last-wins** (`ro.oplus.fusionlight` → `true`; `debug.renderengine.graphite` → `false`). |
| **2. PackageManager features** | `android.hardware.*` (khai báo chuẩn AOSP) | `etc/permissions/*.xml` → `PackageManager.hasSystemFeature()` | Không (quét lúc boot) | Độc lập với `OplusFeature` và `AppFeature`. |
| **3. OEM feature API (`OplusFeature`)** | `oplus.software.windowanimaiton.light`, `oplus.software.adaptive_smooth_animation`, `oplus.software.support_quick_launchapp` | `etc/extension/com.oplus.oplus-feature.xml` → `OplusFeatureConfigManager.hasFeature()` / `OplusFeatureCache` | Không (read-only shared memory / IPC tới PMS) | Khác hoàn toàn bảng `app_feature` trong SQLite! Giữ nguyên chính tả `windowanimaiton`. |
| **4. `AppFeature` (ContentProvider SQLite)** | `com.android.systemui.gauss_blur_disabled`, `com.android.launcher.light_weight_os`, `com.oplus.appcompat.texture_effect.Enable` | `etc/extension/com.oplus.app-features.xml` → `/data/system/config_feature.db` (`app_feature`) → `AppFeatureProvider` | Có (cần `oplus.permission.OPLUS_COMPONENT_SAFE`; `uid 0` được, `uid 2000` bị từ chối) | Sự tồn tại dòng (`parameters=NULL`) kích hoạt `isFeatureSupport()`. `_id` (vd. `50`, `231`) chỉ là locator snapshot, **không** phải định danh di động. |
| **5. `Settings` namespaces** | `System`: `system_material_blur_enable=1`, `system_material_stroke_enable=0`, `animationBlurrySwitch=1`; `Global`: `animator_duration_scale=1.0`; `Secure`: `is_desktop_wallpaper_blur_enable` | SettingsProvider SQLite → `Settings.{System,Secure,Global}` | Có (lưu qua reboot) | Đừng nhầm với resource XML (vd. `is_immersive_theme` là `res/values/bools.xml:143`, **không** phải key Settings!). |
| **6. `DeviceConfig`** | Không có gate LightOS nào được xác minh dùng `DeviceConfig` trong repo | `device_config` namespace | N/A | **`UNRESOLVED`** nếu có consumer bên ngoài tập đã phân tích. |
| **7. RRO resources** | `OplusSystemuiResOverlay`, `OplusFwkResOverlay`, `com.oplus.framework.rro.realme` | Overlay APKs (`isStatic=true`) | Static: cố định lúc boot | Không override `coui_blur_enable` hay `is_immersive_theme` (`ws3.5:55-57`). |
| **8. Preferences / XML ứng dụng & RUS** | `sys_global_uni_render_list.xml` (vắng mặt), `sys_custom_osense_memory_decisionmaker_config.xml` | `/my_product/etc/extension/`, `/system_ext/etc/`, RUS | Theo lịch RUS / boot | `GlobalUniRenderRUSHelper` ép `composeuni=false` khi thiếu XML (`F-3.3-14`). |
| **9. Internal constants** | `DEFAULT_G1_WEIGHT` fallback `170`, `CONTAINER_SYNC_TIMEOUT_MS=3500L`, `AnimLevel` enum (`HIGN_END=1..4`) | Biên dịch cứng trong DEX | Không | Cứng trong từng bản APK/JAR. |

---

## 2. Chuỗi End-to-End cho các định danh quyết định

| Định danh / Cơ chế | Declaration → Parser → Storage | Accessor & Default / Inversion | Cache & Thời điểm đọc | Branch quyết định → Outcome | Review Verdict |
|---|---|---|---|---|---|
| **`persist.sys.oplus.anim_level`** | `my_product/build.prop:250` (`4`), live `getprop.txt:1489` (`3`) → `init` | `RenderNode` (`-1`), `ScrimUtil` (`-1`), `NMS` (`-1`), `OplusSmoothRoundedManager` (`3`), `AdaptiveSmoothAnimUtils` (`0`) | Hỗn hợp: `<clinit>` (SystemUI/Launcher/`system_server`) vs **dynamic** (`RenderNode`, `OplusViewSeamlessTransition`, `InternalPopupWindowExtImpl`) | `1=A+`, `2=A`, `3=B+`, `4=B` (riêng `InternalPopupWindowExtImpl` đảo `>3`; `NMS` `>=3` bật UX boost; `ViewCache` tắt chỉ ở `1`) | **`CONFIRMED`** |
| **`ro.oplus.lightos` + `ro.oplus.animationlevel`** | `my_product/build.prop:102,127` & `my_stock/build.prop:17` (`true`); `ro.oplus.animationlevel` **vắng mặt** | `OplusPlatformLevelUtils.<clinit>`: `getInt("ro.oplus.animationlevel", 0)` rồi `IS_LIGHT_OS` → trả về **`1` (`LEVEL_LOW`, thang đảo!)** | `<clinit>` tĩnh mỗi process (nhưng `ro.*` vốn bất biến sau `init`) | `OplusAnimationUtils.getPlatformAnimation()` → luôn map `201981966/69/72/73` → `*_low` (`201982011..14`: 283/162/183 ms, linear exit) | **`CONFIRMED`** |
| **`ro.oplus.gaussianlevel`** | `my_product/build.prop:105,130` (`1`) → `init` | `OplusPlatformLevelUtils.getPlatformGaussianLevel()` → `1` | `<clinit>` tĩnh; `OplusBlurViewUtils.getGaussianLevelSupport()` bọc per-call | `1 != 1` → **`false` ở mọi `anim_level`** ⇒ `OplusBlurViewUtils.isSupportBlur()` luôn `false` | **`CONFIRMED`** |
| **`ro.oplus.os_type`** | `my_stock/build.prop:22` (`light_low`), `getprop.txt:2573` | SystemUI `FeatureOption`, Keyguard `FeatureOption`, `ZygoteProcessExtImpl`, `ComponentResolver` đều so sánh **`== "light_base"`** | `<clinit>` tĩnh (`debug.ro.oplus.os_type` vắng mặt) | Toàn bộ nhánh `== "light_base"` trả về **`false`** trên `RMX3943` | **`CONFIRMED`** |
| **`com.android.systemui.gauss_blur_disabled`** | `my_product/etc/extension/com.oplus.app-features.xml:41` → `/data/system/config_feature.db` (row `_id=50`, `parameters=NULL`) | `AppFeatureProviderUtils.isFeatureSupport()` = row exists | `NotificationFeatureOption.<clinit>` (SystemUI) | `OplusBlurStartable.start()` bỏ qua `Blur.initBlur()`; `NotificationMaterialColorExImpl.isSupported()` trả `false` → `NO_BLUR_*` | **`CONFIRMED`** |
| **`com.oplus.appcompat.texture_effect.Enable`** | **Không được khai báo** trên `RMX3943` | 5 package đọc `getBoolean(..., false)` → luôn `false` | Tĩnh/khởi tạo `COUIMaterialStateManager` | `MATERIAL_FEATURE_ENABLE=false` ⇒ spotlight (flag 4) & caustic shadow (flag 8) luôn tắt dù `MATERIAL_BLUR_ENABLE=true` | **`CONFIRMED`** |
| **`oplus.software.windowanimaiton.light`** | `my_product/etc/extension/com.oplus.oplus-feature.xml:39` (`true`) | `OplusFeatureConfigManager.hasFeature(...)` | Tĩnh trong `OplusWindowAnimationManager.isLightOS` & `TransitionAnimationExtImpl` | `getWindowCornerRadius()` trả **`0.0f`** và tắt bo góc XML animation ở mọi `anim_level` | **`CONFIRMED`** |
| **`com.android.launcher.light_weight_os`** | `my_stock/.../com.oplus.app-features.xml:10` → `config_feature.db` | `jj.gdd.gde()` (`OplusLauncher`) | Tĩnh per Launcher process | Giữ `isLightEnterRecentsAnimation()`, `isLightFolderAnimation()`, `isDisableWallPaperZoomOut()`, `isPagePreviewDisableBlur()` luôn `true` | **`CONFIRMED`** |
| **`app_v2.xml` (`com.oplus.blur`)** | `/my_stock/etc/config/app_v2.xml:20` (`<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>`) | **Parser Java `UNRESOLVED`** (không có trong repo) | Package scan lúc boot (`INFERRED`) | `pm path` rỗng, `dumpsys package` không tìm thấy `com.oplus.blur` | **`NARROWED`** (hệ quả `CONFIRMED`, parser `UNRESOLVED`) |

---

## 3. Kiểm định lại đường nạp & làm mới `/data/system/config_feature.db`

Bằng chứng Phase 04 (`F-4.03`, `evidence-log.md` S0.2/S0.2b/S1b–S1d):
1. **Xác minh thực nghiệm (`CONFIRMED`):**
   - `AppFeatureProvider` chạy trong tiến trình `android` (`system_server`), authority `com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider`, cơ sở dữ liệu `/data/system/config_feature.db` (212,992 bytes), bảng `app_feature(_id, featurename, parameters, lists)` cùng hai bảng dual-SIM `app_feature_first` / `app_feature_second`.
   - Quyền ghi yêu cầu `oplus.permission.OPLUS_COMPONENT_SAFE` (`uid 2000` bị từ chối bằng `SecurityException`, `uid 0` thành công).
   - Xóa row `_id=50` lúc runtime **không** tự cập nhật SystemUI đang chạy (`pid 7381`); chỉ sau khi kill và khởi động lại SystemUI (`pid 4694`), `OplusBlurStartable.start()` mới đọc trạng thái mới và gọi `Blur.initBlur()` (`ServiceConnector` log xuất hiện).
2. **Điểm chưa xác minh độc lập (`UNRESOLVED`):**
   - Phase 04 ghi: *"ConfigManager.execAppFeatureInit() re-imports the XML at every boot, so runtime deletions are not persistent."* Tuy nhiên, **mã nguồn/smali của `ConfigManager.execAppFeatureInit()` không nằm trong repo**, và Phase 04 `evidence-log.md` không có bước reboot kiểm chứng lại DB sau khi xóa row `_id=50`.
   - Do đó, tuyên bố *"reboot luôn luôn ghi đè lại toàn bộ các dòng bị xóa"* được gắn verdict **`NARROWED` / `UNRESOLVED`** (nhiều khả năng đúng cho cơ chế OEM, nhưng còn thiếu chứng cứ đối chiếu `diff` DB trước/sau reboot hoặc mã nguồn `execAppFeatureInit()`). Các giả thuyết thay thế chưa bị loại trừ hoàn toàn: (a) chỉ tái nạp khi hash/version XML đổi hoặc lần boot đầu sau OTA, (b) tái nạp theo kiểu upsert (ghi lại khóa trong XML nhưng không xóa khóa tự chèn như `texture_effect.Enable`).

---

## 4. Quy tắc ưu tiên thực tế (Theo từng reader, KHÔNG suy từ tên partition)

Không có quy tắc toàn cục dạng "partition X luôn thắng partition Y" vì trong phạm vi đã kiểm chứng (`ws3.5-overlays-config.md:124`), **mỗi feature quyết định chỉ được khai báo trên đúng 1 partition** (trừ `oplus.software.adaptive_smooth_animation` khai báo trùng giá trị `true` ở cả `my_product` và `my_stock`).

Thứ tự ưu tiên **theo từng reader** thực sự chi phối hành vi trên `RMX3943`:
1. **Lớp cài đặt gói (`app_v2.xml`)** chặn cứng `com.oplus.blur` trước mọi cờ runtime.
2. **Các property `ro.*` và `oplus.software.*`** luôn vượt lên trên `persist.sys.oplus.anim_level` ở các nhánh đọc chúng (`OplusPlatformLevelUtils`, `OplusBlurViewUtils`, `OplusWindowAnimationManager`).
3. **Các khóa `AppFeature` âm tính (`gauss_blur_disabled`)** cắt ngắn (short-circuit) ngay cả khi `anim_level=1` mở khóa `ScrimUtil` và `MaterialColorManager`.
4. **Cờ `AppFeature` vắng mặt (`texture_effect.Enable`)** luôn rơi về giá trị default trong code (`false`).
5. **Khóa `Settings.System`** chỉ có hiệu lực sau khi các cổng `anim_level <= 2` và theme check đi qua (`COUIMaterialStateManager`).
6. **Rủi ro split-brain do cache lệch thời điểm:** Đổi `persist.sys.oplus.anim_level` không reboot làm các reader động (`RenderNode`, `OplusViewSeamlessTransition`, `InternalPopupWindowExtImpl`) lệch ngay lập tức với các reader tĩnh (`system_server`, `SystemUI`, `Launcher`).
