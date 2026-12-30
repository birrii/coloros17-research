# Research Log

**Target:** `realme 14x 5G` (`RMX3943` EU) · `RMX3943_17.0.0.110(EX01)` · ColorOS 17 (Android 17 / API 37) · Dimensity 6300 · KernelSU-Next  
**Session Date:** 2026-12-30  
**Scope Constraint:** Phase 1 Internet Research Only — zero ADB/device access, zero local firmware extraction or modification.

---

## Iterative Research Phases

### Wave 1–2: Terminology Discovery & Ecosystem Mapping
- **Queries:** English and Simplified Chinese web searches covering ColorOS 17 official launch announcements (2026-09-17), OPPO/OnePlus/realme software unification under ColorOS 17, `persist.sys.oplus.anim_level`, and GitHub open-source OPlus modding repositories.
- **Key Outcomes:**
  - Confirmed ColorOS 17 launched September 17, 2026, introducing *Living Flow Design* (*Fluid Motion*, *Flexible Feedback*, *Luminous Effect* / *Liquid Acrylic*), *Laminar Flow Engine* / *Tidal Engine*, and *Luminous Rendering Engine* / *Aurora Engine* (*Unified / Fusion Rendering Architecture*).
  - Confirmed realme's transition from standalone realme UI toward unified ColorOS 17 on eligible models, with `RMX3943` identified as realme 14x 5G (also marketed as realme C75 5G in some regions) on MediaTek `MT6835` (Dimensity 6300, Mali-G57 MC2).
  - Discovered active GitHub repositories maintained through late December 2026 (`SANWU5/c17-statusbar`, `MiToverG422/ONextBox`, `Howard-Tse/ColorOS-Enhance`, `astella-ryo1/ThemeEnhancer`, `raj601822-debug/ColorOS17HomeToolkit`, `thedeadunknown/TrueColorOS`, `Aashu731/NukeColoros`, `nathanrodrigues2111/matte`, `Rove24/ColorOS-Archive-To-Open`).

### Wave 3–4: Multilingual Community & GitHub Topic Enumeration
- **Languages Searched:** English, Simplified Chinese (Coolapk / 酷安, IT之家, 知乎, Bilibili, OPPO Open Platform), Russian (4PDA), Vietnamese.
- **Key Outcomes:**
  - Enumerated GitHub topics `coloros17` (34 repos), `coloros-17` (22 repos), `coloros16` (4 repos).
  - Located `Unknown06901/AnimLevel`, `BrittoDevForge/BlurEnabler_KernalSU_Module`, `LeanxModulostk/Bye-Blur`, `Itosang/ColorFeatureEnhance`, `RakhaShi-0/ColorOS-FoldMotion`, `MuYuanXing/FrostShade`, `RainView-ovo/colortweaks`, `suqi8/OShin`, `luckyzyx/LuckyTool`, `DHD2280/Oxygen-Customizer`, `mostrowski123/homesnap`, `fabien0008/launcher-lag-guard`, and `AYwlilwYA/What-Color-OS`.
  - Documented AOSP Android 17 (API 37) changes affecting modding: `WindowManager` / WM Shell mandatory large-screen resizability ($\ge 600\text{dp}$), lock-free `MessageQueue`, native DCL protections expanding to native libraries, `ro.surface_flinger.supports_background_blur` deprecation/removal in Android 17 QPR2, `RenderNode.setBackdropRenderEffect()`, and `RenderEngine` Skia backends (`SkiaGLRenderEngine`, `GaneshVkRenderEngine`, `GraphiteVkRenderEngine`).

### Wave 5–7: Primary Source Code Inspection (GitHub)
- **Methodology:** Directly retrieved and read READMEs, changelogs, porting guides, and Kotlin/Java/shell source files from public GitHub repositories via `raw.githubusercontent.com` and GitHub REST API.
- **Verified Code Artifacts Inspected:**
  - `thedeadunknown/TrueColorOS`: `AnimsScreen.kt`, `BlursScreen.kt`, `AodSettings.kt`, `DeviceInfo.kt`, `KernelComponents.kt`.
  - `Aashu731/NukeColoros`: `Tweaks.kt`, `Engine.kt`.
  - `nathanrodrigues2111/matte`: `Matte.java`, `scripts/matte.sh`.
  - `raj601822-debug/ColorOS17HomeToolkit`: `PORTING.md`, `LauncherSymbols.java`, `SystemServerHook.java`, `ColorOS17HomeToolkitHook.java`, `RecentsStackHook.java`.
  - `RakhaShi-0/ColorOS-FoldMotion`: `FoldHook.java`, `ParallelLaunchUnlocker.java`, `OplusLauncherPerfHooks.java`.
  - `astella-ryo1/ThemeEnhancer`: `README.md`, `docs/guide.md`, `CHANGELOG.md`, `BannerLiquidRim.java`, `CardAppearance.java`, `AppThemeBackgrounds.java`.
  - `Itosang/ColorFeatureEnhance`: `README.md`.
  - `DHD2280/Oxygen-Customizer` (`beta` branch): `README.md` (KernelSU 3.0+ meta-module and LSPosed requirements for ColorOS 17).

