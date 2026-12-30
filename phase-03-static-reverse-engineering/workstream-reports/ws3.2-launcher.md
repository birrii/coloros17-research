# Workstream 3.2 — OplusLauncher & Gesture Animations Evidence Ledger

- **Artifact:** `dump/com.android.launcher__system_ext__OplusLauncher.apk` (SHA-256 prefix `5b18a28993d5`, `82,675,438` B, 6 DEX files `classes.dex`–`classes6.dex`, `22,577` JADX Java sources)
- **Status:** Initial evidence collection complete; baksmali-verified decisive branches in `classes.dex` and `classes2.dex`.

---

## 1. Core Tier Engines & Live RMX3943 Feature Gates

### 1.1 `ui.gdg` (`PlatformLevelUtils.kt`, `classes2.dex`) — Baksmali-Verified
- **`gda()` (cached into `gda: Ldv/gdh` via `ui.gdf`, read once at process start):**
  - Hardcoded project override: only if `b5.gda` (`OplusPropertyList.SEPARATE_SOFT`, `24723` on RMX3943) == `"24749"` and RAM == 8 GiB -> returns `2`. Otherwise reads `SystemProperties.getInt("persist.sys.oplus.anim_level", -1)`.
- **`gdg()` (`isAnimationLevelValid`):**
  - Returns `false` if `AppFeatureUtils.isAnimationLevelDisable()` (`com.android.launcher.animation_level_disable`, **not declared** on RMX3943) or `gdc() == -1`; otherwise checks `gdc() in [1, 2, 3, 4]`. On RMX3943 with `persist.sys.oplus.anim_level` in `{1, 2, 3, 4}`, `gdg() == true`.
- **`gdf(int level)` (exact tier equality):**
  - If `!gdg()` -> `false`.
  - If `AppFeatureUtils.isAnimationLevelAAsAPlus()` && `gdc() == 2` -> maps level `2` to `1`.
  - Else returns `gdc() == level`.
- **`gdb(Context)` & `gdd(Context)` (fallback platform API):**
  - Calls `OplusPlatformLevelUtils.getInstance(context).getPlatformAnimationLevel()` / `getPlatformGaussianLevel()` (deferred to Workstream 3.3 `oplus-framework.jar`). Note `gdd(Context)` returns `2` early if `isRLMDevice() && isShowMiddleLevelGaussian()`.
- **`gdj()` (`isHighGaussianLevel`):**
  1. If `jj.gdd.gdc` (RUS override, default `-1`) != `-1` -> returns `gdc > 0`.
  2. Else if `jj.gdd.gdf` (`com.android.launcher.support_dynamic_blur`, **not declared** on RMX3943) -> `true`.
  3. Else if `ui.gdg.gdg()` -> returns **`ui.gdg.gdf(1)`** (`anim_level == 1`)!
- **`gdi(Context)` (`isSupportRealtimeBlur` / SurfaceControl blur gate):**
  - Baksmali (`ui/gdg.smali` L895–950): returns **`true`** if ANY of:
    1. **`ui.gdg.gdj() && OplusBlurProperties.mSysAnimBlurSwitchEnable`** (On RMX3943: `animationBlurrySwitch=1` in `settings_system.txt`, so **`mSysAnimBlurSwitchEnable == true`**! Therefore setting `anim_level=1` flips `ui.gdg.gdi(context)` from `false` to **`true`**!)
    2. `!ui.gdg.gdg() && ui.gdg.gdd(context) == 3`
    3. `AppFeatureUtils.isSupportDynamicBlur()`
- **`gdh(Context)` (Light/Low no-blur scrim tier):**
  - When `gdg() == true`: returns `true` if `(gdf(3) && !jj.gdd.gdc()) || gdf(4)` (Baksmali `ui/gdg.smali` L790–830). Wait: because `jj.gdd.gdc() == true` on RMX3943 (`adaptive_smooth_animation` / `support_quick_launchapp`), at **`anim_level == 3`**, `gdh(context) == false`, while at **`anim_level == 4`**, `gdh(context) == true`! At **`anim_level == 1`**, `gdh(context) == false`!

