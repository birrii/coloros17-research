# Consumers — OplusLauncher (`com.android.launcher`)

> **Scope & Provenance:** Read-only Phase 05.1 synthesis of Phase 03 (`ws3.2-launcher.md`, `ws3.6-reconciliation.md`, `research.db`, `feature-gate-precedence.md`). Artifact analyzed in Phase 03: `dump/com.android.launcher__system_ext__OplusLauncher.apk` (SHA-256 prefix `5b18a28993d5`, 82,675,438 B, 6 DEX files, build `RealmePallExportAallRelease`). Raw APK is not checked into this repo.

## Summary Table

| # | Consumer Class & Method | Gate / Identifier(s) | Caching | Effective State on RMX3943 | Section 14 Taxonomy | Evidence Level |
|---|---|---|---|---|---|---|
| 1 | `ui.gdg` (`PlatformLevelUtils.kt`: `gda`, `gdc`, `gdf`, `gdg`, `gdh`, `gdi`, `gdj`, `gdb`, `gdd`) | `persist.sys.oplus.anim_level`, `ro.separate.soft`, `animationBlurrySwitch`, `OplusPlatformLevelUtils` | Static once per process (`gda`→`ui.gdf`) | `gdj()`/`gdi()` flip **`true`** at `1`; `gdh()` `true` only at `4` | `COSMETIC`, `PERFORMANCE`, `HARDWARE_DEPENDENT` | `VERIFIED` |
| 2 | `ui.gdc` (`AnimationConfig.kt`: `gdb`, `gdc`, `gdd`, `gde`, `gdf`, `gdg`, `gdh`, `gda`, `gdi`) | `ui.gdg.*`, `jj.gdd.*` | Derived from `ui.gdg` | `gdb()` (Light spring table) `true` at `3`/`4`, **`false`** at `1`/`2`; `gde()` (0.0f corners) `true` at `4` only | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 3 | `jj.gdd.gde` / `jj.gdd.gdd` (`AnimFeatureUtils.kt`) | `com.android.launcher.light_weight_os`, `oplus.software.adaptive_smooth_animation`, `oplus.software.support_quick_launchapp` | Static | **`true` across ALL `anim_level` (1–4)** | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 4 | `jj.gdd.gdd` / `AppFeatureUtils` | `com.android.launcher.OVERLAY_DISABLED` | Static | Declared `my_stock` → `true` | `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| 5 | `AppFeatureUtils.isRLMDevice()` / `isHomeGestureLightAnimation()` | `com.android.launcher.device_rm`, `com.android.launcher.home_gesture_light_animation` | Static | `isRLMDevice()=true`; neutralizes `home_gesture_light_animation` | `REGIONAL`, `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| 6 | `OplusDepthController.setBlur()` | `ui.gdg.gdi()` | Per call | `OplusStaticBlurView` at `2`/`3`/`4`; **`OplusBlurManager.setBackgroundBlurRadius`** at `1` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 7 | `CustomRectFSpringAnim.gdw()` (`ta.gdc` vs `ta.gdx`) | `ui.gdc.gdb()` | Per animation | `ta.gdc` (750/1000, d=1.0) at `3`/`4`; **`ta.gdx`** (160/250, d=0.84) at `1`/`2` | `COSMETIC` | `VERIFIED` |
| 8 | `RenderEffectManager` / `BlurDrawableManager` | `sys.unirender.com.android.launcher.enable`, `system_material_blur_enable`, `BlurUtils.isMaterialBlurJumpSupported` | Startup | `isUniRenderOpen()=false`; binds `IBlurService` (fails on RMX3943) | `IMPLEMENTATION_DEPENDENT`, `PERFORMANCE` | `VERIFIED` |
| 9 | `OplusViewBackgroundRenderEffect` callers (`PopupScrimView`, `WorkSpaceScrimView`, `AllAppsBlurUtils`, `OplusLauncherAllAppsContainerView`) | `RenderNode.setBackgroundRenderEffect()` (`persist.sys.oplus.anim_level <= 2`) | Per call | **Bypass `COUIMaterialStateManager`**; directly invoke HWUI backdrop shaders at `1`/`2` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 10 | `wi.gde` / `wi.gdf` / `LauncherContentAnimType` (replacing `LauncherContentAnimManager`) | None directly (routed by `ui.gdg`/`ui.gdc`) | N/A | R8-obfuscated equivalents; no direct tier read | `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| 11 | `AbsAnimation` (`HandFollowScene`) | None | N/A | Generic hand-follow base class; no tier read | `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |

---

## Detailed Consumer Records

