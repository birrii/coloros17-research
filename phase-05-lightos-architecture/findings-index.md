# Findings Index — Phase 05.1

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification  
> **Note:** Consolidates Phase 05.1 finding IDs (`L-CLS-*`, `C1`–`C6`, `M1`–`M7`, `UQ-*`) alongside referenced Phase 03.2 (`F-3.*`) and Phase 04 (`F-4.*`) evidence. Exact OEM spellings preserved: `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Classification & Comparison Findings (`L-CLS-01` .. `L-CLS-10`)

| ID | Summary | Evidence Level | Document |
|---|---|---|---|
| **L-CLS-01** | LightOS is a **hybrid 5-plane distributed architecture** (build/partition `ro.*`, SKU `app_v2.xml`, `AppFeatureProvider` SQLite, `OplusFeatureConfigManager`, writable `anim_level` + `<clinit>` caches) — not a single global switch | **VERIFIED** | [classification/lightos-overview.md](classification/lightos-overview.md) |
| **L-CLS-02** | Device classification splits across `ro.oplus.lightos`, `ro.oplus.os_type`, `ro.oplus.image.my_stock.type`, `ro.oplus.gaussianlevel`, and `ro.oplus.animationlevel` | **VERIFIED** | [classification/lightos-overview.md](classification/lightos-overview.md) |
| **L-CLS-03** | Section 14 taxonomy separates `COSMETIC` gates from `PERFORMANCE`, `HARDWARE_DEPENDENT`, `IMPLEMENTATION_DEPENDENT`, `POWER_THERMAL`, `REGIONAL`, and `SECURITY_DEPENDENT` constraints | **VERIFIED** | [classification/lightos-overview.md](classification/lightos-overview.md) |
| **L-CLS-04** | `/my_stock/etc/config/app_v2.xml` disables `com.oplus.blur` (`memory="4,6,8"`, `priority="10"`). Flags RAM class discrepancy: `prop.txt` `ro.oplus.memory.size=8` vs Phase 04 `"6 GB class"` (both match `4,6,8`). Critical 5-state audit of `F-4.01/F-4.04/F-4.05` | **VERIFIED** (file/effect) / **UNKNOWN** (Java parser) | [classification/device-profile.md](classification/device-profile.md) |
| **L-CLS-05** | Group A identifiers & discovered strings (`light_base`/`light_low`/`full`, `GDPR_realme-Light`/`export_realme-Light`/`domestic_OPPO`/`export_OnePlus`, `LIGHT_WEIGHT`/`FULL_WEIGHT`, `product_light`/`product_full`). `ro.oplus.lightos.ams` has 0 repo occurrences | **VERIFIED** / **UNKNOWN** (`lightos.ams`) | [classification/classification-sources.md](classification/classification-sources.md) |
| **L-CLS-06** | `MT6835` is classified *middle* in `oplus-framework-res` yet `RMX3943` ships `ro.oplus.lightos=true` and `ro.oplus.gaussianlevel=1` (`LEVEL_LOW` override paradox) | **VERIFIED** | [classification/hardware-classification.md](classification/hardware-classification.md) |
| **L-CLS-07** | Tier-scale reconciliation + non-visual side effects (`OplusViewCacheRusHelper` off at `1`, `NMS` UX boost off at `1`/`2`, OSense 3.00 / `nandswap` / `hmbird.manager.enable=0`) | **VERIFIED** | [classification/performance-tiers.md](classification/performance-tiers.md) |
| **L-CLS-08** | `RMX3943` (`GDPR_realme-Light`) vs `PMX110` (`domestic_OPPO`) capability matrix & shared features | **VERIFIED** | [comparisons/light-vs-full.md](comparisons/light-vs-full.md) |
| **L-CLS-09** | Cross-version comparison: historical `RMX3943_15.0.0.1011(EX01)` (incl. `NewSoundRecorder.apk` COUI `AnimLevel` `HIGN_END=1..ULTRA_LOW_END=4`) vs `oplus_ossi_dump` vs `CPH2767` vs ColorOS 17 `RMX3943` | **VERIFIED** (historical ref) / **STRONG EVIDENCE** | [comparisons/cross-version.md](comparisons/cross-version.md) |
| **L-CLS-10** | 5-profile cross-device comparison (`RMX3943`, `PMX110`/`PMW110` 1 lineage, `CPH2767`, `oplus_ossi_dump`, `RMX3951`); `com.oplus.blur` disable rule is unique to `RMX3943` among the 4 inspected builds | **VERIFIED** | [comparisons/cross-device.md](comparisons/cross-device.md) |

---

## 2. Cross-Subsystem Conflicts (`C1`–`C6`, `dependencies/conflicts.md`)

| ID | Conflict Summary | Edge / Gate Pair |
|---|---|---|
| **C1** | Transparent material fills computed for a blur the same process refuses to render | `MaterialColorManager` (`anim_level ≤ 2`) vs `gauss_blur_disabled` / `Blur.initBlur` skipped / `com.oplus.blur` absent |
| **C2** | Launcher asserts realtime SF blur support while framework denies it | `ui.gdg.gdi()` (`anim_level=1`) vs `OplusBlurViewUtils.isSupportBlur()=false` (`ro.oplus.gaussianlevel=1`) |
| **C3** | G2 smooth corners enabled while WM forces `0.0f` square window corners | `OplusSmoothRoundedManager.SMOOTH_ON` / `RoundCornerUtil` vs `oplus.software.windowanimaiton.light` |
| **C4** | Flagship underdamped Launcher springs paired with `_low` window transitions | `ta.gdx` (damping `0.84`) vs `OplusAnimationUtils` `_low` (283/162/183 ms, `linear` exit) |
| **C5** | Static blur fallback dropped exactly where live blur is unavailable | `OplusDepthController` skips `OplusStaticBlurView` (`anim_level=1`) vs `Blur.initBlur` skipped |
| **C6** | COUI base material blur turns on while decorative texture half stays locked off | `MATERIAL_BLUR_ENABLE=true` vs undeclared `com.oplus.appcompat.texture_effect.Enable` (`false`) & `stroke=0` |

---

## 3. Group F Suspected-Obsolete Identifiers (`8 / 8`)

All 8 classified in [identifiers/obsolete-identifiers.md](identifiers/obsolete-identifiers.md) as **`Declaration without identified consumer.`** (within acquired scope):

`sys.oplus.anim_level` · `sys.oplus.blur.level` · `sys.oplus.device_level` · `sys.oplus.high_end_device` · `debug.renderengine.graphite` · `ro.oplus.display.disable.volume_blur` · `com.android.systemui.disable_volume_blur` · `com.android.systemui.qs_deform_enable`

---

## 4. Key Carried-Forward Phase 03.2 & 04 Evidence Anchors

| Anchor | Key Fact | Primary Phase 05.1 Cross-Reference |
|---|---|---|
| **`F-3.1-04`** | `MaterialColorManager.access$shouldSetTransparentColors()` zeroes fills at `1`/`2` (and `3` unless keyguard material state) | [consumers/systemui.md](consumers/systemui.md), [reports/root-cause-analysis.md](reports/root-cause-analysis.md) |
| **`F-3.1-11`** | `NotificationMaterialColorExImpl.isSupported()` pinned `false` by `gauss_blur_disabled` → `NO_BLUR_*` | [consumers/systemui.md](consumers/systemui.md) |
| **`F-3.1-12`** | `QSPanelAnimatorManager` animates 2nd QS element only at `1`/`2` | [consumers/systemui.md](consumers/systemui.md) |
| **`F-3.1-13`** | `TileDeformOutlineProvider` unconditional; `qs_deform_enable` dead decoy | [consumers/systemui.md](consumers/systemui.md), [identifiers/obsolete-identifiers.md](identifiers/obsolete-identifiers.md) |
| **`F-3.3-07`** | `OplusBlurViewUtils.isSupportBlur()` hard-`false` (`ro.oplus.gaussianlevel=1`) | [consumers/framework.md](consumers/framework.md) |
| **`F-3.3-12`** | `ro.oplus.os_type` comparisons only match `"light_base"`, never `"light_low"` | [classification/classification-sources.md](classification/classification-sources.md) |
| **`F-3.3-14`** | `GlobalUniRenderRUSHelper` forces ComposeUni off (`sys_global_uni_render_list.xml` absent) | [consumers/framework.md](consumers/framework.md) |
| **`F-3.5-01`** | `com.oplus.appcompat.texture_effect.Enable` undeclared anywhere on `RMX3943` (5 readers) | [identifiers/app-features.md](identifiers/app-features.md), [consumers/coui.md](consumers/coui.md) |
| **`F-3.5-03`** | `OplusAnimationUtils` maps transitions to `_low` (`283/162/183 ms`, `linear` exit) | [animation/spring-selection.md](animation/spring-selection.md) |
| **`F-4.01`** | `/my_stock/etc/config/app_v2.xml` disables `com.oplus.blur` (`memory="4,6,8"`) | [classification/device-profile.md](classification/device-profile.md) |
| **`F-4.02`** | `OplusBlurStartable` gate opens after row delete, `bindService` fails; `160/160` layers `backgroundBlurRadius=0` | [consumers/rendering.md](consumers/rendering.md), [reports/root-cause-analysis.md](reports/root-cause-analysis.md) |
| **`F-4.03`** | `AppFeatureProvider` SQLite DB (`/data/system/config_feature.db`), `OPLUS_COMPONENT_SAFE`, boot XML re-import | [identifiers/app-features.md](identifiers/app-features.md), [lifecycle/initialization.md](lifecycle/initialization.md) |
| **`F-4.04`** | `/data/app` copy of `BlurService.apk` reports `exported=false` → `SecurityException` (exact PM rewrite path `UNKNOWN`) | [classification/device-profile.md](classification/device-profile.md), [blurnie/dependency-requirements.md](blurnie/dependency-requirements.md) |
| **`F-4.05`** | `BlurService.apk` facts (`17.0.7`, `READ_FRAME_BUFFER`, v2/v3 signing, `/system_ext/priv-app/BlurService/BlurService.apk`) | [classification/device-profile.md](classification/device-profile.md) |
| **`F-4.06`** | `56` enabled overlays at runtime vs `22` OPlus-only static catalogue | [identifiers/resources.md](identifiers/resources.md) |
| **`F-4.07`** | Runtime confirmations + 3 orphan `sys.oplus.*` blur props (`blur_enable`, `live_blur`, `support_blur`) | [identifiers/unknown-identifiers.md](identifiers/unknown-identifiers.md) |