### 1.2 `jj.gdd` (`AnimFeatureUtils.kt`, `classes2.dex`) — Live RMX3943 Values
- `jj.gdd.gde()` (`isLightWeightOs`): `AppFeatureProviderUtils` `"com.android.launcher.light_weight_os"` -> **`true`** (`my_stock/etc/extension/com.oplus.app-features.xml:10`).
- `jj.gdd.gdd()` (`jj/gda.java`): `gde() || "com.android.launcher.light_animator" || ui.gdg.gdk(ctx)` -> **`true`** on RMX3943 (because `gde() == true`) regardless of `anim_level`!
- `jj.gdd.gdc()` (`jj.gdd.gdg` / `stack/view/gds(2)`): `hasFeature("oplus.software.support_quick_launchapp") || hasFeature("oplus.software.adaptive_smooth_animation")` -> **`true`** (`my_product` declares BOTH!).
- `jj.gdd.gdb()` (`sm6115` CPU check) -> **`false`** (Dimensity 6300).
- `ui.gde.gdb()` (projects `24928/24978..24981`) -> **`false`** (RMX3943 `ro.separate.soft=24723`).
- `jj.gdd.gdn` (`jj/gdb.java`): `SM6115 || ui.gde.gdb() || "com.android.launcher.rlm_c_animation_level"` -> **`false`** on RMX3943 (`rlm_c_animation_level` is not declared).
- `AppFeatureUtils.isCAnimationLevelEnabled()` (`"com.android.launcher.rlm_c_animation_level"`): **`false`** on RMX3943.
- `AppFeatureUtils.isHomeGestureLightAnimation()` (`"com.android.launcher.home_gesture_light_animation" && !isRLMDevice()`): **`false`** on RMX3943 (`isRLMDevice() == true` via `com.android.launcher.device_rm` in `my_stock`!).
- `AppFeatureUtils.isNotHighOSAnimation()`: `jj.gdd.gde() || "com.android.launcher.light_animator" || gdg.gdk(ctx) || gdg.gdb(ctx)==2` -> **`true`** on RMX3943 (because `jj.gdd.gde() == true`).
- `AppFeatureUtils.isLightEnterRecentsAnimation()` / `isLightFolderAnimation()` / `isPagePreviewDisableBlur()` / `isDisableWallPaperZoomOut()`: `jj.gdd.gdd() || ...` -> **`true`** on RMX3943 across ALL `anim_level`s (1–4) because `com.android.launcher.light_weight_os` is set!

### 1.3 `ui.gdc` (`AnimationConfig.kt`, `classes2.dex`) — Exact Evaluation on RMX3943 by `anim_level`
Using RMX3943 verified inputs (`jj.gdd.gdc() == true`, `jj.gdd.gde() == true`, `jj.gdd.gdd() == true`, `jj.gdd.gdn == false`, `jj.gdd.gdk` (`light_launch_app_animation`) `== false`):

| Method | Formula | `level=1` | `level=2` | `level=3` | `level=4` |
|---|---|---:|---:|---:|---:|
| `ui.gdg.gdf(N)` | `anim_level == N` | `gdf(1)=T` | `gdf(2)=T` | `gdf(3)=T` | `gdf(4)=T` |
| `ui.gdc.gdf()` | `gdf(1) \|\| gdf(2)` (High/Mid) | **TRUE** | **TRUE** | FALSE | FALSE |
| `ui.gdc.gdg()` | `gdf(4) \|\| gdf(3)` (Light) | FALSE | FALSE | **TRUE** | **TRUE** |
| `ui.gdc.gdd()` | `jj.gdd.gdc() && gdf(4)` | FALSE | FALSE | FALSE | **TRUE** |
| `ui.gdc.gdc()` | `jj.gdd.gdc() && gdf(3)` | FALSE | FALSE | **TRUE** | FALSE |
| `ui.gdc.gdb()` | `jj.gdd.gdc() && gdg()` (Light spring table) | FALSE | FALSE | **TRUE** | **TRUE** |
| `ui.gdc.gde()` | `gdd() && !(24055\|24279\|23071)` | FALSE | FALSE | FALSE | **TRUE** |
| `ui.gdc.gdh()` | `gdc() ? gdd() : (gdg() \|\| jj.gdd.gdd() \|\| gdk)` | FALSE | FALSE | FALSE | **TRUE** |
| `ui.gdc.gda()` | `(gdd() && gdn) \|\| (gdh() && !gdb())` | FALSE | FALSE | FALSE | FALSE |
| `ui.gdc.gdi()` | `gdc() && (gdf() \|\| gdf(3) \|\| (gdf(4) && !gda()))` | TRUE | TRUE | TRUE | TRUE |

