# Cross-Subsystem Conflicts — Phase 05.1 LightOS Architecture

Target: **realme 14x 5G** (`RMX3943` / `RE6092`), firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.

All conflicts below are backed by `phase-05-lightos-architecture/database/lightos.db` (`conflicts` table) and `dependencies/graph.json`. None of these conflicts can be resolved by modifying `persist.sys.oplus.anim_level` alone because at least one side of every pair is governed by a `ro.*` property, a partition AppFeature/OPlus feature, or the `/my_stock/etc/config/app_v2.xml` SKU package disable policy.

> Exact OEM spellings preserved: `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## Summary Table

| ID | Title | Severity | Can Fix via `anim_level`? | Evidence Level | Supporting Findings |
|---|---|---|---|---|---|
| **C1** | Transparent material fills without live blur | HIGH | NO (RHS is AppFeature + `app_v2.xml` SKU disable) | STATICALLY VERIFIED | `F-3.1-03`, `F-3.1-04`, `F-3.1-05`, `F-4.01`, `F-4.02` |
| **C2** | Launcher requests SF realtime blur while framework denies blur support | HIGH | NO (RHS is `ro.oplus.gaussianlevel=1`) | STATICALLY VERIFIED | `F-3.2-02`, `F-3.3-03`, `F-3.3-07` |
| **C3** | G2 smooth corners enabled in framework while WindowManager zeroes window corner radius | MEDIUM | NO (RHS is `oplus.software.windowanimaiton.light`) | STATICALLY VERIFIED | `F-3.1-09`, `F-3.3-06`, `F-3.3-08` |
| **C4** | Flagship Launcher spring physics paired with low-end framework window transitions | HIGH | NO (RHS is `ro.oplus.lightos` + absent `ro.oplus.animationlevel`) | STATICALLY VERIFIED | `F-3.2-04`, `F-3.3-02`, `F-3.5-03`, `H4` |
| **C5** | Static blur fallback dropped when live blur is unavailable | MEDIUM | NO (RHS is AppFeature + SKU disable) | STATICALLY VERIFIED | `F-3.2-01`, `F-3.1-05`, `F-4.02` |
| **C6** | COUI material base blur enabled while texture/lighting feature is undeclared | MEDIUM | NO (RHS is undeclared AppFeature + `Settings.System`) | STATICALLY VERIFIED | `F-3.5-01`, `F-3.5-02`, `H8`, `H9` |

---

## C1 — Transparent material fills without live blur

- **Severity:** HIGH
- **Evidence Level:** `STATICALLY VERIFIED`
- **Supporting Findings:** `F-3.1-03`, `F-3.1-04`, `F-3.1-05`, `F-4.01`, `F-4.02`
- **LHS Mechanism:** `ScrimUtil` / `MaterialColorManager.access$shouldSetTransparentColors` sets material, capsule, and button fill colors to `0` (transparent) whenever `isMiddleOrHighAnimLevel(ctx)` (`persist.sys.oplus.anim_level` in `{1, 2}`) or `(isBPAnimLevel() && !isKeyguardMaterialColorState())` (`anim_level == 3` outside keyguard).
- **RHS Mechanism:** `com.android.systemui.gauss_blur_disabled` (row `_id=50` in `/data/system/config_feature.db`) causes `OplusBlurStartable.start()` to skip `Blur.initBlur(context)`. Independently, `/my_stock/etc/config/app_v2.xml` declares `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>`, so `PackageManagerService` never installs `com.oplus.blur`.
- **Trigger Condition:** `persist.sys.oplus.anim_level <= 2` (or `3` outside keyguard) `AND` `com.android.systemui.gauss_blur_disabled == true`.
- **Observable Symptom:** Transparent notification cards and scrims with no rendered backdrop blur behind them. Runtime measurement recorded `160/160` SurfaceFlinger layers with `backgroundBlurRadius = 0`.
- **Why `anim_level` alone cannot fix it:** Even if `anim_level` is forced to `1` (`HIGN_END`), the SystemUI blur gate and SKU package disable policy remain active. Setting `anim_level` to `4` suppresses transparency so surfaces fall back to opaque fills.

---

## C2 — Launcher requests SF realtime blur while framework denies blur support

- **Severity:** HIGH
- **Evidence Level:** `STATICALLY VERIFIED`
- **Supporting Findings:** `F-3.2-02`, `F-3.3-03`, `F-3.3-07`
- **LHS Mechanism:** Launcher (`ui.gdg::gdi` and `com.android.quickstep.OplusDepthController::setBlur`) requests SurfaceFlinger realtime blur radius when `persist.sys.oplus.anim_level <= 2` and `Settings.System.animationBlurrySwitch == 1`.
- **RHS Mechanism:** Framework `OplusBlurViewUtils.isSupportBlur()` reads `OplusPlatformLevelUtils.getPlatformGaussianLevel()` backed by `ro.oplus.gaussianlevel = 1` and returns `false`.
- **Trigger Condition:** `persist.sys.oplus.anim_level <= 2` `AND` `animationBlurrySwitch == 1` `AND` `ro.oplus.gaussianlevel == 1`.
- **Observable Symptom:** Divergent blur contracts between Launcher (requests realtime SF blur) and framework/WindowManager views (report blur unsupported).
- **Why `anim_level` alone cannot fix it:** `ro.oplus.gaussianlevel` is a read-only build property independent of `persist.sys.oplus.anim_level`.

---

## C3 — G2 smooth corners enabled in framework while WindowManager zeroes window corner radius

- **Severity:** MEDIUM
- **Evidence Level:** `STATICALLY VERIFIED`
- **Supporting Findings:** `F-3.1-09`, `F-3.3-06`, `F-3.3-08`
- **LHS Mechanism:** `OplusSmoothRoundedManager.<clinit>` and `RoundCornerUtil.isSmoothRoundRectOn()` enable G2 smooth rounded corners when `persist.sys.oplus.anim_level < 3` (and `DEFAULT_G1_WEIGHT != 200`).
- **RHS Mechanism:** `OplusWindowAnimationManager.getWindowCornerRadius()` checks the exact OEM-spelled feature `oplus.software.windowanimaiton.light` and returns `0.0f` when `isLightOS()` is `true`.
- **Trigger Condition:** `persist.sys.oplus.anim_level < 3` `AND` `oplus.software.windowanimaiton.light == true`.
- **Observable Symptom:** Rounded application/surface corners paired with square (`0.0f`) window animation corners during transitions.
- **Why `anim_level` alone cannot fix it:** `oplus.software.windowanimaiton.light` is a partition-level feature declaration read unconditionally by `OplusWindowAnimationManager`.

---

## C4 — Flagship Launcher spring physics paired with low-end framework window transitions

- **Severity:** HIGH
- **Evidence Level:** `STATICALLY VERIFIED`
- **Supporting Findings:** `F-3.2-04`, `F-3.3-02`, `F-3.5-03`, `H4`
- **LHS Mechanism:** Launcher (`ta.gdw::gdw`) selects flagship underdamped springs (stiffness `250`/`160`, damping ratio `0.84`) when `persist.sys.oplus.anim_level <= 2`.
- **RHS Mechanism:** `OplusPlatformLevelUtils.getPlatformAnimationLevel()` evaluates to `1` because `ro.oplus.lightos == true` and `ro.oplus.animationlevel` is unset (`0`). `OplusAnimationUtils.getPlatformAnimation()` then selects `oplus_*_slide_*_low` transition resources (162–283 ms).
- **Trigger Condition:** `persist.sys.oplus.anim_level <= 2` `AND` `ro.oplus.lightos == true` `AND` `ro.oplus.animationlevel` unset.
- **Observable Symptom:** Mismatched motion feel, curves, and durations between Launcher-driven gestures and WindowManager-driven activity/window transitions.
- **Why `anim_level` alone cannot fix it:** `ro.oplus.lightos` is read-only and `ro.oplus.animationlevel` is absent from firmware properties; `persist.sys.oplus.anim_level` does not override `OplusPlatformLevelUtils`.

---

## C5 — Static blur fallback dropped when live blur is unavailable

- **Severity:** MEDIUM
- **Evidence Level:** `STATICALLY VERIFIED`
- **Supporting Findings:** `F-3.2-01`, `F-3.1-05`, `F-4.02`
- **LHS Mechanism:** At `persist.sys.oplus.anim_level` in `{1, 2}`, Launcher (`ui.gdg::gda` / `OplusDepthController`) disables fading of its static blur fallback view on the assumption that live blur is active.
- **RHS Mechanism:** SystemUI skips `Blur.initBlur()` due to `com.android.systemui.gauss_blur_disabled == true`, and `com.oplus.blur` (`BlurService`) is disabled in `app_v2.xml`.
- **Trigger Condition:** `persist.sys.oplus.anim_level` in `{1, 2}` `AND` `com.android.systemui.gauss_blur_disabled == true`.
- **Observable Symptom:** Missing static blur fallback during transitions where live blur cannot execute.
- **Why `anim_level` alone cannot fix it:** Resolving the live-blur side requires both AppFeature state and priv-app installation of `com.oplus.blur`.

---

## C6 — COUI material base blur enabled while texture/lighting feature is undeclared

- **Severity:** MEDIUM
- **Evidence Level:** `STATICALLY VERIFIED`
- **Supporting Findings:** `F-3.5-01`, `F-3.5-02`, `H8`, `H9`
- **LHS Mechanism:** `Settings.System.system_material_blur_enable == 1` and SystemUI `R.bool.coui_blur_enable == true` (with `is_immersive_theme == false`) enable the COUI base material blur branch in `COUIMaterialStateManager`.
- **RHS Mechanism:** `com.oplus.appcompat.texture_effect.Enable` is undeclared (absent from `/data/system/config_feature.db`, resolves `false`) and `Settings.System.system_material_stroke_enable == 0`.
- **Trigger Condition:** `system_material_blur_enable == 1` `AND` `coui_blur_enable == true` `AND` `com.oplus.appcompat.texture_effect.Enable` absent.
- **Observable Symptom:** Base material state reports enabled without spotlight, caustic shadow, or stroke decorations.
- **Why `anim_level` alone cannot fix it:** `COUIMaterialStateManager.updateState$coui_support_effect_release` independently requires `com.oplus.appcompat.texture_effect.Enable`.
