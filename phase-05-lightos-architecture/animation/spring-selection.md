# Spring Physics, Interpolation & Transition Selection

**Target Environment:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`  
**Phase:** 05.1 — LightOS Architecture & Capability Classification (read-only analysis)  
**Evidence Base:** `ws3.2-launcher.md`, `ws3.3-framework.md`, `ws3.5-overlays-config.md`, `animation-tier-matrix.md`, `evidence.jsonl` (`F-3.2-03`, `F-3.2-04`, `F-3.2-07`, `F-3.2-08`, `F-3.5-03`), Phase 01 `animation/spring-physics.md`.

---

## 1. Launcher Spring Tables: `ta.gdx` vs `ta.gdc`

- **Finding ID:** `ANIM-SPR-01` | **Evidence:** `VERIFIED` (`F-3.2-03`)
- **Artifact:** `dump/com.android.launcher__system_ext__OplusLauncher.apk` (`SHA-256` prefix `5b18a28993d5`, `classes2.dex`)
- **Selector:** `CustomRectFSpringAnim.gdw()` (`CustomRectFSpringAnim.java:1510-1590`) reads `ui.gdc.gdb()`.
  - On `RMX3943`, `ui.gdc.gdb() = jj.gdd.gdc() && ui.gdc.gdg()`, where `jj.gdd.gdc()` is `true` (`oplus.software.support_quick_launchapp` and `oplus.software.adaptive_smooth_animation` are both declared) and `ui.gdc.gdg()` is `gdf(3) || gdf(4)`.
  - Therefore:
    - **`anim_level = 1` or `2`** → `ui.gdc.gdb() == false` → selects **`ta.gdx`** (Flagship / Normal table).
    - **`anim_level = 3` or `4`** → `ui.gdc.gdb() == true` → selects **`ta.gdc`** (LightOS table).

### Parameter Comparison (`ta.gdc` vs `ta.gdx`)

| Transition | Parameter | `ta.gdc` (`anim_level` 3 / 4 — LightOS) | `ta.gdx` (`anim_level` 1 / 2 — Flagship) | Behavioral Difference |
|---|---|---|---|---|
| **Open** | Config holder | `ti.gdb` | `ti.gdo` | — |
| **Open** | `centerX / rectY / width / rectRadio` stiffness | `1000.0f` (speed 0) / `600.0f` (speed 1) | `420.0f` | Flagship is **2.4× softer** (slower settle) |
| **Open** | Damping ratio | `1.0f` (critically damped) | `1.04f` / `1.12f` (slightly overdamped) | Slightly smoother deceleration on flagship |
| **Open** | Corner radius spring | Follows open stiffness, `d = 1.0f` | `400.0f`, `d = 1.0f` | — |
| **Open** | Alpha stiffness / delay | `1000.0f` / **`20 / 50 ms`** | `2000.0f, d = 1.0f` / **`20 ms`** | Tighter alpha reveal on flagship |
| **Close** | Config holder | `ti.gda` | `ti.gdn` | — |
| **Close** | `centerX / rectY / width / rectRadio` stiffness | `750.0f` (speed 0) / `550.0f` (speed 1) | **`250.0f`** (speed 0) / **`160.0f`** (speed 1) | Flagship is **3.0×–3.4× softer** |
| **Close** | Damping ratio | **`1.0f`** (no bounce) | **`0.84f`** (**underdamped oscillation**) | Noticeable elastic bounce on close |
| **Close** | Corner radius spring | Follows close stiffness | `400.0f` / `300.0f` | — |
| **Close** | Alpha stiffness / delay | `1000.0f` / **`20 / 85 ms`** | `3000.0f, d = 1.0f` / **`110 / 140 ms`** | **Longer opaque hold** before fade on flagship |

### Note on Phase 01 Naming Drift (`F-3.2-07`, `F-3.2-08`)
- Phase 01 referenced `LauncherContentAnimManager` and `AbsAnimation` from third-party hooks (`What-Color-OS`).
- On `RMX3943`'s R8-obfuscated build (`RealmePallExportAallRelease`), **no class named `LauncherContentAnimManager` exists**; its shipped equivalents are `wi.gde` (`BaseAnimationEngine`), `wi.gdf` (`ContentAnimConfig`), and `LauncherContentAnimType` (`{DRAGLAYER, WORKSPACE}`).
- `AbsAnimation<T>` exists (`HandFollowScene` enum) as a generic hand-follow base class with **no** `anim_level` or feature reads.
- `LightAnimInterceptor` (`priority 30`) checks `ui.gdc.gda()`, which is **`false` across all levels 1–4** on `RMX3943`, so normal app launches go through `IconLaunchAnimatorCreator` → `OplusLauncherAppTransitionHelperV2` (`CustomRectFSpringAnim`), not `LightAnimatorCreator`.

---

## 2. `SpringScrollHelper` & `SpringOverScroller`

### 2.1 `SpringScrollHelper` (`oplus-framework.jar`)
- **Finding ID:** `ANIM-SPR-02` | **Evidence:** `VERIFIED` (`ws3.3-framework.md` §3.7 `:154-164`)
- **Caching:** Static `<clinit>` `ANIMATION_LEVEL`.
- **Selection:**
  - `isLowPerformanceLevel()` (`anim_level` `3` or `4`): default spring stiffness = **`2300.0d`** (stiff, quick settle).
  - High/Mid (`anim_level` `1` or `2`): default spring stiffness = **`1500.0d`** (softer, more fluid scroll inertia).
- **Out-of-range (`<1`, `>4`):** Exact branch fallback not recorded in Phase 03 excerpt → **`UNKNOWN`**.

### 2.2 `SpringOverScroller` (`C0604um`, `SystemUIPlugin.apk`)
- **Finding ID:** `ANIM-SPR-03` | **Evidence:** `VERIFIED` (`ws3.1-systemui.md` §1)
- `anim_level = 1`: `L = 2.5, M = 2.5, N = 0.2f`
- `anim_level = 2`: `L = 3.8, M = 3.4` (`N` value not captured in Phase 03 excerpt → `UNKNOWN`)
- `anim_level >= 3` (`3` and `4`): `L = 4.5, M = 4.0, N = 0.24f`

### 2.3 `OplusOverScrollerRUSHelper` (`oplus-services.jar`)
- **Caching:** Static `<clinit>` `sAnimationLevel`.
- Distinguishes `1` (Highest), `2` (High), and `3 || 4` (Low perf RUS parameters & RT filter `:548`).

---

## 3. `Interpolators.gdp` (`OplusLauncher`)

- **Finding ID:** `ANIM-SPR-04` | **Evidence:** `VERIFIED` (`F-3.2-04`, `ws3.2-launcher.md` §2.2)
- **`Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR`:**
  - `anim_level = 1` or `2` → **`gdp(0.7, 0.0)`** (sharper acceleration curve tuned for flagship launch timing).
  - `anim_level = 3` or `4` → **`gdp(0.5, 0.0)`** (flatter curve tuned for LightOS timing).
- **Mismatch:** Meanwhile, `AppFeatureUtils.isLightEnterRecentsAnimation()` stays **`true` at all tiers** (`com.android.launcher.light_weight_os`), forcing `OplusQuickstepAtomicAnimationFactoryImpl` to use the light **`250 ms` `MOVE_EASE`** Recents enter/exit with `animFlags |= 64`.

---

## 4. `OplusAnimationUtils` `_low` Window/Activity Transition Diffs

- **Finding ID:** `ANIM-SPR-05` | **Evidence:** `VERIFIED` (`F-3.5-03`, `ws3.5-overlays-config.md` §4, `ws3.3-framework.md` §3.8)
- **Selector:** `OplusAnimationUtils.getPlatformAnimation()` (`oplus-framework.jar`) checks:
  ```java
  OplusPlatformLevelUtils.getPlatformAnimationLevel() == 1
      || OPLUS_FEATURE_WINDOW_ANIM_LOW_END_CONFIG // oplus.software.windowanimaiton.low.end.config (undeclared)
  ```
- **Why permanently locked on `RMX3943`:** `getPlatformAnimationLevel()` returns **`1` (`LEVEL_LOW`)** at every value of `persist.sys.oplus.anim_level` (`ro.oplus.animationlevel` unset + `ro.oplus.lightos=true`).
- **Resource ID remapping (`oplus-framework-res/res/anim/`):**
  - `oplus_open_slide_enter` (`201981966`) → `oplus_open_slide_enter_low` (`201982011`)
  - `oplus_open_slide_exit` (`201981969`) → `oplus_open_slide_exit_low` (`201982012`)
  - `oplus_close_slide_enter` (`201981972`) → `oplus_close_slide_enter_low` (`201982013`)
  - `oplus_close_slide_exit` (`201981973`) → `oplus_close_slide_exit_low` (`201982014`)

### Exact XML Transition Diff (Normal vs `_low`)

| Animation | Property | Normal (Flagship / High) | `_low` (Active at ALL Tiers on `RMX3943`) |
|---|---|---|---|
| `open_slide_enter` | Translate | `350 ms`, `fromXDelta=100%`, `oplus_open_slide_enter_translate_interpolator` | **`283 ms`**, `fromXDelta=25%`, `…_low` interpolator |
| `open_slide_enter` | Alpha | `350 ms`, `1.0 → 1.0` (no fade) | **`100 ms`**, `0.0 → 1.0` (fade-in) |
| `open_slide_exit` | Translate | `350 ms`, `0% → -30%` | **`283 ms`**, `0% → -6.5%` |
| `open_slide_exit` | Alpha | `350 ms`, `1.0 → 0.5` | **`283 ms`**, `1.0 → 0.7` |
| `close_slide_enter` | Translate | `350 ms`, `-30% → 0%` | **`162 ms`**, `-6.5% → 0%` |
| `close_slide_enter` | Alpha | `350 ms`, `0.5 → 1.0` | **`162 ms`**, `0.7 → 1.0` |
| `close_slide_exit` | Translate | `350 ms`, `0% → 100%`, OPlus interpolator | **`183 ms`**, `0% → 50%`, **`@android:interpolator/linear`** |
| `close_slide_exit` | Alpha | `350 ms`, `1.0 → 1.0` | **`105 ms`**, `1.0 → 0.0`, **`startOffset=78 ms`** |

---

## 5. Additional Transition Helpers (`oplus-services.jar` / `oplus-framework.jar`)

| Class | Tiers `1` / `2` | Tier `3` | Tier `4` |
|---|---|---|---|
| `AdaptiveSmoothAnimUtils.ENABLE_SPRING_SLIDE_ANIM` | `true` (if debug prop default `true`) | `false` | `false` |
| `ContinuousTransitionUtils.SUPPORT_HIGH_ANIM_LEVEL_PREVIEW_BOOT` | `true` | `false` | `false` |
| `OplusViewSeamlessTransition` + `ViewSeamlessSpringConfigFactory` | `1`: A+ (blur, smooth corners `weight=2.7f`, no back dim); `2`: A (dim `0.5f`) | B+ (dim `0.5f`) | **Disabled** (`> 3`) |
| `LiteOSAnimController.getLowResScaleFactor()` | N/A | **`0.8`** | **`0.9`** |
| `ShellContinuousTransitionUtils.ENABLE_FULL_SCENE_CONTINUOUS` | `true` | `true` | **`false`** (`== 4` only) |

---

## 6. Relevance to Blurnie

1. At `persist.sys.oplus.anim_level = 1`, Launcher adopts the **slow, underdamped `ta.gdx` springs (`160/250, d=0.84`, alpha delay `110–140 ms`)** designed to pair with **350 ms full-travel** window animations — while `OplusAnimationUtils` remains locked on **`162–283 ms` short-travel + linear-exit + alpha-fade `_low` animations** and `light_weight_os` keeps Recents at `250 ms`.
2. Notice the **pure physics tuning option**: `ta.gdx` vs `ta.gdc` is purely CPU-side spring math and is decoupled from blur/material pipelines. A future customization tool can avoid the mixed-mode transition jarring either by keeping Launcher springs and WM transition vocabulary aligned, or by explicitly compensating for the `_low` platform level.