Notice the key split:
- At **`anim_level=3`**, `ui.gdc.gdd()==false` and `ui.gdc.gdc()==true`, so Launcher uses the **Light spring parameter table** (`ta.gdc`, `gdb()==true`) WITHOUT the stripped `anim_level==4` low-tier disables (`gde()==false`, `gdh()==false`).
- At **`anim_level=4`**, `gdd()==true`, `gde()==true`, `gdh()==true`: corner radii during swipe/open/close are zeroed (`ui.gdc.gde() ? 0.0f` in `PredictiveBackCloseAnimatorCreator`, `SwipeToHomeAnimCreator`, `OplusLauncherAppTransitionHelper`), adaptive screen radius is forced in `RectTransformHelper`, scrim fade is canceled (`SwipeToHomeAnimCreator:664`), `OverviewState` scrim alpha uses `0.25f`, unlock anim & stack depth are simplified (`StackInfo` max 3 vs 10), and Light spring table `ta.gdc` is active.
- At **`anim_level=1`**, **`ui.gdc.gdb()` flips to `FALSE`** (leaving Light spring table -> switching to **Flagship underdamped spring table `ta.gdx`**!) AND **`ui.gdg.gdi()` / `ui.gdg.gdf(1)` flip to `TRUE`** (activating **Flagship real-time hardware `OplusBlurManager` blur, SurfaceControl effects, Stack full mode, and wallpaper/drawer dynamic blur**!) WHILE **`light_weight_os` gates (`jj.gdd.gde()/gdd()`) STAY `TRUE`**!

---

## 2. Launch, Close, Gesture & Spring Physics Paths

### 2.1 Creator Selection (`LightAnimInterceptor` + `LightAnimatorCreator`)
- `QuickstepTransitionManager.init` registers `LightAnimInterceptor` (priority 30) and `LightAnimatorCreator` before `IconLaunchAnimatorCreator`, `ResidentRemoteAnimatorCreator`, `AppCloseAnimatorCreator`.
- `LightAnimInterceptor.onPreStart` (`LightAnimInterceptor.smali` L85–288):
  - Open transitions (`type.gdc()`): sets `force_light_anim=true` only if `ui.gdc.gda() == true`. Because `jj.gdd.gdn == false` and `ui.gdc.gdb()` vs `gdh()` never produce `!gdb() && gdh()`, `ui.gdc.gda()` is `false` on RMX3943 for all levels 1–4. Thus app launch normally uses `IconLaunchAnimatorCreator` -> `OplusLauncherAppTransitionHelperV2` (`CustomRectFSpringAnim` + `FloatingIconView` icon animation, NOT `LightAnimatorCreator`) unless triggered by fallback/game mode!
  - Close transitions (`!type.gdf()`): sets `force_light_anim=true` if `shouldUseLightCloseAnimation()` returns `true`, otherwise `AppCloseAnimatorCreator` / `SwipeToHomeAnimCreator`.
- **Important anomaly at `anim_level=1` in `FloatingIconView` icon visibility (`OplusLauncherAppTransitionHelper.java` L4856–4870):**
  - At `anim_level=3` (`ui.gdg.gdb(ctx)` vs `ui.gdg.gdf(3)` — verify `OplusPlatformLevelUtils` in WS 3.3), check line 4858: `if (ui.gdg.gdb(context) == 3)` controls icon alpha threshold (`1.0f - f28 > 0.0f` vs `> 0.9f`)! Wait: `ui.gdg.gdb(context)` calls **`OplusPlatformLevelUtils.getPlatformAnimationLevel()`** (NOT `ui.gdg.gda()`!). We MUST check in Workstream 3.3 whether `OplusPlatformLevelUtils.getPlatformAnimationLevel()` reads `persist.sys.oplus.anim_level` or `ro.oplus.*`!

### 2.2 Spring Physics Tables (`CustomRectFSpringAnim.gdw`, `ta.gdc` vs `ta.gdx`, `classes2.dex`)
`CustomRectFSpringAnim.gdw()` (`CustomRectFSpringAnim.java` L1510–1590) selects spring table **`wVar`**:
- When `ui.gdc.gdb() == true` (**`anim_level` 3 or 4**): uses **`ta.gdc`** (LightOS table):
  - Open (`ti.gdb`): `centerX / rectY / width / rectRadio / radius` stiffness = **`1000.0f` (speed 0) / `600.0f` (speed 1)**, damping = **`1.0f`** (critically damped, no bounce); alpha stiffness = **`1000.0f`**, delay = **`20 / 50 ms`**.
  - Close (`ti.gda`): `centerX / rectY / width / rectRadio / radius` stiffness = **`750.0f` (speed 0) / `550.0f` (speed 1)**, damping = **`1.0f`** (critically damped, no bounce); alpha stiffness = **`1000.0f`**, delay = **`20 / 85 ms`**.