### `L-CON-LN-01` — `ui.gdg` (`PlatformLevelUtils.kt`)
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.2-01`, `F-3.2-02`, `ws3.2-launcher.md` §1.1, baksmali-verified `classes2.dex`)
- **Key Methods:**
  - `gda()`: cached into `gda: Ldv/gdh` via `ui.gdf` at process start. Returns `2` only if `SEPARATE_SOFT == "24749"` and RAM == 8 GiB (RMX3943 is `24723`); otherwise reads `SystemProperties.getInt("persist.sys.oplus.anim_level", -1)`.
  - `gdg()`: valid if `!isAnimationLevelDisable()` (`com.android.launcher.animation_level_disable` undeclared) and `gdc() in [1..4]`.
  - `gdb(ctx)` / `gdd(ctx)`: delegate to `OplusPlatformLevelUtils.getPlatformAnimationLevel()` / `getPlatformGaussianLevel()` → **always `1` on RMX3943** (resolves WS 3.2 open item via WS 3.6 R1/R2).
  - `gdj()` (`isHighGaussianLevel`): RUS override (`jj.gdd.gdc`, default `-1`) → `support_dynamic_blur` (undeclared) → `gdf(1)` (`anim_level == 1`).
  - `gdi(ctx)` (`isSupportRealtimeBlur`): returns `true` if `(gdj() && OplusBlurProperties.mSysAnimBlurSwitchEnable)` (RMX3943 has `animationBlurrySwitch=1`, so `mSysAnimBlurSwitchEnable == true`!) OR `(!gdg() && gdd(ctx)==3)` OR `isSupportDynamicBlur()`. **Flips `false` → `true` at `anim_level = 1`.**
  - `gdh(ctx)`: returns `true` at `4` (`gdf(4)`) and `false` at `1`/`2`/`3` (because `jj.gdd.gdc() == true`).
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`, `HARDWARE_DEPENDENT`

### `L-CON-LN-02` — `ui.gdc` (`AnimationConfig.kt`)
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.2-03`, `ws3.2-launcher.md` §1.3)
- **RMX3943 Evaluation (`jj.gdd.gdc()=true`, `gde()=true`, `gdd()=true`, `gdn=false`):**
  - `gdb()` (Light spring table): `false` (`1`/`2`), `true` (`3`/`4`).
  - `gdd()` / `gde()` (strip corner radii to `0.0f` during swipe/open/close, force `OverviewState` scrim `0.25f`, stack max 3 vs 10): `false` (`1`/`2`/`3`), **`true` (`4` only)**.
  - `gdc()`: `true` (`3` only).
  - `gda()`: `false` for all 1–4 (so `LightAnimInterceptor` does not force `LightAnimatorCreator` on normal app launches).
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-LN-03` — `jj.gdd.gde` (`com.android.launcher.light_weight_os`)
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.2-05`, `ws3.2-launcher.md` §1.2)
- **Declared In:** `my_stock/etc/extension/com.oplus.app-features.xml:10` (`true`)
- **Locked LightOS Behaviors (ALL `anim_level` 1–4):**
  - `isNotHighOSAnimation()` = `true`
  - `isLightEnterRecentsAnimation()` = `true` (forces 250 ms `MOVE_EASE` Recents enter/exit with `animFlags |= 64`)
  - `isLightFolderAnimation()` = `true`
  - `isPagePreviewDisableBlur()` = `true`
  - `isDisableWallPaperZoomOut()` = `true`
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`
- **Mixed-Mode Impact:** Even at `anim_level=1`, these gates remain `true` while springs shift to flagship `ta.gdx` and `OplusDepthController` flips to SurfaceFlinger blur requests.

### `L-CON-LN-04` — `com.android.launcher.OVERLAY_DISABLED`
- **Evidence Level:** `VERIFIED` (Phase 03 `feature-gate-precedence.md`, `ws3.5-overlays-config.md` §3)
- **Declared In:** `my_stock/etc/extension/com.oplus.app-features.xml:41` (`true`)
- **Resolver:** `AppFeatureProviderUtils` in `jj.gdd.gdd` (static).
- **Note:** Exact UI/overlay consumer branches beyond `jj.gdd.gdd` are not broken out separately in Phase 03 summaries (`INFERRED` to feed lightweight/no-overlay Launcher path).
- **Taxonomy:** `IMPLEMENTATION_DEPENDENT`

### `L-CON-LN-05` — `com.android.launcher.device_rm`
- **Evidence Level:** `VERIFIED` (Phase 03 `ws3.2-launcher.md` §1.2, `feature-gate-precedence.md`)
- **Declared In:** `my_stock/etc/extension/com.oplus.app-features.xml:124` (`true`)
- **Consumer:** `AppFeatureUtils.isRLMDevice()` → `true`.
- **Interaction:** Neutralizes `com.android.launcher.home_gesture_light_animation` (declared in `my_product/etc/extension/feature_com.android.launcher.xml:5`) because `isHomeGestureLightAnimation()` evaluates `feature && !isRLMDevice()`.
- **Taxonomy:** `REGIONAL`, `IMPLEMENTATION_DEPENDENT`

