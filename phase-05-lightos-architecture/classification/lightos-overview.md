# LightOS Architecture Overview (ColorOS 17)

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification
> **Target Device:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), `GDPR_realme-Light`
> **Evidence Basis:** Existing repo artifacts (`phase-02-configuration-discovery/`, `phase-03-static-reverse-engineering/`, `phase-04-runtime/`). Raw `RMX3943` APKs and full `dump/` are **not** checked into this repository; all static method references trace to Phase 03.2 verified reports and `research.db`.

---

## 1. Core Architectural Conclusion

**LightOS on ColorOS 17 is NOT a single property, centralized classification service, or monolithic feature flag.**

Verified evidence across configuration discovery (Phase 02), static reverse engineering (Phase 03), and runtime validation (Phase 04) demonstrates that LightOS is a **hybrid, multi-plane distributed architecture** combining:

1. **Build-time partition & SKU configuration** — Read-only properties in `my_product/build.prop` and `my_stock/build.prop` (`ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.oplus.gaussianlevel=1`, `ro.oplus.image.my_stock.type=GDPR_realme-Light`, `ro.vendor.oplus.config.go=true`) plus partition XML feature declarations (`oplus.software.windowanimaiton.light`, `com.android.systemui.gauss_blur_disabled`, `com.android.launcher.light_weight_os`).
2. **Boot-time package installation gating** — `/my_stock/etc/config/app_v2.xml` prevents SKU-excluded APKs such as `com.oplus.blur` from being installed by `PackageManagerService` on matching RAM classes (`memory="4,6,8"`), even though the APK physically exists at `/system_ext/priv-app/BlurService/BlurService.apk`.
3. **Runtime ContentProvider feature store** — `AppFeatureProvider` (`system_server`, SQLite `/data/system/config_feature.db`, table `app_feature`) serves row-existence and typed-value gates re-imported from partition XML at every boot by `ConfigManager.execAppFeatureInit()`.
4. **Independent per-subsystem code checks with diverging inputs and inverted scales** — Framework (`OplusPlatformLevelUtils`, `OplusBlurViewUtils`, `OplusAnimationUtils`), SystemUI (`ScrimUtil`, `OplusBlurStartable`, `MaterialColorManager`, `COUIMaterialStateManager`), Launcher (`ui.gdg`, `ui.gdc`, `jj.gdd.gde`), and WindowManager (`AdaptiveSmoothAnimUtils`, `OplusWindowAnimationManager`) each evaluate their own subset of `ro.*`, `persist.sys.*`, `AppFeature`, `OplusFeature`, and `Settings.System` inputs.
5. **Hardware/configuration decoupling** — On `RMX3943`, hardware detection (`MT6835` / `persist.sys.oplus.platformlevel=c:2,g:2` / `ro.oplus.4gb_device=false` / `ro.oplus.memory.size=8`) does **not** drive the LightOS designation. Instead, product-level `ro.*` overrides and SKU XML policies pin the device into a light-tier profile.

| Candidate Model (Spec §1) | Verdict | Evidence Summary |
|---|---|---|
| Centralized device classification system | **No (Partial)** | `OplusPlatformLevelUtils` centralizes `getPlatformAnimationLevel()` / `getPlatformGaussianLevel()`, but Launcher, SystemUI, WM, and COUI bypass it or combine it with independent gates. |
| Collection of independent build-time configurations | **Yes (Major layer)** | `ro.oplus.lightos`, `ro.oplus.gaussianlevel`, `ro.oplus.os_type`, `my_product`/`my_stock` XMLs, and `app_v2.xml` are fixed at build time. |
| Runtime capability classification framework | **Partial** | `AppFeatureProvider`, `persist.sys.oplus.anim_level`, `Settings.System` keys, and `OplusViewSeamlessTransition` are read dynamically or cached per process boot. |
| Combination of hardware detection and software configuration | **Yes (Config dominates on `RMX3943`)** | `OplusPlatformLevelUtils` has an `sGpuLevel` fallback, but `ro.oplus.lightos=true` and `ro.oplus.gaussianlevel=1` override it before `sGpuLevel` is ever reached. |
| Distributed collection of independent subsystem policies | **Yes (Primary behavior)** | At least 18 distinct gates across 9 packages respond independently to `anim_level`, `ro.*`, `AppFeature`, and `OplusFeature`. |

