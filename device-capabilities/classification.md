# Device Capability Classification in OPlus Firmware

## 1. Multi-Layer Capability Gating

OPlus (OPPO, OnePlus, realme) differentiates budget, midrange, and flagship software experiences using four layered mechanisms rather than compiling separate OS builds per SKU (**Strong evidence** — `TrueColorOS`, `ColorFeatureEnhance`, `BlurEnabler_KernalSU_Module`, `ONextBox`):

### Layer 1: System Properties (`build.prop` / `my_product/build.prop`)
- **`persist.sys.oplus.anim_level`** (`1` = Flagship, `2` = Midrange, `3` = Low-end/Budget): Primary runtime switch controlling animation complexity, parallel/stacked transitions, and live blur availability (**Verified** — `TrueColorOS`, `AnimLevel`).
- **`ro.oplus.gaussianlevel`**, **`ro.launcher.blur.appLaunch`**, **`ro.oplus.display.disable.volume_blur`**: Secondary OEM blur properties read on some ColorOS generations (**Community reported**).
- **Hardware Identification Props:** `ro.soc.model` (`MT6835` on Dimensity 6300), `ro.board.platform`, `ro.build.version.oplusrom` / `ro.build.version.coloros` (**Verified** — `TrueColorOS/DeviceInfo.kt`).

### Layer 2: Vendor Extension XMLs (`/my_product/etc/extension/` & `/my_region/etc/extension/`)
- **`com.oplus.oplus-feature.xml`** and **`com.oplus.app-features.xml`** declare capabilities queried by `com.oplus.content.OplusFeatureConfigManager.hasFeature(...)` (**Verified** — `ColorFeatureEnhance`, [oppomobile.com](https://open.oppomobile.com/)).
- Budget devices often receive explicit **kill-switch flags** (e.g., `gauss_blur_disabled`, `pan_view_gauss_blur_disabled`) or **omitted capability tags** (e.g., `com.oplus.wallpapers.3d_wallpaper`, `com.oplus.wallpapers.wallpaper_blur`, AI features, high-refresh/extreme-refresh entries) (**Verified** — `BlurEnabler_KernalSU_Module`, `ONextBox`).

### Layer 3: Package Presence & Dependency Checks
- Certain Settings & UI features only appear if companion system APKs are present and enabled in the firmware image:
  - Example (`ONextBox/SettingsRealmeDependencies.kt`): Sleep Capsule requires `com.realme.wellbeing`; Heart Rate requires `com.oplus.heartrate.detect` (**Verified**).
  - Example (`ONextBox/SettingsRefreshRateHooker.kt`): `ScreenRefreshUtils.getExtremeRefreshLevelRate()` gates extreme refresh rates separately from `getGameExceedRefreshRate()` (**Verified**).

### Layer 4: Static & Dynamic RROs (`/my_product/overlay/`, `/my_region/overlay/`)
- Adjust default resource booleans/integers (e.g., blur support/radii, theme defaults, regional layout flags) per product and region (**Strong evidence**).

---

## 2. Regional Classification (`CN01` vs. `EX01` / `EUEX` / `IN`)

- `CustomizeFeatureUtils.isExpVersion()` inside `com.android.settings` (and analogous checks across SystemUI/Launcher) branches runtime behavior between Mainland China (`CN01`) and Export/Global (`EX01`, including `EUEX` and `IN`) (**Verified** — `ColorOS-Archive-To-Open`).
- Regional XMLs in `/my_region/etc/extension/` further restrict or swap features for EU compliance (GDPR, DMA, Google Phone/Discover replacement, Breeno removal, calling/recording limits) (**Strong evidence** — [xdaforums.com](https://xdaforums.com/), `ColorFeatureEnhance`).

---

## 3. Target Device Verified Profile: `realme 14x 5G` (`RMX3943` EU)

Direct inspection of `prop.txt` and `oplus_dump` (`RMX3943_17.0.0.110(EX01)`, OTA `RMX3943_11.H.10_3100_202612011407`) confirms how OPlus classifies this device (**Verified**):

- **Identity & Hardware Props (`prop.txt`):**
  - `ro.vendor.oplus.market.name=realme 14x 5G`, `ro.product.vendor.device=RE6092`, `ro.separate.soft=24723`, `ro.soc.model=MT6835`, `ro.oplus.memory.size=8` (8GB RAM; `ro.oplus.4gb_device=false`), screen `720x1604` (`6.67"`).
  - `ro.build.version.oplusrom=V17.0.0`, `ro.build.version.oplus.api=40` (`sub_api=23`), `ro.build.version.sdk=37`, `ro.oplus.theme.version=17000`.
- **LightOS / Budget Tier Classification (`prop.txt`):**
  - `ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.oplus.product.series=C_series`, `ro.vendor.oplus.config.go=true`, `ro.oplus.ltw.ability_level=light`.
  - `persist.sys.oplus.anim_level=3`, `sys.oplus.device_level=3`, `persist.sys.oplus.platformlevel=c:2,g:2`.
  - `ro.oplus.image.my_stock.type=GDPR_realme-Light`, `ro.oplus.image.system_ext.area=gdpr`, `ro.oplus.pipeline_key=EUEX`.
  - Partition stub state: `my_heytap`, `my_carrier`, `my_bigball`, and `my_company` are `empty` (`version_stub`).
- **XML Feature Gates (`oplus_dump`):**
  - **`my_product/etc/extension/`:**
    - Blur kill-switches: `com.android.systemui.gauss_blur_disabled`, `com.android.systemui.pan_view_gauss_blur_disabled`, `com.android.systemui.disable_volume_blur` (in `feature_com.android.systemui.xml`), `com.oplus.wallpapers.wallpaper_blur=0`.
    - LightOS gates: `com.android.systemui.light_os`, `com.android.systemui.kg_light_os_level=2`, `com.oplus.sys_opt.light_os_level=2`, `com.android.systemui.apply_light_os_qs_tile=false`, `com.android.launcher.home_gesture_light_animation`, `oplus.software.windowanimaiton.light`, `oplus.software.support_lite_livealert`, `athena.kill.light.os`.
    - Enabled features despite LightOS: `com.android.systemui.qs_deform_enable=true`, `com.android.systemui.enable_soa_vfx_in_light_os=true`, `oplus.software.adaptive_smooth_animation`, `oplus.software.view.spring_over_scroller`.
  - **`my_stock/etc/extension/com.oplus.app-features.xml`:**
    - `com.android.launcher.light_weight_os`, `com.android.launcher.OVERLAY_DISABLED`, `com.oplus.wallpapers.os_version_type=LIGHT_WEIGHT`, `com.oplus.wallpapers.video_wallpaper=false`, `os.personalization.wallpaper.live_wallpaper.disable=true`, `com.android.systemui.support_keyguard_widget=false`.
    - `com.oplus.ai.magicstudio.light_os.level=2`, `com.oplus.oassist.light_os_level=2`, `com.oplus.smartsidebar.light_os=2`, `com.oplus.permission.light_os_level=2`.
