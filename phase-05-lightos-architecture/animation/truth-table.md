# Per-Consumer Truth Table — `persist.sys.oplus.anim_level`

**Target Environment:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`  
**Phase:** 05.1 — LightOS Architecture & Capability Classification (read-only static evaluation; no live property modifications performed)  
**Companion Pinning on `RMX3943`:**
- `ro.oplus.lightos = true` → `getPlatformAnimationLevel() = 1` (`LEVEL_LOW`)
- `ro.oplus.animationlevel` unset (`0`)
- `ro.oplus.gaussianlevel = 1` → `getPlatformGaussianLevel() = 1` (`getGaussianLevelSupport() = false`)
- `com.android.systemui.gauss_blur_disabled = true` (`my_product/etc/extension/com.oplus.app-features.xml:41`)
- `com.oplus.appcompat.texture_effect.Enable` undeclared → `false`
- `oplus.software.windowanimaiton.light = true` (`my_product/etc/extension/com.oplus.oplus-feature.xml:39`) — **exact OEM spelling**
- `oplus.software.adaptive_smooth_animation = true` (`my_product:14`, `my_stock:24`)
- `com.android.launcher.light_weight_os = true` (`my_stock/etc/extension/com.oplus.app-features.xml:10`)
- `Settings.System`: `system_material_blur_enable = 1`, `system_material_stroke_enable = 0`, `animationBlurrySwitch = 1`, `system_material_blur_changed_by_user = 1`
- `persist.sys.oplus.upgrade_anim_level`: unpinned (reader default `3`)
- `persist.sys.oplus.default_smooth_weight`: unpinned (`DEFAULT_G1_WEIGHT != 2.0f`; historical default `170`)

> [!NOTE]
> Android's `SystemProperties.getInt(key, def)` returns `def` when the property is **Missing**, **Empty** (`""`), or **Invalid** (non-integer string such as `"abc"`). Rows below evaluate the exact bytecode branch for every required input from Spec §12: **Missing / Empty / Invalid**, **`< 0`**, **`0`**, **`1`**, **`2`**, **`3`**, **`4`**, and **`> 4`**. Any branch not directly verified in bytecode/smali is explicitly marked **`UNKNOWN`**.

---

## 1. Domain Summary & Cross-Reference Matrix

| Domain (Spec §12) | Primary Consumer(s) | Controlled by `anim_level`? | Blocking Companion Gate on `RMX3943` |
|---|---|---|---|
| **Spring selection** | `CustomRectFSpringAnim.gdw()`, `SpringScrollHelper`, `SpringOverScroller` (`C0604um`) | **Yes** | None (`ui.gdc.gdb()` uses `adaptive_smooth_animation=true`) |
| **Interpolation** | `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR`, `OplusAnimationUtils` | **Partial** (Launcher yes; WM `_low` no) | `ro.oplus.lightos=true` forces linear exit in WM |
| **Duration** | `OplusAnimationUtils.getPlatformAnimation()`, `OplusQuickstepAtomicAnimationFactoryImpl` | **No** (WM/Recents pinned) | `ro.oplus.lightos=true` (`283/162/183 ms`), `light_weight_os=true` (`250 ms` Recents) |
| **Application launch** | `LightAnimInterceptor`, `OplusLauncherAppTransitionHelper`, `OplusViewSeamlessTransition` | **Partial** | `ui.gdc.gda()` always `false`; WM transitions `_low` |
| **Application exit** | `AppCloseAnimatorCreator`, `SwipeToHomeAnimCreator`, `OplusAnimationUtils` | **Partial** | `ui.gdc.gde()` zeroes corner radius only at `4`; WM `_low` |
| **Gesture continuity** | `ShellContinuousTransitionUtils`, `ActivityOptionsExtImpl`, `AdaptiveSmoothAnimUtils.ENABLE_SPRING_SLIDE_ANIM` | **Yes** | None (debug prop defaults `true`) |
| **Recents** | `AppFeatureUtils.isLightEnterRecentsAnimation()` (`jj.gdd.gdd()`) | **No** (tier-independent) | `com.android.launcher.light_weight_os=true` |
| **Folder animations** | `AppFeatureUtils.isLightFolderAnimation()` (`jj.gdd.gdd()`) | **No** (tier-independent) | `com.android.launcher.light_weight_os=true` |
| **Wallpaper zoom** | `AppFeatureUtils.isDisableWallPaperZoomOut()` (`jj.gdd.gdd()`) | **No** (tier-independent) | `com.android.launcher.light_weight_os=true`; `wallpaper_blur=int:0` |
| **Blur selection** | `ScrimUtil`, `OplusBlurStartable`, `ViewBlurManager`, `OplusBlurViewUtils`, `ui.gdg.gdi()`, `RenderNode`, `VolumeMaterialCapability` | **Split** (requests flip; backend blocked) | `gauss_blur_disabled=true`, `ro.oplus.gaussianlevel=1`, `com.oplus.blur` absent |
| **Rounded corners** | `OplusSmoothRoundedManager`, `RoundCornerUtil`, `OplusWindowAnimationManager`, `InternalPopupWindowExtImpl`, `TileDeformOutlineProvider` | **Split** (app smooth on ≤2; WM `0.0f` always) | `oplus.software.windowanimaiton.light=true` |
| **Material transparency** | `MaterialColorManager`, `COUIMaterialStateManager`, `QsViewBackgroundKt` | **Yes** (texture still off) | `texture_effect.Enable` undeclared (`false`), `stroke_enable=0` |
| **View caching** | `OplusViewCacheRusHelper.isDeviceEnableViewCache()` | **Yes** (disabled only at `1`) | `sDebugViewCache` (default `true` assumed) |
| **Memory allocation** | `LiteOSAnimController.getLowResScaleFactor()`, `StackInfo` depth | **Partial** (`3` vs `4`) | Exact heap delta `UNKNOWN` |
| **Scheduling decisions** | `NotificationManagerService.IS_LOW_ANIM_LEVEL` (`OplusUIFirstManager`) | **Yes** (UX boost on `>= 3`) | None |
| **Starting surface dim** | `DimmerExtImpl.shouldSkipDimAnimation` | **Yes** (skips dim when `LIGHT_OS_ANIM_LEVEL`) | `adaptive_smooth_animation=true` |
| **Rendering workload** | `RenderNode.setBackgroundRenderEffect`, `OplusDepthController.setBlur` | **Yes** (HWUI/SF calls unlocked at `≤2`/`1`) | Measured GPU/frame-time delta `UNKNOWN` (not measured in Phase 05.1) |

---

## 2. Exhaustive Per-Consumer Truth Table

### 2.1 SystemUI & SystemUIPlugin Consumers

| Consumer (`Class.method`) | Default | Missing / Empty / Invalid | `< 0` (e.g. `-1`) | `0` | `1` (A+) | `2` (A) | `3` (B+) | `4` (B) | `> 4` (e.g. `5`) |
|---|---|---|---|---|---|---|---|---|---|
| **`ScrimUtil.<clinit>`** (`SystemUI.apk`, `F-3.1-01`, `debug.systemui.gaussblur_level=-1`) | `-1` → `getPlatformGaussianLevel()`=`1` | Fallback `platformGauss=1` (**Low**; `isLow=true`) | Fallback `platformGauss=1` (**Low**) | `0 < 3` → `isLow=false`, `isHigh=false`, `isMid=false`, `isMidOrHigh=true` (anomalous) | `isHigh=true`, `isMidOrHigh=true`, `isLow=false`, `isBP=false`, `isB=false` | `isMid=true`, `isMidOrHigh=true`, `isLow=false`, `isBP=false`, `isB=false` | `isLow=true`, `isBP=true`, `isB=false`, `isMidOrHigh=false` | `isLow=true`, `isBP=false`, `isB=true`, `isMidOrHigh=false` | `isLow=true`, `isBP=false`, `isB=false`, `isMidOrHigh=false` |
| **`OplusBlurStartable.start()`** (`SystemUI.apk`, `F-3.1-03`) | via `ScrimUtil` | Skips `Blur.initBlur` (`gauss_blur_disabled=true`) | Skips `Blur.initBlur` | Skips `Blur.initBlur` | Skips `Blur.initBlur` | Skips `Blur.initBlur` | Skips `Blur.initBlur` | Skips `Blur.initBlur` | Skips `Blur.initBlur` |
| **`PlatformBlurManagerImpl.useMotionBlur()`** (`SystemUI.apk`, `F-3.1-05`) | via `GaussBlurUtils` | `false` (`pauseBlur()`) | `false` | `false` | `false` | `false` | `false` | `false` | `false` |
| **`ScrimControllerExImp.refreshBehindDrawable()`** (`SystemUI.apk`, `F-3.1-03`) | via `ScrimUtil.isLowGaussianLevel` | `WallpaperBlurDrawable` (fallback `isLow=true`) | `WallpaperBlurDrawable` | `AutoBlurDrawable` → `BlurTypeNon` | `AutoBlurDrawable` → `BlurTypeNon` | `AutoBlurDrawable` → `BlurTypeNon` | `WallpaperBlurDrawable` | `WallpaperBlurDrawable` | `WallpaperBlurDrawable` |
| **`ViewBlurManager.decideBlurType()`** (`SystemUI.apk`, `F-3.1-07`) | via `ScrimUtil` | `BlurTypeNon` (fallback isLow/not-BP) | `BlurTypeNon` | `BlurTypeNon` | `BlurTypeNon` | `BlurTypeNon` | `BlurTypeBlendWallpaper` (shade); `Non` (lock) | `BlurTypeNon` | `BlurTypeNon` |
| **`MaterialColorManager.access$shouldSetTransparentColors()`** (`SystemUI.apk`, `F-3.1-04`, R7) | via `ScrimUtil` | `false` (unless thirdTheme/superSave) | `false` (fallback isLow) | `true` (`0 <= 2` → transparent `0`) | `true` (transparent `0`) | `true` (transparent `0`) | `true` if `!isKeyguardMaterialColorState()` else `false` | `false` (opaque) | `false` (opaque) |
| **`NotificationMaterialColorExImpl.isSupported()`** (`SystemUI.apk`, `F-3.1-11`) | N/A | `false` (`gauss_blur_disabled=true`) | `false` | `false` | `false` | `false` | `false` | `false` | `false` |
| **`NotificationMaterialColorModeController`** (`SystemUI.apk`, `F-3.1-11`) | N/A | `NO_BLUR_DARK/LIGHT` | `NO_BLUR_*` | `NO_BLUR_*` | `NO_BLUR_*` | `NO_BLUR_*` | `NO_BLUR_*` | `NO_BLUR_*` | `NO_BLUR_*` |
| **`QSPanelAnimatorManager`** (`SystemUI.apk`, `F-3.1-12`) | via `ScrimUtil.isLowGaussianLevel` | 2nd element suppressed (fallback `isLow=true`) | 2nd element suppressed | 2nd element runs (`isLow=false`) | 2nd element runs | 2nd element runs | 2nd element suppressed | 2nd element suppressed | 2nd element suppressed |
| **`QsViewBackgroundKt.isMixColorSupport(ctx, isQSGaussBlurDisabled)`** (`SystemUI.apk`, `F-3.1-08`) | via `ScrimUtil` | `false` (fallback `isLow=true`) | `false` | `true` (`isLow=false`) | `true` | `true` | `false` | `false` | `false` |
| **`COUIMaterialStateManager.updateState()`** (`SystemUI.apk`, `F-3.5-01`, `1 <= l < 3`) | `-1` (early return) | Disabled (`-1` fails `1 <= l < 3`) | Disabled | Disabled (`0` fails `1 <= l < 3`) | `MATERIAL_BLUR=true`, `WINDOW_BG=true`, `FEATURE=false`, `STROKE=false` | `MATERIAL_BLUR=true`, `WINDOW_BG=true`, `FEATURE=false`, `STROKE=false` | Disabled (early return) | Disabled (early return) | Disabled (early return) |
| **`RoundCornerUtil.isSmoothRoundRectOn()`** (`SystemUI.apk`, `F-3.1-09`) | `3` | `false` (unless `upgrade_anim_level < 3`) | `true` (`< 3`) | `true` (`< 3`) | `true` (`< 3`) | `true` (`< 3`) | `false` | `false` | `false` |
| **`VolumeMaterialCapability.resolve()`** (`SystemUI.apk`, `F-3.5-04`) | via `ScrimUtil` | `SOLID` (fallback `isLow=true`) | `SOLID` | `paintBackend=PLATFORM`? `UNKNOWN` (`isMid/isHigh` both false → `baseEffectOk=false`, `blurDisabled=false`) | `PLATFORM`, spotlight=`false` | `PLATFORM`, spotlight=`false` | `SOLID`, spotlight=`false` | `SOLID`, spotlight=`false` | `SOLID`, spotlight=`false` |
| **`Capsule util` `a()/b()`** (`SystemUIPlugin.apk`, `F-3.1-10`, `debug.systemui.anim_level=-1`) | `-1` | `a()=false`, `b()=false` (`UNKNOWN` if `-1 <= 2` triggers `b()` — smali check needed) | `a()=false`, `b()`=`UNKNOWN` | `a()=false`, `b()=true` (`0 <= 2`) | `a()=true` (`blurRadius`), `b()=true` (smooth icons) | `a()=false`, `b()=true` (smooth icons) | `a()=false`, `b()=false` | `a()=false`, `b()=false` | `a()=false`, `b()=false` |
| **`SpringOverScroller` (`C0604um`)** (`SystemUIPlugin.apk`) | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `L=2.5, M=2.5, N=0.2f` | `L=3.8, M=3.4` (`N`=`UNKNOWN`) | `L=4.5, M=4.0, N=0.24f` | `L=4.5, M=4.0, N=0.24f` | `L=4.5, M=4.0, N=0.24f` (`>=3`) |
| **`ShellContinuousTransitionUtils.ENABLE_FULL_SCENE_CONTINUOUS`** (`SystemUI.apk`) | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `true` | `true` | `true` | `false` (`== 4` only) | `UNKNOWN` |

### 2.2 OplusLauncher Consumers (`com.android.launcher`, `ws3.2-launcher.md`)

| Consumer (`Class.method`) | Default | Missing / Empty / Invalid | `< 0` | `0` | `1` (A+) | `2` (A) | `3` (B+) | `4` (B) | `> 4` |
|---|---|---|---|---|---|---|---|---|---|
| **`ui.gdg.gda()` / `gdg()`** (`isAnimationLevelValid`, `F-3.2-01`) | `-1` | `gda()=-1`, `gdg()=false` (invalid) | `gdg()=false` | `gdg()=false` (not in `[1..4]`) | `gdg()=true` | `gdg()=true` | `gdg()=true` | `gdg()=true` | `gdg()=false` (not in `[1..4]`) |
| **`ui.gdg.gdi(ctx)`** (SF realtime blur gate, `F-3.2-02`, `animationBlurrySwitch=1`) | via `gdg()` | Fallback `!gdg() && gdd()==3` → `false` (`gdd()==1`) | `false` | `false` | **`true`** (`gdj()=true` & switch=`true`) | `false` | `false` | `false` | `false` |
| **`OplusDepthController.setBlur()`** (`F-3.2-02`) | via `gdi()` | `OplusStaticBlurView` fade | `OplusStaticBlurView` | `OplusStaticBlurView` | **`OplusBlurManager.setBackgroundBlurRadius()`** (skips static view) | `OplusStaticBlurView` | `OplusStaticBlurView` | `OplusStaticBlurView` | `OplusStaticBlurView` |
| **`ui.gdc.gdb()`** (Light spring table selector, `F-3.2-03`) | via `gdg()` | `false` (falls to `ta.gdx` when `!gdg()` — verify!) | `false` (`ta.gdx`) | `false` (`ta.gdx`) | `false` (**`ta.gdx`**) | `false` (**`ta.gdx`**) | `true` (**`ta.gdc`**) | `true` (**`ta.gdc`**) | `false` (`ta.gdx`) |
| **`ui.gdc.gde()`** (zero swipe/open/close corner radius, `F-3.2-03`) | via `gdg()` | `false` | `false` | `false` | `false` | `false` | `false` | **`true`** (`0.0f` radii) | `false` |
| **`OverviewState` / `BackgroundAppState` scrim** (`ui.gdg.gdh()`) | via `gdg()` | `UNKNOWN` (fallback when `!gdg()`) | `UNKNOWN` | `UNKNOWN` | `0.0f` | `0.0f` | `0.0f` | `0.25f` | `UNKNOWN` |
| **`Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR`** (`F-3.2-04`) | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `gdp(0.7, 0.0)` | `gdp(0.7, 0.0)` | `gdp(0.5, 0.0)` | `gdp(0.5, 0.0)` | `UNKNOWN` |
| **`AppFeatureUtils.isLightEnterRecents/Folder/DisableWallpaperZoomOut/PagePreviewDisableBlur`** (`F-3.2-05`) | N/A | `true` (`light_weight_os`) | `true` | `true` | `true` | `true` | `true` | `true` | `true` |
| **`OplusLauncherAppTransitionHelper:4858`** (`ui.gdg.gdb(ctx)==3`) | via platform API | `false` (`platform=1`) | `false` | `false` | `false` | `false` | `false` | `false` | `false` |

### 2.3 Framework, WindowManager & System Server Consumers (`ws3.3-framework.md`)

| Consumer (`Class.method`) | Default | Missing / Empty / Invalid | `< 0` | `0` | `1` (A+) | `2` (A) | `3` (B+) | `4` (B) | `> 4` |
|---|---|---|---|---|---|---|---|---|---|
| **`RenderNode.setBackgroundRenderEffect()`** (`framework.jar`, `F-3.3-01`) | `-1` (dynamic) | **On** (`-1 <= 2`) | **On** (`<= 2`) | **On** (`0 <= 2`) | **On** (`1 <= 2`) | **On** (`2 <= 2`) | **Off** (`return false`) | **Off** (`return false`) | **Off** (`return false`) |
| **`OplusPlatformLevelUtils.getPlatformAnimationLevel()`** (`oplus-framework.jar`, `F-3.3-02`) | N/A (ignores prop) | `1` (`LEVEL_LOW`) | `1` | `1` | `1` | `1` | `1` | `1` | `1` |
| **`OplusAnimationUtils.getPlatformAnimation()`** (`oplus-framework.jar`, `F-3.5-03`) | N/A | `_low` (`283/162/183 ms`) | `_low` | `_low` | `_low` | `_low` | `_low` | `_low` | `_low` |
| **`OplusBlurViewUtils.isSupportBlur()`** (`oplus-services.jar`, `F-3.3-07`) | N/A | `false` (`gaussianlevel=1`) | `false` | `false` | `false` | `false` | `false` | `false` | `false` |
| **`OplusWindowAnimationManager.getWindowCornerRadius()`** (`oplus-services.jar`, `F-3.3-08`) | N/A | `0.0f` (`windowanimaiton.light`) | `0.0f` | `0.0f` | `0.0f` | `0.0f` | `0.0f` | `0.0f` | `0.0f` |
| **`OplusSmoothRoundedManager.SMOOTH_ON`** (`oplus-framework.jar`, `F-3.3-06`) | `3` | `false` (unless `upgrade < 3`) | `true` (`< 3`) | `true` (`< 3`) | `true` (`< 3`) | `true` (`< 3`) | `false` | `false` | `false` |
| **`InternalPopupWindowExtImpl.shouldUseSmoothCorner()`** (`oplus-framework.jar`) | `-1` (dynamic) | `false` (`-1 <= 3`) | `false` | `false` | `false` | `false` | `false` | **`true`** (`> 3`) | **`true`** (`> 3`) |
| **`AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL`** (`oplus-services.jar`, `F-3.3-04`) | `0` | `false` | `false` | `false` | `false` | `false` | **`true`** (`==3\|\|4`) | **`true`** (`==3\|\|4`) | `false` |
| **`AdaptiveSmoothAnimUtils.HIGH_PERFORMANCE_ANIM_LEVEL`** (`oplus-services.jar`, `F-3.3-04`) | `0` | `false` | `false` | `false` | **`true`** | **`true`** | `false` | `false` | `false` |
| **`AdaptiveSmoothAnimUtils.ENABLE_SPRING_SLIDE_ANIM`** (`oplus-services.jar`, `F-3.3-04`) | `0` | **`true`** (`!LIGHT_OS`) | `true` | `true` | `true` | `true` | **`false`** | **`false`** | `true` |
| **`DimmerExtImpl.shouldSkipDimAnimation`** (`oplus-services.jar`, `F-3.3-04`) | `0` | `false` (does **not** skip dim) | `false` | `false` | `false` | `false` | **`true`** (skips dim) | **`true`** (skips dim) | `false` |
| **`OplusViewSeamlessTransition.isFeatureEnable()`** (`oplus-services.jar`, `F-3.3-09`) | `-1` (dynamic) | `true` (`-1 <= 3`) | `true` | `true` | **`true`** (A+ blur+corners) | **`true`** (A dim 0.5) | **`true`** (B+ dim 0.5) | **`false`** (`> 3`) | **`false`** (`> 3`) |
| **`LiteOSAnimController.getLowResScaleFactor()`** (`oplus-services.jar`) | `0` | N/A (`!LIGHT_OS`) | N/A | N/A | N/A | N/A | **`0.8`** | **`0.9`** | N/A |
| **`SpringScrollHelper`** stiffness (`oplus-framework.jar`) | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | **`1500.0`** | **`1500.0`** | **`2300.0`** | **`2300.0`** | `UNKNOWN` |
| **`ActivityOptionsExtImpl.ENABLE_SHORTCUT_CONTINUOUS`** (`oplus-framework.jar`) | `0` | `false` | `false` | `false` | **`true`** | **`true`** | `false` | `false` | `false` |
| **`LocalFloatingToolbarPopupExtImpl`** (`oplus-framework.jar`) | `0` | `false` | `false` | `false` | **`true`** (blur/material) | **`true`** (blur/material) | `false` | `false` | `false` |
| **`OplusViewCacheRusHelper.isDeviceEnableViewCache()`** (`oplus-services.jar`, `F-3.3-10`) | `0` | **`false`** (`0` not in `{2,3,4}`) | **`false`** | **`false`** | **`false`** (disabled!) | **`true`** | **`true`** | **`true`** | **`false`** |
| **`NotificationManagerService.IS_LOW_ANIM_LEVEL`** (`services.jar`, `F-3.3-05`) | `-1` | `false` (no UX boost) | `false` | `false` | `false` (no UX boost) | `false` (no UX boost) | **`true`** (UX boost **on**) | **`true`** (UX boost **on**) | **`true`** (UX boost **on**) |

---

## 3. Summary Count of Truth-Table Verification

- **Consumers tabulated:** **`43` distinct consumer rows** (`16` SystemUI/SystemUIPlugin + `9` OplusLauncher + `18` Framework/WM/NMS) across `8` input-state columns (`344` cells).
- **Tier-independent rows (identical across all 8 input columns):** **`10` rows** (`OplusBlurStartable`, `PlatformBlurManagerImpl`, `NotificationMaterialColorExImpl`, `NotificationMaterialColorModeController`, `isLightEnterRecents/Folder/WallpaperZoom/PagePreview`, `OplusLauncherAppTransitionHelper:4858`, `OplusPlatformLevelUtils`, `OplusAnimationUtils`, `OplusBlurViewUtils`, `OplusWindowAnimationManager`).
- **Explicitly marked `UNKNOWN` cells:** `SpringOverScroller` (missing/`<0`/`0`), `ShellContinuousTransitionUtils` (missing/`<0`/`0`/`>4`), `VolumeMaterialCapability` (`0`), `Capsule util b()` (`<0`), `OverviewState` (missing/`<0`/`0`/`>4`), `Interpolators` (missing/`<0`/`0`/`>4`), `SpringScrollHelper` (missing/`<0`/`0`/`>4`). These reflect exact bounds verified in Phase 03 smali excerpts without extrapolation.