---

## 2. The Five Control Planes of LightOS

```mermaid
flowchart TD
    P0["Plane 0: Build / Partition Identity (my_product, my_stock, my_region)"]
    P1["Plane 1: Package Availability Policy (/my_stock/etc/config/app_v2.xml)"]
    P2["Plane 2: Read-Only Platform Gates (ro.oplus.lightos, ro.oplus.gaussianlevel, oplus.software.windowanimaiton.light)"]
    P3["Plane 3: AppFeature & OPlusFeature Stores (config_feature.db / OplusFeatureCache)"]
    P4["Plane 4: Runtime / Mutable Tier Inputs (persist.sys.oplus.anim_level, Settings.System, debug.systemui.*)"]

    P0 --> P1
    P0 --> P2
    P0 --> P3
    P0 --> P4

    P1 -->|"excludes com.oplus.blur"| E1["BlurService APK on disk but absent in PMS"]
    P2 -->|"platformAnim=1, platformGauss=1, corner=0.0f"| E2["OplusAnimationUtils *_low, OplusBlurViewUtils=false, windowCornerRadius=0.0f"]
    P3 -->|"gauss_blur_disabled, light_weight_os, texture_effect absent"| E3["Blur.initBlur skipped, light recents/folder, spotlight/caustic off"]
    P4 -->|"anim_level=1 vs 3 vs 4"| E4["RenderNode backdrop, MaterialColorManager, ta.gdx/ta.gdc springs, ViewCache, UX boost"]

    E1 --> MM["Mixed-Mode State When anim_level=1"]
    E2 --> MM
    E3 --> MM
    E4 --> MM
```

---

## 3. Formal Evidence Records

### `L-CLS-01` — LightOS has no single master switch; changing `persist.sys.oplus.anim_level` leaves read-only and feature-gated subsystems pinned
- **Evidence level:** `VERIFIED` (individual gates statically & runtime verified) / `STRONG EVIDENCE` (architectural synthesis)
- **Firmware identity:** `RMX3943_17.0.0.110(EX01)` / ColorOS 17 / API 37
- **Device identity:** realme 14x 5G (`RMX3943` / `RE6092`)
- **Package:** Multi-package (`framework.jar`, `oplus-framework.jar`, `oplus-services.jar`, `services.jar`, `com.android.systemui`, `com.android.launcher`)
- **Configuration mechanism:** Hybrid (`ro.*` properties + `persist.sys.*` + `AppFeatureProvider` + `OplusFeatureConfigManager` + `Settings.System` + `app_v2.xml`)
- **Original identifier:** `persist.sys.oplus.anim_level`, `ro.oplus.lightos`, `ro.oplus.gaussianlevel`, `com.android.systemui.gauss_blur_disabled`, `com.android.launcher.light_weight_os`, `oplus.software.windowanimaiton.light`, `com.oplus.appcompat.texture_effect.Enable`
- **Source artifact:** `phase-03-static-reverse-engineering/root-cause-report.md` (§1–§8), `phase-03-static-reverse-engineering/workstream-reports/ws3.6-reconciliation.md` (§2–§5), `phase-04-runtime/findings.md` (`F-4.01`–`F-4.07`)
- **Source class and method:** Multiple (`OplusPlatformLevelUtils.getPlatformAnimationLevel()`, `OplusBlurViewUtils.isSupportBlur()`, `OplusBlurStartable.start()`, `MaterialColorManager.access$shouldSetTransparentColors()`, `COUIMaterialStateManager.updateState$coui_support_effect_release()`, `OplusWindowAnimationManager.getWindowCornerRadius()`)
- **Source line or bytecode offset:** See individual records in `classification-sources.md` and Phase 03 reports (`ws3.3-framework.md:55-193`, `ws3.5-overlays-config.md:67-166`).
- **Minimal relevant excerpt:** *"at least 18 distinct gates in 9 packages flip, and they do not flip in the same direction."* (`ws3.6-reconciliation.md:129`)
- **Technical explanation:** Tier `3` and `4` are internally consistent LightOS configurations. Setting `persist.sys.oplus.anim_level=1` upgrades only the subset of gates reading that property, creating a mixed-mode state against `ro.*` and feature-XML gates that remain pinned.
- **Dependencies:** Depends on partition `build.prop`, `etc/extension/*.xml`, and `/my_stock/etc/config/app_v2.xml`.
- **Known limitations:** Raw `RMX3943` APKs are not stored in this repository; conclusions rely on Phase 03/04 verified ledgers and DB rows.
- **Contradictory evidence:** None in the inspected scope. Community assumptions that `persist.sys.oplus.anim_level=1` or `sys.oplus.anim_level=1` alone enables full ColorOS 17 behavior are contradicted.
- **Relevance to RMX3943:** Explains why `RMX3943` renders transparent unblurred surfaces and mismatched transitions at `anim_level=1`.
- **Relevance to Blurnie:** A ground-up Blurnie rewrite cannot treat LightOS as a single boolean or single property; it must model per-subsystem capability layers and check dependencies before requesting visual effects.