### Wave 8–11: Deep Internals Inspection (PostEffect AGSL, Spring Physics, Athena, RenderEngine)
- **Verified Code Artifacts Inspected:**
  - `MiToverG422/ONextBox`: `SoftLightGlassHooker.kt`, `SoftLightGlassShader.kt`, `SoftLightNativeBlurPass.kt`, `SoftLightLauncherPass.kt`, `SoftLightPanelPass.kt`, `SettingsRealmeFeatures.kt`, `SettingsRealmeDependencies.kt`, `SettingsRealmeLaboratory.kt`, `AthenaPolicyHooker.kt`, `Wallpaper3DForceHooker.kt`, `WallpaperMotionHooker.kt`, `ThemeNightResourcesHook.kt`, `SystemUiAppearanceHooker.kt`, `SystemUiControlCenterHooks.kt`, `BackGestureHooker.kt`, `SmallWindowHooker.kt`, `SettingsRefreshRateHooker.kt`, `cleanup-onextbox-props.md`.
  - `Howard-Tse/ColorOS-Enhance`: `README.md`, `README.en.md`, `CHANGELOG.md`.
  - `SANWU5/c17-statusbar`: `README.md`, `README.en.md`, `docs/RELEASE-2.1.0.zh-CN.md`.
  - `AYwlilwYA/What-Color-OS`: `README.md`, `LauncherAnimHook.kt`, `Cos17Contract.kt`, `HardwareBackdropBlur.kt`, `contrib/dreamglass-cos17/README.md`, `contrib/dreamglass-cos17/INTEGRATION.md`, `app/src/main/assets/lg-sf/service.sh`, `app/src/main/assets/lg-sf/symtab.txt`.
  - `mostrowski123/homesnap` & `fabien0008/launcher-lag-guard`: `README.md`.

