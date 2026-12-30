# LightOS vs. Full ColorOS 17 Comparison

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification
> **Profiles Compared:** `RMX3943` (`GDPR_realme-Light` / `light_low` / `C_series` / `RMX3943_17.0.0.110(EX01)`) vs. `PMX110` (`domestic_OPPO` / `full` / `Find_series` / `PMX110_17.0.0.109(CN01)`)
> **Note:** Both run ColorOS 17 (`V17.0.0`, `ro.build.version.sdk=37`, `ro.build.version.oplus.api=40`, `sub_api=23`), isolating profile/SKU differences from major OS version differences.

---

## 1. Core Classification & Property Matrix

| Dimension / Property | LightOS (`RMX3943`) | Full (`PMX110`) | Section 14 Category | Evidence |
|---|---|---|---|---|
| `ro.oplus.image.my_stock.type` | `GDPR_realme-Light` | `domestic_OPPO` | `REGIONAL`, `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| `ro.oplus.os_type` | `light_low` | `full` | `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| `ro.oplus.lightos` | `true` | Absent (`false` implied) | `PERFORMANCE`, `COSMETIC` | `VERIFIED` |
| `ro.vendor.oplus.config.go` | `true` | Absent | `PERFORMANCE`, `UNKNOWN` | `VERIFIED` |
| `ro.oplus.product.series` | `C_series` | `Find_series` | `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| `persist.sys.oplus.anim_level` | `4` (stock `my_product/build.prop:250`), `3` (live) | `1` (`my_product/build.prop`) | `PERFORMANCE`, `COSMETIC` | `VERIFIED` |
| `ro.oplus.gaussianlevel` | `1` (pins `isSupportBlur()=false`) | Absent (falls back to `sGpuLevel`/`3`) | `PERFORMANCE`, `COSMETIC` | `VERIFIED` |
| `ro.oplus.animationlevel` | Unset (falls back to `1` via `IS_LIGHT_OS`) | Absent (falls back to `sGpuLevel`/`3`) | `PERFORMANCE`, `COSMETIC` | `VERIFIED` |
| `ro.oplus.ltw.ability_level` | `light` | `full` | `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| `ro.oplus.blo.level` | Absent | `1` (`my_stock/build.prop:24`) | `UNKNOWN` | `VERIFIED` (decl) |
| `ro.oplus.osense_app_memcg` | Absent in `prop.txt` | `true` | `PERFORMANCE` | `VERIFIED` |
| `ro.oplus.osense.omq_enable` | Absent in `prop.txt` | `true` | `PERFORMANCE` | `VERIFIED` |
| `ro.oplus.tstage.optimization` | Absent in `prop.txt` | `true` | `PERFORMANCE` | `VERIFIED` |
| `ro.oplus.preload.miniprogram` | `true` | `true` | `PERFORMANCE` | `VERIFIED` |
| `ro.oplus.iopgp.enable` | `true` | `true` | `PERFORMANCE` | `VERIFIED` |
| `oplus.software`/`hardware` non-radio count | `48` | `295` | `IMPLEMENTATION_DEPENDENT` | `VERIFIED` (`device-tiers.md:16`) |

---

## 2. Package Policy (`app_v2.xml`) & Feature Flags

| Mechanism | LightOS (`RMX3943`) | Full (`PMX110`) | Impact |
|---|---|---|---|
| `app_v2.xml` total lines/rules | `31` lines (incl. `com.oplus.blur`, `aiwidgets`, `leftscreen`, `nearcomm`, `dfs`, `qualityprotect`, `beaconlink`, `heytap.wallet`) | **`8` rules** (`beaconlink` `memory="4"` only; **no `com.oplus.blur` rule**) | `RMX3943` strips `BlurService` before PMS install (`F-4.01`) |
| `com.oplus.appcompat.texture_effect.Enable` | **Absent** (default `false`) | `boolean:true` (`my_stock`) | Enables spotlight + caustic shadow only on Full |
| `com.oplus.systemui.livealert_effect_light.enable` | Absent | `boolean:true` (`my_stock`) | Live Alerts lighting effect |
| `com.oplus.systemui.enable_lightfeature_notificationshade` | Absent | `boolean:true` (`my_stock`) | Light-feature notification shade |
| `com.oplus.systemui.media_immersive_fullscreen` | Absent | `boolean:true` (`my_stock`) | Immersive media fullscreen |
| `com.android.launcher.INDICATOR_BREENO_ENTRY_ENABLE` | Absent | `boolean:true` (`my_stock`) | Breeno launcher entry (`REGIONAL`) |
| `com.android.systemui.gauss_blur_disabled` | **Present** (`_id=50`, `parameters=NULL`) | Absent | Skips `Blur.initBlur()` on `RMX3943` |
| `com.android.systemui.pan_view_gauss_blur_disabled` | **Present** (`_id=231`, `parameters=NULL`) | Absent | Disables pan-view Gaussian blur |
| `com.android.systemui.light_os` | **Present** (`my_product`) | Absent | LightOS SystemUI flag |
| `com.android.launcher.light_weight_os` | **Present** (`my_stock`) | Absent | Pins light recents/folder/wallpaper-zoom/preview-blur |
| `com.android.launcher.OVERLAY_DISABLED` | **Present** (`my_stock`) | Absent | Disables launcher overlay |
| `oplus.software.windowanimaiton.light` | **Present** (`my_product`) | Absent | Forces `windowCornerRadius=0.0f` and light rotation |
| `com.oplus.wallpapers.os_version_type` | `LIGHT_WEIGHT` | `FULL_WEIGHT` | Wallpaper capability profile |
| `com.oplus.wallpapers.wallpaper_blur` | `int:0` | Absent | Disables wallpaper blur on `RMX3943` |
| `com.oplus.ridermode.light_os` | `int:4` | `int:0` | Higher light cap on `RMX3943` |
| `com.oplus.oassist.light_os_level` | `int:2` | `int:0` | OAssist light cap on `RMX3943` |