### `L-CLS-02` — `app_v2.xml` gates package installation before runtime feature flags are consulted
- **Evidence level:** `VERIFIED` (device file + `pm`/`dumpsys` output in Phase 04)
- **Firmware identity:** `RMX3943_17.0.0.110(EX01)`
- **Device identity:** `RMX3943` / `RE6092`
- **Package:** `com.oplus.blur`
- **Configuration mechanism:** SKU/memory XML package-disable list
- **Original identifier:** `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>`
- **Source artifact:** `phase-04-runtime/findings.md:14-24` (`F-4.01`), `phase-04-runtime/evidence-log.md:109-119` (`S1h/S1i`)
- **Source class and method:** Parser class **NOT** in repository (`UNKNOWN`); consumer failure observed in `SystemUI` `OplusBlurStartable.start()` → `BlurDrawableManager.init()` → `ServiceConnector.bindService()`
- **Source line or bytecode offset:** `/my_stock/etc/config/app_v2.xml:20`
- **Minimal relevant excerpt:** `20:  <disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>`
- **Technical explanation:** Because `com.oplus.blur` is excluded at package-scan/install time, `BlurService` is never registered in PackageManager despite its APK existing on `/system_ext/priv-app/BlurService/BlurService.apk`. Downstream SystemUI flags (`gauss_blur_disabled`) prevent SystemUI from even trying to bind it.
- **Dependencies:** Physical RAM classification (`memory="4,6,8"`), `PackageManagerService` parser (unverified in repo).
- **Known limitations:** Exact parser implementation and whether `nandswap`/RAM expansion affects the `memory` bucket are `UNKNOWN`.
- **Contradictory evidence:** None.
- **Relevance to RMX3943:** Core reason offscreen `BlurService` IPC is dead at every `anim_level` on stock `RMX3943`.
- **Relevance to Blurnie:** Any BlurService-dependent effect is `IMPLEMENTATION_DEPENDENT` / `SECURITY_DEPENDENT` (priv-app only) and must be detected at runtime via PackageManager availability before activation.