### `L-CON-LN-06` — `OplusDepthController.setBlur()`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.2-06`, `ws3.2-launcher.md` §2.3)
- **Source Class / Method:** `com.android.quickstep.OplusDepthController.setBlur(float, boolean)` (`:1165-1245`)
- **Condition:**
  - At `anim_level` `2`/`3`/`4`: `ui.gdg.gdi()` is `false` → skips SurfaceControl blur, uses `OplusStaticBlurView.setAlpha(f9)`, sets `mCurrentBlur = -1`.
  - At `anim_level` `1`: `ui.gdg.gdi()` is **`true`** → skips `OplusStaticBlurView` fade and calls `OplusBlurManager.setBackgroundBlurRadius(transaction, mSurface, mCurrentBlur [0..180], oplusBlurParam)` (`BlurType=2`, `MirrorParams(2, mMirrorScale)`, `MaterialParams`).
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-LN-07` — `CustomRectFSpringAnim.gdw()` (`ta.gdc` vs `ta.gdx`)
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.2-04`, `ws3.2-launcher.md` §2.2, `CustomRectFSpringAnim.java:1510-1590`)
- **`ta.gdc` (`anim_level` `3`/`4`):** critically damped (`damping=1.0f`), open `1000/600` (alpha delay `20/50 ms`), close `750/550` (alpha delay `20/85 ms`).
- **`ta.gdx` (`anim_level` `1`/`2`):** loose/underdamped close (`250/160`, **`damping=0.84f`**, alpha delay `110/140 ms`), open `420` (`damping=1.04/1.12`). Also switches `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR` from `gdp(0.5, 0.0)` to `gdp(0.7, 0.0)`.
- **Taxonomy:** `COSMETIC`

### `L-CON-LN-08` — `LauncherContentAnimManager` Absence & R8 Equivalents (`wi.gde` / `wi.gdf`)
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.2-07`, `ws3.2-launcher.md` §5.1)
- **Finding:** No class named `LauncherContentAnimManager` exists in `OplusLauncher.apk` (`RealmePallExportAallRelease`). R8-obfuscated equivalents are:
  - `wi.gde` — `BaseAnimationEngine` (`keepContentAnim` logging)
  - `wi.gdf` — `ContentAnimConfig` (`isAllAppState`, `isPredictBack`, `isResidentRemote`)
  - `com.oplus.quickstep.anim.LauncherContentAnimType` — enum `{ DRAGLAYER, WORKSPACE }`
- None read `persist.sys.oplus.anim_level` directly; tier routing is performed upstream by `ui.gdg`/`ui.gdc`.
- **Taxonomy:** `IMPLEMENTATION_DEPENDENT`

### `L-CON-LN-09` — Direct HWUI Backdrop Callers & Drawables
- **Evidence Level:** `VERIFIED` (Phase 03 `ws3.3-framework.md` §2.2, `ws3.4-material-graphics.md` §2.1)
- **Callers:** `PopupScrimView`, `WorkSpaceScrimView`, `AllAppsBlurUtils`, `OplusLauncherAllAppsContainerView` call `OplusViewBackgroundRenderEffect.setBackgroundRenderEffect()` **without** checking `COUIMaterialStateManager`. At `anim_level=1`/`2`, `RenderNode.setBackgroundRenderEffect()` accepts these calls directly.
- **`LayerBlurDrawable` / `RenderEffectDrawable` Status:** Explicit class names `LayerBlurDrawable` and `RenderEffectDrawable` are **NOT** recorded in Phase 03 `ws3.2-launcher.md` or `research.db` (`UNKNOWN` whether absent, R8-obfuscated, or outside Phase 03 summaries). The verified drawable/blur-proxy classes in Launcher are `OplusStaticBlurView`, `BlurDrawableManager` (`IBlurService` IPC), and `OplusViewBackgroundRenderEffect`.

## Unresolved Gaps
- `LayerBlurDrawable` / `RenderEffectDrawable`: no hits in checked-in Phase 03 reports/indexes (`UNKNOWN` — requires raw `OplusLauncher.apk` verification).
- `com.oplus.launcher.graphic.GaussianBlur` (`libgaussgraphic.so`) NE10 CPU blur callers are referenced natively (`surfaceflinger-and-renderengine.md` §5) but not mapped to specific Java UI views in repo reports.
- `OplusDepthController`'s runtime output when `OplusBlurManager.setBackgroundBlurRadius()` executes with `ro.oplus.gaussianlevel=1` on RMX3943 (`anim_level=1`) was not runtime-captured in Phase 04.