- When `ui.gdc.gdb() == false` (**`anim_level` 1 or 2**): falls back to **`ta.gdx`** (Flagship/Normal table):
  - Open (`ti.gdo`): stiffness = **`420.0f`**, damping = **`1.04f` / `1.12f`**, radius = **`400.0f, 1.0f`**, alpha = **`2000.0f, 1.0f`**, delay = **`20 ms`**, duration/factor longer.
  - Close (`ti.gdn`): stiffness = **`250.0f` (speed 0) / `160.0f` (speed 1)**, damping = **`0.84f`** (**underdamped oscillating spring**), radius = **`400.0f / 300.0f`**, alpha = **`3000.0f, 1.0f`**, delay = **`110 / 140 ms`**.
- **Cross-mismatch with `light_weight_os` + `Interpolators` + `SwipeToHomeAnimCreator`:**
  - Setting `anim_level=1` switches `CustomRectFSpringAnim` from tight critically-damped `750/1000, d=1.0` springs (`ta.gdc`) to loose underdamped `160/250, d=0.84` springs (`ta.gdx`) and longer alpha delay (`110-140ms`), AND switches `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR` from `gdp(0.5, 0.0)` (`3/4`) to `gdp(0.7, 0.0)` (`1/2`).
  - Meanwhile, **because `com.android.launcher.light_weight_os` is XML-locked ON (`jj.gdd.gde() == true` -> `jj.gdd.gdd() == true`)**:
    - `isLightEnterRecentsAnimation()` stays `TRUE` (`OplusQuickstepAtomicAnimationFactoryImpl` forces light 250ms `MOVE_EASE` Recents enter/exit with `animFlags |= 64`)
    - `isLightFolderAnimation()` stays `TRUE`
    - `isDisableWallPaperZoomOut()` stays `TRUE` (even at `anim_level=1`, Launcher disables wallpaper zoom-out!)
    - `isPagePreviewDisableBlur()` stays `TRUE`
    - `OplusWSNAnimationHelper.isSupportWsnFullAnimation()` flips `false` (`3/4`) -> `true` (`1/2`).

### 2.3 Launcher Blur & Rendering (`RenderEffectManager`, `OplusDepthController`, `BlurDrawableManager`)
- **UniRender / ComposeUni (`RenderEffectManager.java`):**
  - `isUniRenderOpen()` requires: `sys.unirender.com.android.launcher.enable` (`0` on RMX3943 -> cached `false`) AND `mSysMaterialBlurSwitchEnable` (`Settings.System.system_material_blur_enable=1` -> `true`) AND `BlurUtils.isMaterialBlurJumpSupported()` AND `!mIsUseBlurDrawable`. Thus `isUniRenderOpen()` is **always `false`** on RMX3943 regardless of `anim_level`.
  - In `LauncherApplication.onCreate()`, when `!isUniRenderOpen() && system_material_blur_enable == 1` (true on RMX3943), Launcher binds to **`BlurDrawableManager` (`IBlurService` IPC to `BlurService.apk` / `com.oplus.blur`)** (investigated in WS 3.4).