### `L-CLS-03` — `AppFeatureProvider` exposes mutable runtime rows but is re-imported from XML at every boot
- **Evidence level:** `VERIFIED` (Phase 04 `F-4.03`, `S0.2`, `S0.2b`, `S1b`)
- **Firmware identity:** `RMX3943_17.0.0.110(EX01)`
- **Device identity:** `RMX3943` / `RE6092`
- **Package:** `android` (`system_server`)
- **Configuration mechanism:** SQLite-backed `ContentProvider`
- **Original identifier:** `com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider` / `/data/system/config_feature.db` / table `app_feature`
- **Source artifact:** `phase-04-runtime/findings.md:100-132` (`F-4.03`)
- **Source class and method:** `AppFeatureProviderUtils.isFeatureSupport(key)`, `AppFeatureProviderUtils.getBoolean(...)`, `ConfigManager.execAppFeatureInit()`
- **Source line or bytecode offset:** DB row `_id=50` (`com.android.systemui.gauss_blur_disabled`, `parameters=NULL`), `_id=231` (`com.android.systemui.pan_view_gauss_blur_disabled`, `parameters=NULL`)
- **Minimal relevant excerpt:** `AppFeatureProviderUtils.isFeatureSupport(key) == (row exists)`
- **Technical explanation:** Feature existence (`parameters=NULL`) controls kill-switches like `gauss_blur_disabled`. Root (`uid 0`) satisfies `oplus.permission.OPLUS_COMPONENT_SAFE` for writes, while `adb shell` (`uid 2000`) is denied. Changes are ephemeral across reboot because `ConfigManager.execAppFeatureInit()` re-imports XML.
- **Dependencies:** Partition XMLs under `my_product/etc/extension/` and `my_stock/etc/extension/`.
- **Known limitations:** Exact `execAppFeatureInit()` decompiled source is not present in this repo.
- **Contradictory evidence:** None.
- **Relevance to RMX3943:** Governs both blur disabling (`gauss_blur_disabled`) and missing COUI texture lighting (`com.oplus.appcompat.texture_effect.Enable` absent).
- **Relevance to Blurnie:** Distinguishes persistent partition-level configuration from volatile runtime provider state.

---

## 4. Section 14 Behavior Taxonomy (High-Level)

| LightOS Mechanism | Primary Categories (Spec §14) | Rationale |
|---|---|---|
| `app_v2.xml` `<disable pkg="com.oplus.blur" memory="4,6,8"/>` | `PERFORMANCE`, `IMPLEMENTATION_DEPENDENT`, `SECURITY_DEPENDENT` | RAM-tier SKU exclusion removing a priv-app service; downstream bind requires priv-app placement and `OPLUS_COMPONENT_SAFE`. |
| `com.android.systemui.gauss_blur_disabled` | `IMPLEMENTATION_DEPENDENT`, `PERFORMANCE` | Prevents SystemUI from binding the absent `BlurService` and avoids Gaussian blur cost. |
| `ro.oplus.gaussianlevel=1` | `PERFORMANCE`, `COSMETIC` | Pins `OplusPlatformLevelUtils.getPlatformGaussianLevel()` to `1`, turning `OplusBlurViewUtils.isSupportBlur()` false. |
| `ro.oplus.lightos=true` + `ro.oplus.animationlevel` unset | `PERFORMANCE`, `COSMETIC` | Pins `getPlatformAnimationLevel()` to `1` (`LEVEL_LOW`), selecting `_low` window transitions (283/162/183 ms, shorter travel, linear exit). |
| `oplus.software.windowanimaiton.light` | `COSMETIC`, `PERFORMANCE` | Forces `windowCornerRadius=0.0f` and light rotation animations. |
| `com.oplus.appcompat.texture_effect.Enable` absent | `COSMETIC`, `IMPLEMENTATION_DEPENDENT` | Leaves COUI spotlight (flag 4) and caustic shadow (flag 8) permanently disabled. |
| `com.android.launcher.light_weight_os` | `PERFORMANCE`, `COSMETIC` | Enables light recents/folder animations, disables wallpaper zoom-out and page preview blur. |
| `NotificationManagerService.IS_LOW_ANIM_LEVEL` UX boost | `PERFORMANCE` | Boosts SystemUI notification binder thread only on tiers 3/4 (lightweight optimization lost at tier 1). |
| `OplusViewCacheRusHelper` disabling ViewCache at level 1 | `PERFORMANCE`, `UNKNOWN` | Disables ViewCache uniquely at `anim_level=1`; exact OEM rationale not documented in code comments. |
| `GDPR_realme-Light` / `forbidSilent=true` / `countrySwitch` | `REGIONAL` | EU/GDPR consent dialogs and country-specific call-recording rules. |
| LCD AOD exclusion / missing X-axis linear motor / IR / AON | `HARDWARE_DEPENDENT`, `POWER_THERMAL` | Physical panel and peripheral differences on `RMX3943`. |