### Wave 12: Integration of User-Provided Device Reference Dump (`prop.txt` & `oplus_dump`)
- **Sources Inspected (Read-Only):** `prop.txt` (3,488 lines) and `oplus_dump/` (`my_product/etc/extension/` & `my_stock/etc/extension/`).
- **Verified Device Discoveries:**
  - Confirmed `RMX3943_17.0.0.110(EX01)` runs `V17.0.0` (`oplus.api=40`, `sub_api=23`, `sdk=37`, `MT6835`, 8GB RAM, `720x1604`) under **`GDPR_realme-Light` / `light_low` / `C_series`** (`ro.oplus.lightos=true`, `ro.vendor.oplus.config.go=true`, `persist.sys.oplus.anim_level=3`, `sys.oplus.device_level=3`, `persist.sys.oplus.platformlevel=c:2,g:2`).
  - Confirmed SurfaceFlinger/base props actually enable blur (`ro.surface_flinger.supports_background_blur=1`, `ro.oplus.gaussianlevel=1`, `sys.oplus.support_blur=1`, `sys.oplus.blur_enable=1`, `sys.oplus.live_blur=1`), while `ro.oplus.display.disable.volume_blur=1` and XML kill-switches across **both** `my_product` and `my_stock` (`gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `disable_volume_blur`, `home_gesture_light_animation`, `oplus.software.windowanimaiton.light`, `com.android.launcher.light_weight_os`, `OVERLAY_DISABLED`, `com.android.systemui.light_os`) actively throttle UI effects.
  - Updated `findings-index.md`, `architecture/system-overview.md`, `animation/animation-tiers.md`, `visual-effects/blur-and-transparency.md`, `visual-effects/rendering.md`, `customization/resource-overlays.md`, `device-capabilities/*`, `performance/optimization.md`, and `roadmap/*` with these verified facts.

## Verification Rules Applied
- Every package name, class name, method name, property key, and XML path documented in this knowledge base was directly observed in retrieved source files or primary documentation; unverified gaps are explicitly flagged as `Hypothesis` or `Unknown`.
- No local device partitions, boot images, APKs, or kernel images were touched during Phase 1.

---

## Phase 03.2 — Deep Offline Static Reverse Engineering (WS 3.5 – 3.6 close-out)

**Date:** 2026-12-30 · **Baseline:** Phase 03.1 `dump/` (496 artifacts, SHA-256 re-verified) · **Method:** offline static only (JADX cache by artifact hash + targeted baksmali).

### Workstream 3.5 — Resources, overlays and configuration resolution
- Parsed all 104 APK manifests with a custom AXML reader (`scripts/overlay_inventory.py`): **60 RRO overlays — 22 enabled, 33 disabled, 4 not installed, 1 unlisted**; full table in `phase-03-static-reverse-engineering/catalogues/overlays.{md,json}`.
- Decisive negatives: `com.oplus.framework.rro.devicecase` is **not installed**; the enabled SystemUI RRO overrides only `qs_footer_date_search_width` and QS tile strings (so `coui_blur_enable=true` / `is_immersive_theme=false` are effective base values); the `oplus` RRO overrides a single colour.
- **New finding:** `com.oplus.appcompat.texture_effect.Enable` is **declared nowhere** on RMX3943 and is read with default `false` in SystemUI, SystemUIPlugin, UXDesign, ColorfulEngine and OplusLauncher, so COUI spotlight (flag 4) and caustic shadow (flag 8) can never enable, while `MATERIAL_BLUR_ENABLE` / `WINDOW_BACKGROUND_BLUR_ENABLE` do enable at `anim_level` 1/2 (`system_material_blur_enable=1`, `system_material_stroke_enable=0`).
- **Animation resource swap proven:** `OplusAnimationUtils.getPlatformAnimation()` maps ids `201981966/69/72/73` → `oplus_*_slide_*_low` (`201982011..14`) whenever `getPlatformAnimationLevel()==1`, which is permanent here (`ro.oplus.lightos=true`, `ro.oplus.animationlevel` unset). Concrete diff: open-enter 350 ms/100 % travel → 283 ms/25 % travel plus a 100 ms 0→1 alpha fade; close-exit → 183 ms/50 % `linear` with a 105 ms fade at 78 ms offset.
- Volume panel: `VolumeMaterialCapability.resolve()` routes `paintBackend` to `PLATFORM` at `anim_level` 1/2 and `SOLID` at 3/4 (`com.android.systemui.volume_dynamic_blur.enable` undeclared → `false`).
- `com.android.systemui.disable_volume_blur` and `ro.oplus.display.disable.volume_blur=1` are **declared but unread** (no Java or native consumer in the acquired set).

### Workstream 3.6 — Reconciliation and deliverables
- Backtracking log R1–R7 in `workstream-reports/ws3.6-reconciliation.md`; notably R3 (material gates are **not** a conjunction) and R7 (`MaterialColorManager.access$shouldSetTransparentColors()` is also true at tier 3 unless the keyguard material-colour state is active — transparency alone is not unique to level 1; *transparency without a wallpaper-blur backdrop* is).
- Unified causal chains, contradiction table and the consolidated answer in `phase-03-static-reverse-engineering/root-cause-report.md`; graph in `dependency-graph.md`.
- Database populated: `static_findings` 32, `property_consumers` 30, `feature_consumers` 22, `tier_semantics` 104, `hypothesis_checks` 10; `evidence.jsonl` 58 records. Phase 01/02/03.1 tables untouched.
- Hypothesis verdicts: H1 STRONG INFERENCE (partial flagship activation), H2/H3/H4/H8/H9 STATICALLY VERIFIED, H5/H6/H7/H10 REFUTED.
- Corrected the UXDesign SHA-256 recorded in the handoff (`…446a7b319b…` → authoritative `4cc58c908f2081fa148136d8446a7b7319bdac2f36123799df6cad5610b5d1b3`).

## Phase 03.2 close-out QA pass (prompt §3 target coverage)
- Re-diffed every prompt §3 investigation list against the workstream ledgers and closed the remaining target gaps offline:
  - WS 3.1 now explicitly covers `NotificationBlurMode`/`NotificationMaterialColorModeController` (mode pinned `NO_BLUR_*` at all tiers because `NotificationMaterialColorExImpl.isSupported()` short-circuits on `gauss_blur_disabled`), `QSPanelAnimatorManager` (2nd QS element animates only at 1/2), and `TileDeformOutlineProvider`/`CornerOutlineProvider` (pure geometry, no tier/`qs_deform_enable` read). "Liquid Acrylic"/"OplusControlCenter" classes do not ship; mapping documented.
  - WS 3.2: `LauncherContentAnimManager` is absent (R8 build) — equivalents `wi.gde`/`wi.gdf`/`LauncherContentAnimType`; `AbsAnimation` present but not a tier consumer (spring tables come from `ui.gdc`).
  - WS 3.3: `ro.oplus.fusionlight` = sensor/display FusionLight (no animation consumer); `ro.oplus.os_type` compares only `== "light_base"` (false on this `light_low` device); `ro.oplus.ltw.ability_level` = `CrossDeviceService` only; `ro.oplus.4gb_device` feeds `ScrimUtil.IS_4GB_DEVICE`/Theia only.
- DB now: static_findings 40, property_consumers 36, tier_semantics 112, feature_consumers 22, hypothesis_checks 10; evidence.jsonl 68 records. Reports regenerated and all markdown deliverable counts re-synced.
- UniRender/ComposeUni closed as `F-3.3-14`: `GlobalUniRenderRUSHelper.init()` calls `resetOldProp()` when `sys_global_uni_render_list.xml` is absent (sets composeuni.enable=false / boots=0 / launcher.enable=0), and `matchesAnimAndDevice()` requires `support_anim_level` to contain the live level AND adaptive-smooth — so UniRender is off on RMX3943 at every tier. Added rows for `debug.systemui.gaussblur_level`, `debug.systemui.anim_level`, and all three `*unirender*` properties, completing prompt §4 property coverage (16/16 primary targets traced).

## Phase 04 — Runtime validation on device (2026-12-30)

First on-device session. Root: KernelSU-Next (`u:r:ksu:s0`). No partition written; only one
DB row deleted (backed up) and one reverted test install.

- Baseline captured: `anim_level=3`, `ro.oplus.gaussianlevel=1`, `ro.oplus.lightos=true`,
  `ro.oplus.animationlevel` unset, no debug overrides, material blur setting `1`, stroke `0`,
  animation scales `1.0`, **56** enabled overlays, **0** layers with `backgroundBlurRadius>0`,
  no blur process, no blur service bound.
- Deleted the `com.android.systemui.gauss_blur_disabled` row (`_id=50`) from
  `/data/system/config_feature.db` via the `AppFeatureProvider` (root only; shell uid lacks
  `oplus.permission.OPLUS_COMPONENT_SAFE`). `OplusBlurStartable` gate then opened and
  `Blur.initBlur()` ran — but `ServiceConnector` returned `[bindService] success=false`.
- Root cause found: `com.oplus.blur` is **not installed at all**. The APK sits at
  `/system_ext/priv-app/BlurService/BlurService.apk` (1 221 953 B, platform-signed,
  `seinfo=platform`, v2/v3 signed) but PackageManager has no record of it, while 119 other
  `/system_ext` packages are installed.
- The gate is `/my_stock/etc/config/app_v2.xml`:
  `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` — the per-SKU disable list.
  The same file disables `aipaint`, `aiwidgets`, `leftscreen`, `beaconlink`, `nearcomm`,
  `dfs`, `qualityprotect`, satellite messaging, `heytap.wallet` (`del_disable`) and several
  preload apps, i.e. it is the real capability switchboard of the SKU.
- Probe: `pm install` of the APK succeeds (data-app, platform signature intact) but PMS
  reports `ServiceInfo exported=false` although the manifest declares `exported=true`, so
  binding throws `SecurityException: Not allowed to bind to service`. Conclusion: the engine
  is only usable as a **priv-app**, which requires the SKU list to stop excluding it.
- Deliverables: `phase-04-runtime/` (README, findings F-4.01…F-4.07, evidence log, experiment
  plan, module docs) and the `coloros17-blur-enable-v1.zip` Magisk module (bind-mounts a
  generated copy of `app_v2.xml` without the blur entry; sha256 `c9d1531…8b146a`).
  DB: new `runtime_findings` (7) + `runtime_evidence` (8) tables; Phase 03 tables untouched.
- Next: install module + reboot → verify `pm path` shows `/system_ext/priv-app` and
  `exported=true` → re-delete the feature row → restart SystemUI → expect
  `[bindService] success=true`.