- **Hardware Wallpaper Blur & Card/Folder/Drawer Blur Split at `anim_level=1`:**
  - `OplusDepthController.setBlur(float, boolean)` (`OplusDepthController.java` L1165–1245) checks `!ui.gdg.gdi(baseQuickstepLauncher)`:
    - At **`anim_level=3` or `4`**: `ui.gdg.gdi() == false` -> skips SurfaceControl blur and falls back to `OplusStaticBlurView` (`setAlpha(f9)`), `mCurrentBlur = -1`.
    - At **`anim_level=1`**: `ui.gdg.gdj()` (`isHighGaussian`) becomes `true`, AND `animationBlurrySwitch=1` (`mSysAnimBlurSwitchEnable == true`) -> **`ui.gdg.gdi()` flips to `TRUE`** -> calls **`OplusBlurManager.setBackgroundBlurRadius(transaction, mSurface, mCurrentBlur [0..180], oplusBlurParam)`** (`BlurType=2`, `MirrorParams(2, mMirrorScale)`, `MaterialParams`).
    - **If SurfaceFlinger/RenderEngine or `OplusBlurManager` on RMX3943 (`ro.oplus.gaussianlevel=1`, `disable_volume_blur=1`) drops/clamps or lacks GPU blur backing, `OplusDepthController` skips `mStaticBlurView.setAlpha(f9)` completely while sending `OplusBlurParam` to SF -> producing missing blur/transparent background during gestures/app transitions!** (Verify `OplusBlurManager` + `SurfaceFlinger` in WS 3.3 & 3.4!)
  - Similarly, **`ui.gdg.gdf(1)`** directly enables blur/effect paths ONLY at `anim_level=1` in:
    - `com/oplus/quickstep/gesture/gda.java:2243` (`if (ui.gdg.gdf(1) && OplusBlurProperties.mSysAnimBlurSwitchEnable)`) — interrupt/capsule transition blur
    - `OplusColorFilterContainerView.java:827,1330` & `BackgroundAnimationManager.java:368,486,550,812,851` — All Apps drawer/category folder blur (`if (gdg.gdf(1) && OplusBlurProperties.mSysMaterialBlurSwitchEnable)`)!
    - `h2.java:390` (`LauncherActivityInterface`) — `iconPaperZoom` in All Apps (`if (ALL_APPS && (!mSysMaterialBlurSwitchEnable || !gdg.gdf(1)))`)!
    - `Stack.java:698,1284,1505`, `StackCacheManager.java:386`, `GroupCardStackCacheManager.java:53`, `WorkspaceStateTransitionAnimation.java:572,1071` — Shelf/Stack container behavior.
    - `OverviewState.java:177` & `BackgroundAppState.java:49` — Scrim alpha `gdg.gdh(ctx)`: `0.0f` at `anim_level=1,2,3` vs `0.25f` fallback scrim at `anim_level=4`!

---

## 3. Handoff to Workstream 3.3 (`oplus-framework.jar` & Framework Services)
Open items requiring verification in WS 3.3:
1. Exact implementation of `com.oplus.util.OplusPlatformLevelUtils` (`getPlatformAnimationLevel()`, `getPlatformGaussianLevel()`), and whether it reads `persist.sys.oplus.anim_level` or `sys.oplus.anim_level` or `ro.oplus.gaussianlevel`.
2. Producer and sync logic of `sys.oplus.anim_level=1` vs `persist.sys.oplus.anim_level=3` (`getprop.txt` mismatch!).
3. Implementation of `com.oplus.graphics.OplusBlurManager.setBackgroundBlurRadius()` used by `OplusDepthController` when `anim_level=1`.
4. Consumers of `oplus.software.windowanimaiton.light` (declared `true` on RMX3943) in WindowManager / SurfaceControl / Shell transitions.

---

## 5. Prompt-listed launcher targets verified in the close-out pass (addendum)

### 5.1 `LauncherContentAnimManager` — naming drift, not an omission — `STATICALLY VERIFIED`
- **No class named `LauncherContentAnimManager` exists in `OplusLauncher.apk` (R8-obfuscated build `RealmePallExportAallRelease`).** The functional equivalents shipped in this firmware are:
  - `wi.gde` — `BaseAnimationEngine` (content-ended reason handling, `keepContentAnim` logging);
  - `wi.gdf` — `ContentAnimConfig` (`isAllAppState`, `isPredictBack`, `isResidentRemote`);
  - `com.oplus.quickstep.anim.LauncherContentAnimType` — enum `{ DRAGLAYER, WORKSPACE }`.
- None of these read `persist.sys.oplus.anim_level` directly; the tier routing happens upstream in `ui.gdg` (property cache + tier helpers) and `ui.gdc` (spring-table selection), which feed the spring parameters into the content-animation engine (WS 3.2 §2, §3).

### 5.2 `AbsAnimation` — present, not a tier consumer — `STATICALLY VERIFIED`
- `com.android.quickstep.util.animation.AbsAnimation<T>` exists with a `HandFollowScene` enum (`OVERLAY_SHOWN`, `PULL_DOWN_GLOBAL_SEARCH`, `SWIPE_UP_OTHER`, …). It contains **no `SystemProperties`, no `anim_level`, no feature read** — it is the generic hand-follow/animation base class (spring value + target propagation for gesture interruption).
- Conclusion: `AbsAnimation` retargets springs generically; the *differentiating* duration/damping/stiffness tables are selected by `CustomRectFSpringAnim.gdw()` from `ui.gdc.gdb()` (`ta.gdx` at anim 1/2 vs `ta.gdc` at 3/4), not by `AbsAnimation` itself.
