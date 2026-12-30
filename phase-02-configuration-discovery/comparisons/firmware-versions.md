# Cross-Version Comparison: ColorOS 15 → OxygenOS 16 → ColorOS 17

Tracks verified configuration evolution across our 3 inspected OS generations: `OPLUS_OSSI` (ColorOS 15 / Android 15), `CPH2767` (OxygenOS 16 / Android 16), and `PMX110` + `RMX3943` (ColorOS 17 / Android 17), plus `c17-statusbar` / `TrueColorOS` / `Matte`.

## 1. Timeline of Structural Changes

| Subsystem | ColorOS 15 (`OPLUS_OSSI`) | OxygenOS 16 (`CPH2767`) | ColorOS 17 (`PMX110` & `RMX3943`) |
| :--- | :--- | :--- | :--- |
| **Root Partition Set (`ro.oplus.components.list`)** | `base,my_product,my_heytap,my_stock,my_region,my_carrier,my_bigball,my_manifest` | Same `8` logical components | Same `8` logical components + **`my_aimodel`** added to `ro.build.oplus_ext_partitions` on `PMX110` |
| **Extension Layout** | `/<partition>/etc/extension/` + legacy `realme_product_rom_*` XMLs in `my_product` | Consolidated modular `feature_*.xml` + `my_product/cust/<REGION>/overlay/` | Consolidated `feature_*.xml` + country subdirs (`appfeature.country.dynamic_features.xml`); `trigger_manifest.xml` (`onTrigger action="countrySwitch"`) |
| **Icon Shape Geometry (`com.oplus.icons.icon_config`)** | Absent in `my_stock` inspected XML | `{"smooth_corner": 30, "smooth_weight": 0.99, "min_corner": 30}` | **Adds G2 curvature:** `"smooth_corner_g2": 53.57143, "smooth_weight_g2": 3.0` (both `RMX3943` & `PMX110`) |
| **Blur & Scrim Control** | `persist.sys.oplus.anim_level` (`4` on `OPLUS_OSSI` LightOS) + `gauss_blur_disabled` | `anim_level=1`; SystemUI/Framework blur without ColorOS 17 `gaussblur_level` gate | Adds **ColorOS 17-only `debug.systemui.gaussblur_level`** (`ScrimUtil.DEBUG_LEVEL`, verified in `Matte` & `TrueColorOS`), `debug.systemui.anim_level`, `system_material_blur_enable`, `system_material_stroke_enable`, `animationBlurrySwitch`, and AGSL `com.oplus.posteffect.agsl.DrawableShader` |
| **QS Tile Deformation** | Not declared (`apply_light_os_qs_tile` only) | Not declared in inspected XMLs | `com.android.systemui.qs_deform_enable=true` + `TileDeformOutlineProvider` (`c17-statusbar`) |
| **UniRender / Compose Engine** | Not seen | `persist.sys.feature.compile.re.cache.miss=1` | `ro.oplus.sys.unirender.composeuni.enable=1` (`PMX110`), `persist.sys.oplus.unirender.upgrade_migrate_ver=V.R4T2.5173371...` (`RMX3943`) |
| **Fingerprint Overlay Format** | `SystemUIFingerprintRes_{CCYH,...}.apk` (`7` APKs) | `SystemUIFingerprintRes_17_0_{FY,HY,...}_{Icon,Press}.apk` (`22` APKs, pre-seeded 17_0 assets in OOS16.0.10) | `SystemUIFingerprintRes_17_0_New_{FY,HY,...,MelodicStream}_{Icon,Press}.apk` (`22` APKs) |
| **Launcher Card / Search** | `com.oppo.quicksearchbox.pull_default_entrance` OPPO-only JSON | Adds Realme `40-max` rule to `pull_default_entrance`; expands `entrance_blacklist` models | Expands `entrance_blacklist` to `RMX5341..5343`, `CPH2945..3005`, etc. |
| **AppFunctions Schema** | Absent | Absent (`google-aicore` present) | `appfeature_appfunction_schema_comparison.xml` + `feature_app_function.xml` on `RMX3943` |

## 2. Which Legacy Tweaks Changed or Broke in ColorOS 17

1. **`persist.sys.oplus.anim_level=1` Alone Is No Longer Sufficient:** Effective on older ColorOS 12–14 builds where fewer `app_feature` XML gates existed, in ColorOS 15–17 LightOS (`RMX3943`), `my_product` and `my_stock` enforce separate kill-switches (`gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `OVERLAY_DISABLED`, `light_os`, `home_gesture_light_animation`) plus `Settings.System` keys (`system_material_blur_enable`, `animationBlurrySwitch`) and `debug.systemui.gaussblur_level`.
2. **Non-Root Fabricated Overlays Blocked:** `cmd overlay fabricate` fails for ADB/Shizuku shell UID 2000 on Android 16/17 (`Matte/README.md`), shifting non-root mods toward `debug.systemui.*` + `settings put system/secure`, while KernelSU/root remains mandatory for persistent XML/RRO overrides.
3. **SystemUI Render Architecture Transitioned to AGSL `DrawableShader`:** ColorOS 17 replaces static blur bitmaps/simple layers in flagship SystemUI with `BlurDrawable` + AGSL shaders (`OpticsEffect`, `GradientStrokeEffect`, `InnerShadowEffect`) managed via `PlatformBlurHelper` (`c17-statusbar`). This changes shader uniform hooks and invalidates pre-C17 SystemUI Xposed mods.
