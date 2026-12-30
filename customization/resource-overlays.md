# Runtime Resource Overlays (RRO) & Vendor XML Configuration

## 1. OPlus RRO & Logical Partition Overlay Architecture

ColorOS decouples hardware SKU, brand (OPPO / OnePlus / realme), and regional (`CN01` / `EX01` / `EUEX` / `IN`) behavior from base APKs using two complementary mechanisms (**Strong evidence** — [Itosang/ColorFeatureEnhance](https://github.com/Itosang/ColorFeatureEnhance), [BrittoDevForge/BlurEnabler_KernalSU_Module](https://github.com/BrittoDevForge/BlurEnabler_KernalSU_Module), [android.com](https://developer.android.com/)):

1. **Runtime Resource Overlays (RROs):**
   - Standard Android resource overlay APKs targeting `android`, `com.android.systemui`, `com.android.settings`, `com.android.launcher`, or `oplus-framework-res` / `framework-oplus-res`.
   - Located across `/product/overlay/`, `/my_product/overlay/`, `/my_region/overlay/`, and `/vendor/overlay/`.
   - **Android 17 (API 37) RRO Constraint:** Android 17 enforces stricter window metric bounds and dynamic display metric handling; legacy RROs overriding static display dimensions or system bar insets may behave unexpectedly or fail validation if they rely on deprecated static metrics (**Strong evidence** — [developer.android.com](https://developer.android.com/)).
2. **OPlus Extension Feature XMLs (`etc/extension/`):**
   - Unlike standard AOSP `/etc/permissions/*.xml`, OPlus places proprietary feature switches across **multiple partitions** (verified directly in `oplus_dump` from `RMX3943`):
     - `/my_product/etc/extension/com.oplus.app-features.xml` & `feature_*.xml` (e.g., `feature_com.android.launcher.xml`, `feature_com.android.systemui.xml`, `feature_com.oplus.athena.xml`, `feature_layout_4_6.xml`)
     - `/my_product/etc/extension/com.oplus.oplus-feature.xml`
     - `/my_stock/etc/extension/com.oplus.app-features.xml` & `com.oplus.oplus-feature.xml` (discovered in `RMX3943` `GDPR_realme-Light` dump! Holds `com.android.launcher.light_weight_os`, `com.android.launcher.OVERLAY_DISABLED`, `com.oplus.wallpapers.os_version_type=LIGHT_WEIGHT`, `com.android.systemui.support_keyguard_widget=false`)
     - `/my_region/etc/extension/com.oplus.oplus-feature.xml`
     (**Verified** — `oplus_dump`, `ColorFeatureEnhance/README.md`, `BlurEnabler_KernalSU_Module/README.md`).

---

## 2. How KernelSU Modules Override Extension XMLs

Because `/my_product` and `/my_region` are read-only erofs/ext4 partitions, root modules use **early-boot bind-mounts** rather than modifying partitions (**Verified** — `ColorFeatureEnhance`, `BlurEnabler_KernalSU_Module`):

### Pattern A: Static / Editor-Driven Bind-Mount (`ColorFeatureEnhance`)
- Stores edited XML copies under `/data/adb/modules/ColorOSFeaturesEnhance/my_product/etc/extension/` and `my_region/etc/extension/`.
- `post-fs-data.sh` executes recursive `mount --bind` over `/my_product/etc/extension/...` and `/my_region/etc/extension/...` before `system_server` parses feature XMLs.
- **Note:** `ColorFeatureEnhance` explicitly states: *"Requires Root, does not support overlayfs mounting"* — bind-mount is used directly (**Verified**).

### Pattern B: Dynamic OTA-Safe RAM Patching (`BlurEnabler_KernalSU_Module`)
- At `post-fs-data.sh`, copies the stock `/my_product/etc/extension/*.xml` files into a temporary/module RAM path, strips disable flags (`gauss_blur_disabled`, `pan_view_gauss_blur_disabled`) and injects enable flags (`com.oplus.wallpapers.wallpaper_blur`), then bind-mounts the patched copy back.
- **Advantage:** Survives OTA updates safely without shipping stale XMLs from another firmware build (**Verified**).

---

## 3. Known XML Feature Keys & Patterns

| File | Documented Keys / Domains | Purpose | Evidence |
|---|---|---|---|
| `com.oplus.app-features.xml` | `gauss_blur_disabled`, `pan_view_gauss_blur_disabled` | Explicit kill-switches disabling notification/panel/view Gaussian blur on budget devices | **Verified** (`BlurEnabler_KernalSU_Module`) |
| `com.oplus.app-features.xml` | `com.oplus.wallpapers.wallpaper_blur`, `com.oplus.wallpapers.3d_wallpaper` | Wallpaper blur & 3D wallpaper capability gates | **Verified** (`BlurEnabler`, `ONextBox`) |
| `com.oplus.app-features.xml` | `com.android.launcher.REGION_NAME` (`CN` / `IN` / `EUEX`) | Controls Launcher regional feed (Breeno Feed vs Google Discover) | **Community reported** (XDA / GitHub) |
| `com.oplus.oplus-feature.xml` | `oplus.software.*` flags (e.g., `oplus.software.speech_assist_for_breeno`) | System-wide `OplusFeatureConfigManager.hasFeature()` declarations | **Verified** ([github.com](https://github.com/)) |

---

## 4. Verified Target Device XML Map (`RMX3943_17.0.0.110(EX01)`)

Inspection of `oplus_dump` confirms that **`my_product` AND `my_stock` must both be handled** by a KernelSU-Next `post-fs-data.sh` bind-mount module:
- **`/my_product/etc/extension/com.oplus.app-features.xml`:** Contains `com.android.systemui.gauss_blur_disabled`, `com.android.systemui.pan_view_gauss_blur_disabled`, `com.android.systemui.light_os`, `com.android.systemui.kg_light_os_level=2`, `com.android.systemui.apply_light_os_qs_tile=false`, `com.android.systemui.disable_clock_crop_mix_color=true`, `com.oplus.wallpapers.wallpaper_blur=0`, `com.oplus.wallpapers.LIGHT_WEIGHT_OS_FUNC`, `athena.kill.light.os`.
- **`/my_product/etc/extension/feature_com.android.systemui.xml`:** Contains `com.android.systemui.disable_volume_blur`.
- **`/my_product/etc/extension/feature_com.android.launcher.xml`:** Contains `com.android.launcher.home_gesture_light_animation`.
- **`/my_product/etc/extension/com.oplus.oplus-feature.xml`:** Contains `oplus.software.windowanimaiton.light` and `oplus.software.support_lite_livealert`.
- **`/my_stock/etc/extension/com.oplus.app-features.xml`:** Contains `com.android.launcher.light_weight_os`, `com.android.launcher.OVERLAY_DISABLED`, `com.oplus.wallpapers.os_version_type=LIGHT_WEIGHT`, `com.oplus.wallpapers.video_wallpaper=false`, `os.personalization.wallpaper.live_wallpaper.disable=true`, `com.android.systemui.support_keyguard_widget=false`.
