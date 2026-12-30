# Phase 02 Executive Summary

**Target Environment:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), Firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 (`V17.0.0`, API 37), Dimensity 6300 (`MT6835`, Mali-G57 MC2, `8GB` RAM, `720x1604` LCD).

## 1. Key Structural & Architectural Findings

1. **`my_extension` Is `/<partition>/etc/extension/`, Not a Standalone Root Partition (VERIFIED):**
   - Across `RMX3943`, ColorOS 17 flagship `PMX110` (`21,085` files), OxygenOS 16 `CPH2767` (`20,598` files), and ColorOS 15 `OPLUS_OSSI` (`15,762` files), zero files exist under `/my_extension/`. Feature flags and subsystem tuning live inside `/my_product/etc/extension/`, `/my_stock/etc/extension/`, `/my_region/etc/extension/`, and `/my_carrier/etc/extension/`, alongside `/<partition>/overlay/` RRO APKs and `*/etc/permissions/*.xml`. Flagship `PMX110` adds a new partition `my_aimodel` (`ro.build.oplus_ext_partitions`), not `my_extension`.
2. **Deep LightOS Pruned Configuration Profile on `RMX3943` (VERIFIED):**
   - Despite `8GB` RAM and runtime `sys.oplus.high_end_device=true`, `RMX3943` boots `ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.vendor.oplus.config.go=true`, `ro.oplus.image.my_stock.type=GDPR_realme-Light`, `persist.sys.oplus.platformlevel=c:2,g:2`, `sys.oplus.device_level=3`, `sys.oplus.blur.level=3`, and `persist.sys.oplus.anim_level=3`.
   - Static XMLs in `my_product` and `my_stock` explicitly inject kill-switches (`gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `disable_volume_blur`, `wallpaper_blur=0`, `com.android.launcher.OVERLAY_DISABLED`, `com.android.launcher.light_weight_os`, `home_gesture_light_animation`, `oplus.software.windowanimaiton.light`) and tier downgrades (`light_os_level=2` across SmartSidebar, Gallery, MagicStudio, OAssist; `ridermode.light_os=4`).
3. **ColorOS 17 Rendering & Blur Pipeline Evolution (VERIFIED in `c17-statusbar`, `TrueColorOS`, `Matte`):**
   - ColorOS 17 SystemUI transitions live glass/acrylic effects to `com.oplus.posteffect.BlurDrawable` + AGSL `RuntimeShader` (`DrawableShader`, `BlurDrawableShaderBaseStringKt`, `OpticsEffect`, `GradientStrokeEffect`, `InnerShadowEffect`) driven by `PlatformBlurHelper`, `ViewBlurProxy`, and `NotificationBlurMode`.
   - ColorOS 17 also introduces explicit `Settings.System` material gates (`system_material_blur_enable`, `animationBlurrySwitch`, `system_material_stroke_enable`), startup debug overrides (`debug.systemui.gaussblur_level`, `debug.systemui.anim_level`), `G2` icon super-ellipse curvature (`com.oplus.icons.icon_config`), and selective LightOS hybrid flags (`qs_deform_enable=true`, `apply_light_os_qs_tile=false`, `ro.oplus.fusionlight=true`).

## 2. Root-Cause Investigation: Why `persist.sys.oplus.anim_level=1` Causes Visual Inconsistencies While Levels `3–4` Are Stable

**Evidence Classification:** **STRONG EVIDENCE** (combining verified `RMX3943` XML/prop state + verified `PMX110` flagship baseline + verified ColorOS 17 `Matte`/`TrueColorOS`/`c17-statusbar` source) with **INFERRED** SystemUI branch specifics pending on-device `OplusSystemUI` bytecode audit.

When `persist.sys.oplus.anim_level` is forced to `1` on `RMX3943` (note that `prop.txt` even shows a split runtime state: `persist.sys.oplus.anim_level=3` while `sys.oplus.anim_level=1`), the UI breaks into **conflicting rendering branches across six independent gating layers**:

| Gating Layer | State at `anim_level=1` Override on `RMX3943` | State at `anim_level=3` or `4` |
| :--- | :--- | :--- |
| **1. `anim_level` branch** | Requests Tier-1 flagship translucent containers, QS glass framing, or complex launcher transitions | Selects lightweight/opaque card & gesture paths (**Aligned**) |
| **2. `my_product`/`my_stock` Blur XMLs** | **`gauss_blur_disabled`**, **`pan_view_gauss_blur_disabled`**, **`disable_volume_blur`**, **`wallpaper_blur=0`** remain **hard-enabled** in read-only XMLs! | Same non-blur branches expected (**Aligned**) |
| **3. SystemUI `ScrimUtil` & Blur Props** | **`sys.oplus.blur.level=3`** (`ScrimUtil` level 3..5 = skip card blur / solid fill per `Matte.java`), **`ro.oplus.gaussianlevel=1`**, **`debug.systemui.gaussblur_level`** unset | Level `3–4` matches `ScrimUtil` non-blur solid scrim expectation (**Aligned**) |
| **4. Control Center Material Settings** | `system_material_blur_enable`, `animationBlurrySwitch`, and `system_material_stroke_enable` remain unset unless explicitly written (`TrueColorOS`) | Non-blur material fallback (**Aligned**) |
| **5. Launcher & Wallpapers LightOS** | **`com.android.launcher.OVERLAY_DISABLED`**, **`light_weight_os`**, **`home_gesture_light_animation`**, and `com.oplus.wallpapers.os_version_type=LIGHT_WEIGHT` stay active (unlike `PMX110` `FULL_WEIGHT` + `enable_lightfeature_notificationshade`) | Consistent non-overlay LightOS Launcher (**Aligned**) |
| **6. Graphics Backend** | `debug.renderengine.graphite=false` + `ro.oplus.bufferqueue.count_minus1=1` + `MT6835` Mali-G57 MC2 | Designed workload budget (**Aligned**) |

**Mechanism of Visual Inconsistency (`anim_level=1`):**
Forcing `persist.sys.oplus.anim_level=1` alone switches only the property-driven animation/layout tier into expecting frosted/translucent surfaces and flagship transition choreography, **while XML kill-switches (`gauss_blur_disabled`, `OVERLAY_DISABLED`), static `ro.oplus.gaussianlevel=1`, `sys.oplus.blur.level=3`, `LIGHT_WEIGHT` wallpapers, and unset `system_material_*` settings simultaneously suppress the underlying Gaussian blur drawables and shader textures.** Containers rendered with semi-transparent glass alpha over uninitialized or disabled blur buffers produce washed-out scrims, broken contrasts, missing background blurs, or mismatched launcher/SystemUI handoffs. Setting `anim_level` to `3` or `4` keeps all six layers synchronized on the cohesive non-blur `LightOS` codepath.

*(Furthermore, `persist.sys.oplus.anim_level=1` IS no longer the sole gate in ColorOS 17—`debug.systemui.gaussblur_level`, `system_material_blur_enable`, `animationBlurrySwitch`, `gauss_blur_disabled`, `light_os`, and `OVERLAY_DISABLED` complement or supersede it.)*

## 3. Quantitative Discovery Totals

- **Sources Audited:** `1` complete local dump + `prop.txt` (`168` files), `3` external firmware partition extractions + `all_files.txt` (`699` config files, `57,445` total ROM paths scanned), `5` public GitHub modding repositories.
- **Database Entities (`coloros17.db`):** `1,503` unique features, `3,757` system properties, `875` configuration keys, `344` package records, `290` overlay APKs, `10,935` provenance-linked occurrences.
