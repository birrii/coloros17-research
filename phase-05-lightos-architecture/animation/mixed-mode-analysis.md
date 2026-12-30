# Invalid & Mixed-Mode Configuration Analysis

**Target Environment:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`  
**Phase:** 05.1 — LightOS Architecture & Capability Classification (read-only analysis)  
**Evidence Base:** `root-cause-report.md`, `ws3.6-reconciliation.md`, `dependency-graph.md`, `phase-04-runtime/findings.md` (`F-4.01`, `F-4.02`).

> [!IMPORTANT]
> **Visual inconsistency ≠ frame-time degradation.** Every mixed-mode defect below is caused by **independent boolean/numeric gates evaluating to incompatible policies in the same frame**. Each defect can occur even when every single frame hits its 120 Hz / 8.33 ms deadline with zero GPU starvation.

---

## 1. Visual Inconsistency vs Frame-Time / Performance Side Effects

| Dimension | Category | Mechanism on `RMX3943` at `anim_level = 1` | Requires GPU Bottleneck? |
|---|---|---|---|
| **Transparent surfaces without backdrop** | Visual inconsistency | `MaterialColorManager` zeroes fills while `gauss_blur_disabled=true` skips `Blur.initBlur` & forces `BlurTypeNon`, and `com.oplus.blur` is absent from PackageManager (`F-4.02`) | **No** |
| **Flagship springs on `_low` transitions** | Visual / motion inconsistency | Launcher picks `ta.gdx` (`160/250, d=0.84`), WM stays `_low` (`283/162/183 ms`, linear exit, fade) | **No** |
| **Smooth app corners + square window corners** | Visual inconsistency | `OplusSmoothRoundedManager.SMOOTH_ON=true` vs `OplusWindowAnimationManager=0.0f` | **No** |
| **Dynamic blur requests vs disabled backend** | Visual inconsistency (+ wasted IPC) | `ui.gdg.gdi()=true` calls `setBackgroundBlurRadius` while `OplusBlurViewUtils.isSupportBlur()=false` and `SurfaceFlinger` shows `160/160 layers = 0` (`F-4.02`) | **No** (minor wakeup overhead: `BlurUtils::setPersistentEarlyWakeup`) |
| **Base material blur without texture lighting** | Visual inconsistency | `MATERIAL_BLUR_ENABLE=true` vs `MATERIAL_FEATURE_ENABLE=false` (`texture_effect.Enable` undeclared) & `stroke_enable=0` | **No** |
| **ViewCache disabled (`anim_level = 1` only)** | **Performance / memory / frame-time** | `OplusViewCacheRusHelper` enables ViewCache only for `{2, 3, 4}`; level `1` loses cached views | Affects CPU/allocation |
| **Notification UX thread boost dropped** | **Scheduling / latency** | `NotificationManagerService.IS_LOW_ANIM_LEVEL` (`>= 3`) drops `OplusUIFirstManager.setBinderThreadUxFlag(-1, 1)` at levels `1`/`2` | Affects binder latency |
| **Starting surface dim not skipped** | Startup / visual | `DimmerExtImpl.shouldSkipDimAnimation` stops skipping dim when `LIGHT_OS_ANIM_LEVEL=false` | Minor compositor work |
| **HWUI `RenderNode` backdrop unlocked** | **Rendering workload** | `RenderNode.setBackgroundRenderEffect` executes shader/backdrop passes at `<= 2` (rejected at `>= 3`) | Real GPU/BW workload |

---

## 2. Detailed Dissection of Spec §13 Mixed-Mode Scenarios

### Scenario M1 — Transparent Material With Unavailable Blur
- **Required Conditions:** `persist.sys.oplus.anim_level ∈ {1, 2}` (or `3` when `!isKeyguardMaterialColorState()`) **AND** (`com.android.systemui.gauss_blur_disabled = true` **OR** `com.oplus.blur` absent).
- **Triggering Identifiers:** `persist.sys.oplus.anim_level`, `com.android.systemui.gauss_blur_disabled`, `/my_stock/etc/config/app_v2.xml` (`<disable pkg="com.oplus.blur" memory="4,6,8"/>`).
- **Responsible Consumers:** `MaterialColorManager.access$shouldSetTransparentColors()`, `ScrimControllerExImp.refreshBehindDrawable()`, `OplusBlurStartable.start()`, `PlatformBlurManagerImpl.updatePlatformBlurState()`, `ViewBlurManager.decideBlurType()`, `BlurDrawableManager.init()`.
- **Expected Visual Behavior:** Notification cards, capsules, and buttons drawn with fill color `0` (transparent) expecting a blurred backdrop; `ScrimControllerExImp` releases `WallpaperBlurDrawable` and attaches `AutoBlurDrawable`, which `adjudgeScrimBehindBlurType()` immediately forces to `BlurTypeNon`.
- **Previously Observed Behavior:** Washed-out / transparent notification & shade surfaces without blur at `anim_level = 1`; stable at `3`/`4` where `WallpaperBlurDrawable` (or opaque default at `4`) provides a backdrop (`root-cause-report.md` §1, `F-4.02`).
- **Fallback Behavior:** `BlurTypeNon` and `NO_BLUR_DARK/LIGHT` (`NotificationMaterialColorExImpl.isSupported()==false`).
- **Missing Dependencies:** Initialized `Blur` engine (`Blur.initBlur`), installed priv-app `com.oplus.blur` (`BlurService.apk`), live `SurfaceFlinger` background blur layers (`160/160 = 0` at runtime).
- **Confidence Level:** **VERIFIED** (every gate smali-verified; runtime absence of `com.oplus.blur` and zero SF blur layers confirmed in `F-4.02`).
- **Alternative Explanations:** None required for the transparency itself; note that even removing `gauss_blur_disabled` fails at `ServiceConnector.bindService()` because `com.oplus.blur` is excluded by `app_v2.xml`.

### Scenario M2 — High-Quality Launcher Springs With Lightweight Window Transitions
- **Required Conditions:** `persist.sys.oplus.anim_level ∈ {1, 2}` **AND** (`ro.oplus.lightos = true`, `ro.oplus.animationlevel` unset).
- **Triggering Identifiers:** `persist.sys.oplus.anim_level`, `ro.oplus.lightos`, `ro.oplus.animationlevel`, `oplus.software.adaptive_smooth_animation`.
- **Responsible Consumers:** `CustomRectFSpringAnim.gdw()` (`ta.gdx`) & `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR` (`gdp(0.7, 0.0)`) vs `OplusAnimationUtils.getPlatformAnimation()` (`_low` resource remap).
- **Expected Visual Behavior:** App-to-home/launch uses soft underdamped `ta.gdx` springs (`160/250, d=0.84`, alpha delay `110–140 ms`), while in-app activity transitions jump into short-travel `283/162/183 ms` (`25%`/`6.5%` travel) animations with **`linear` exit** and **alpha fade**.
- **Previously Observed Behavior:** Mismatched motion vocabulary / jarring feel between Launcher and intra-app activity transitions (`root-cause-report.md` §1.4).
- **Fallback Behavior:** Permanently `_low` inside `OplusAnimationUtils`; cannot be changed via `persist.sys.oplus.anim_level`.
- **Missing Dependencies:** `OplusPlatformLevelUtils.getPlatformAnimationLevel() >= 2` (currently pinned to `1` by `ro.oplus.lightos=true`).
- **Confidence Level:** **VERIFIED**.
- **Alternative Explanations:** Frame drops could amplify perceived jarring, but the duration/travel/damping mismatch exists identically at 120 fps.

### Scenario M3 — Smooth Application Corners With Square Window Geometry
- **Required Conditions:** `persist.sys.oplus.anim_level ∈ {1, 2}` (or `upgrade_anim_level < 3`) **AND** `oplus.software.windowanimaiton.light = true`.
- **Triggering Identifiers:** `persist.sys.oplus.anim_level`, `persist.sys.oplus.upgrade_anim_level`, `persist.sys.oplus.default_smooth_weight`, `oplus.software.windowanimaiton.light`.
- **Responsible Consumers:** `OplusSmoothRoundedManager.SMOOTH_ON` / `RoundCornerUtil.isSmoothRoundRectOn()` (`true`) vs `OplusWindowAnimationManager.getWindowCornerRadius()` (`0.0f`) & `TransitionAnimationExtImpl` vs `InternalPopupWindowExtImpl.shouldUseSmoothCorner()` (`false` until `> 3`).
- **Expected Visual Behavior:** App cards and UI widgets draw G2 smooth rounded corners; window transition/rotation frames snap to square `0.0f` corners; popups do not enable smooth corners.
- **Previously Observed Behavior:** Inconsistent corner rounding during app launch/close/rotation (`root-cause-report.md` §1.6).
- **Fallback Behavior:** Window animations omit `oplus_rounded_corners_anim_*`.
- **Missing Dependencies:** Absence of `oplus.software.windowanimaiton.light` (read-only partition feature).
- **Confidence Level:** **VERIFIED**.
- **Alternative Explanations:** None identified.

### Scenario M4 — Dynamic Blur Requests With Static-Only / Disabled Rendering Behavior
- **Required Conditions:** `persist.sys.oplus.anim_level = 1` **AND** `Settings.System.animationBlurrySwitch = 1` **AND** (`ro.oplus.gaussianlevel = 1` **OR** `gauss_blur_disabled = true`).
- **Triggering Identifiers:** `persist.sys.oplus.anim_level`, `Settings.System.animationBlurrySwitch`, `ro.oplus.gaussianlevel`.
- **Responsible Consumers:** Launcher `ui.gdg.gdi()` (`true`) & `OplusDepthController.setBlur()` (calls `OplusBlurManager.setBackgroundBlurRadius`, skips `OplusStaticBlurView`) vs Framework `OplusBlurViewUtils.isSupportBlur()` (`false`).
- **Expected Visual Behavior:** Launcher stops fading in the static blur fallback view and submits live SF blur radius requests (`0..180`); framework client gate denies blur support.
- **Previously Observed Behavior:** Missing background blur during gestures/app transitions; runtime `SurfaceFlinger` dump records `160/160` layers with `backgroundBlurRadius=0` while SystemUI still emits `BlurUtils::setPersistentEarlyWakeup` (`F-4.02`).
- **Fallback Behavior:** None inside `OplusDepthController.setBlur()` once `ui.gdg.gdi()` returns `true` (`mStaticBlurView.setAlpha` is skipped).
- **Missing Dependencies:** `OplusBlurViewUtils.getGaussianLevelSupport() == true` (`ro.oplus.gaussianlevel != 1`) and working blur engine.
- **Confidence Level:** **VERIFIED** (gates); **STRONG EVIDENCE** (direct cause of missing gesture blur).
- **Alternative Explanations:** SurfaceFlinger itself has `ro.surface_flinger.supports_background_blur=1`; final confirmation of whether `OplusBlurManager.setBackgroundBlurRadius` is silently dropped client-side vs compositor-side remains a targeted runtime check (`root-cause-report.md` §11.5).

### Scenario M5 — Material Lighting Enabled Without Required Drawing / Texture Support
- **Required Conditions:** `persist.sys.oplus.anim_level ∈ {1, 2}` **AND** `system_material_blur_enable = 1` **AND** `com.oplus.appcompat.texture_effect.Enable` undeclared (`false`) **AND** `system_material_stroke_enable = 0`.
- **Triggering Identifiers:** `persist.sys.oplus.anim_level`, `Settings.System.system_material_blur_enable`, `Settings.System.system_material_stroke_enable`, `com.oplus.appcompat.texture_effect.Enable`.
- **Responsible Consumers:** `COUIMaterialStateManager` (`SystemUI`, `UXDesign`, `ColorfulEngine`, `OplusLauncher`), `VolumeMaterialCapability`, `OplusQsBaseMediaPanelView`, `OplusMediaViewPagerAdapter`.
- **Expected Visual Behavior:** Base COUI blur flags turn `true` (`MATERIAL_BLUR_ENABLE`, `WINDOW_BACKGROUND_BLUR_ENABLE`), while decorative texture flags (`MATERIAL_FEATURE_ENABLE`, spotlight flag `4`, caustic shadow flag `8`, stroke) remain **`false`**.
- **Previously Observed Behavior:** Half-rendered Control Center / Volume panel materials missing lighting, stroke, and shadow accents (`root-cause-report.md` §1.3, `R3`).
- **Fallback Behavior:** Consumers relying solely on `MATERIAL_BLUR_ENABLE` alter rendering; consumers checking `MATERIAL_FEATURE_ENABLE` stay flat/unlit.
- **Missing Dependencies:** Declared `com.oplus.appcompat.texture_effect.Enable = boolean:true` and `system_material_stroke_enable = 1`.
- **Confidence Level:** **VERIFIED**.
- **Alternative Explanations:** None identified (`R3` proved the COUI predicate is split, not a conjunction).

### Scenario M6 — High-Quality Animation Selection With Lightweight Resources
- **Required Conditions:** `persist.sys.oplus.anim_level ∈ {1, 2}` **AND** (`com.android.launcher.light_weight_os = true` **OR** `com.oplus.wallpapers.wallpaper_blur = int:0`).
- **Triggering Identifiers:** `persist.sys.oplus.anim_level`, `com.android.launcher.light_weight_os`, `com.oplus.wallpapers.wallpaper_blur`.
- **Responsible Consumers:** `AppFeatureUtils.isLightEnterRecentsAnimation()`, `isLightFolderAnimation()`, `isDisableWallPaperZoomOut()`, `isPagePreviewDisableBlur()`, `OplusQuickstepAtomicAnimationFactoryImpl`.
- **Expected Visual Behavior:** Flagship spring physics (`ta.gdx`) and `gdp(0.7, 0.0)` interpolator run on top of **250 ms LightOS Recents**, light folder animations, **no wallpaper zoom-out**, and **no page-preview blur**.
- **Previously Observed Behavior:** Inconsistent animation quality where some transitions feel elastic/flagship while Recents/folders/wallpaper stay rigid/light (`ws3.2-launcher.md` §2.2).
- **Fallback Behavior:** Locked to lightweight paths regardless of `anim_level`.
- **Missing Dependencies:** Absence of `com.android.launcher.light_weight_os` and non-zero `wallpaper_blur`.
- **Confidence Level:** **VERIFIED**.
- **Alternative Explanations:** None identified.

### Scenario M7 — Cross-Process Cache Divergence
- **Required Conditions:** Runtime change to `persist.sys.oplus.anim_level`, `debug.systemui.gaussblur_level`, `debug.systemui.anim_level`, or `Settings.System.animationBlurrySwitch` without restarting all caching processes (or differing boot-time observation order).
- **Triggering Identifiers:** All tier properties read in `<clinit>` vs dynamically.
- **Responsible Consumers:**
  - **Dynamic readers (reflect changes immediately):** `RenderNode.setBackgroundRenderEffect`, `OplusViewSeamlessTransition.isFeatureEnable`, `InternalPopupWindowExtImpl.shouldUseSmoothCorner`, `ViewSeamlessSpringConfigFactory`.
  - **Static `<clinit>` readers (frozen until process restart):** `ScrimUtil`, `OplusPlatformLevelUtils`, `AdaptiveSmoothAnimUtils`, `NotificationManagerService`, `OplusSmoothRoundedManager`, `OplusViewCacheRusHelper`, `ActivityOptionsExtImpl`, `SpringScrollHelper`, `Launcher ui.gdg`, `QSPanelAnimatorManager`.
- **Expected Visual Behavior:** After a live property flip, dynamic framework calls (e.g., HWUI `RenderNode` backdrop blur or seamless transition config) immediately switch tier while `system_server` (`AdaptiveSmoothAnimUtils`, `NMS`), `SystemUI` (`ScrimUtil`), and `OplusLauncher` (`ui.gdg`) remain on the **old** boot-time value until killed/restarted.
- **Fallback Behavior:** Stale cached integer/boolean persists for the lifetime of the process; `system_server` caches (`AdaptiveSmoothAnimUtils`, `OplusViewCacheRusHelper`, `NMS`) require a **full reboot / soft reboot**.
- **Missing Dependencies:** No cross-process property-change invalidation listener exists for any of these `<clinit>` caches.
- **Confidence Level:** **VERIFIED** (cache timing verified in bytecode); **INFERRED** (specific boot-order race for `OplusBlurProperties.mSysAnimBlurSwitchEnable` between SystemUI and Launcher remains `UNKNOWN` — `root-cause-report.md` §10.5).
- **Alternative Explanations:** None needed.

---

## 3. Why Tiers `3` and `4` Appear Coherent

| Tier | SystemUI Backdrop | Material Transparency | Launcher Springs | WM Transitions | ViewCache | NMS UX Boost | Overall Coherence |
|---|---|---|---|---|---|---|---|
| **`1` (A+)** | **Missing** (`BlurTypeNon`) | Transparent `0` | `ta.gdx` (flagship) | `_low` (light) | **OFF** | **OFF** | **Mixed-mode (broken)** |
| **`2` (A)** | **Missing** (`BlurTypeNon`) | Transparent `0` | `ta.gdx` (flagship) | `_low` (light) | ON | **OFF** | **Mixed-mode (partial)** |
| **`3` (B+)** | `WallpaperBlurDrawable` | Transparent w/ wallpaper tint | `ta.gdc` (light) | `_low` (light) | ON | ON | **Coherent (live baseline)** |
| **`4` (B)** | `WallpaperBlurDrawable` | Opaque default | `ta.gdc` (light) | `_low` (light) | ON | ON | **Coherent (stock `build.prop`)** |