---

## 3. Capabilities **Shared** Between LightOS and Full ColorOS 17

Crucially, `RMX3943` is **not** a stripped-down AOSP build; several ColorOS 17 capabilities remain present on both profiles:

| Shared Capability | Evidence on `RMX3943` | Evidence on `PMX110` |
|---|---|---|
| `oplus.software.adaptive_smooth_animation` | `true` (`my_product` & `my_stock`) | `true` (`my_stock`) |
| `com.oplus.icons.icon_config` G2 curvature | `"smooth_corner_g2": 53.57143, "smooth_weight_g2": 3.0` | Same (`firmware-versions.md:11`) |
| `ro.oplus.fusionlight` | `true` (sensor/display CT fusion only) | `true` |
| `coui_blur_enable` base resource | `true` (`SystemUI` base APK, not overridden by RRO) | Full COUI stack |
| `ro.surface_flinger.supports_background_blur` | `1` (`getprop.txt:2734`) | Platform default |
| `ro.oplus.preload.miniprogram` / `ro.oplus.iopgp.enable` | `true` / `true` | `true` / `true` |
| `OSense 3.00` (`POLICY_CLEAN`, `POLICY_OFREEZER`, `POLICY_PRELOAD`) | Present (`10` custom memory blocks) | Present (`omq_enable=true`, `osense_app_memcg=true`) |
| `com.android.systemui.qs_deform_enable` | Declared `true` (but unread decoy in code; deformation is unconditional!) | Not declared in inspected XML |
| `my_aimodel` ext partition | Absent | Added to `ro.build.oplus_ext_partitions` |

---

## 4. Formal Evidence Record

### `L-CLS-08` — LightOS (`RMX3943`) vs Full (`PMX110`) diverges primarily via `app_v2.xml`, `ro.*` overrides, and partition XMLs rather than a separate APK codebase
- **Evidence level:** `STRONG EVIDENCE` (`research.db:occurrences`, `device-tiers.md`, `configuration-differences.md`, `F-4.01`)
- **Firmware identity:** `RMX3943_17.0.0.110(EX01)` vs `PMX110_17.0.0.109(CN01)`
- **Device identity:** `RMX3943` (`RE6092`) vs `PMX110` (`OP659FL1`)
- **Package:** Multi-package (`my_product`, `my_stock`, `SystemUI`, `OplusLauncher`, `framework`)
- **Configuration mechanism:** Build-time properties, `app_v2.xml`, `com.oplus.app-features.xml`, `com.oplus.oplus-feature.xml`
- **Original identifier:** `ro.oplus.os_type`, `ro.oplus.lightos`, `com.oplus.blur`, `com.oplus.appcompat.texture_effect.Enable`, `oplus.software.windowanimaiton.light`
- **Source artifact:** `phase-02-configuration-discovery/comparisons/device-tiers.md`, `configuration-differences.md`, `phase-02-configuration-discovery/source-acquisition/external_dumps/PMX110/my_stock/etc/config/app_v2.xml`, `phase-04-runtime/findings.md` (`F-4.01`)
- **Source class and method:** N/A (cross-build configuration comparison)
- **Source line or bytecode offset:** `PMX110/my_stock/build.prop:2,24`; `RMX3943/my_stock/etc/config/app_v2.xml:20`
- **Minimal relevant excerpt:** `PMX110` has `8` `app_v2.xml` rules with no `com.oplus.blur` exclusion and declares `com.oplus.appcompat.texture_effect.Enable=boolean:true`.
- **Technical explanation:** Both builds share ColorOS 17 API 40 / sub-API 23 and even share `adaptive_smooth_animation` and G2 icon curvature. Flagship vs LightOS behavior is shaped by removing `BlurService` via `app_v2.xml`, adding kill-switch XML rows, omitting `texture_effect.Enable`, and pinning `ro.oplus.lightos=true` / `ro.oplus.gaussianlevel=1`.
- **Dependencies:** Partition `build.prop` and `etc/extension/` XML layers.
- **Known limitations:** Full `PMX110` APK decompilation is not in this repository; comparisons are configuration-level only.
- **Contradictory evidence:** None.
- **Relevance to RMX3943:** Clarifies that many ColorOS 17 visual codepaths are already shipped inside `RMX3943`'s APKs.
- **Relevance to Blurnie:** Identifies the exact configuration delta between LightOS and Full ColorOS 17 so Blurnie knows what is missing by config vs missing by hardware/binary.
