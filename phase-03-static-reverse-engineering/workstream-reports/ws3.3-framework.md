# Workstream 3.3 — Framework and System Services Static Analysis

**Target Device:** realme 14x 5G (`RMX3943` / `RE6092`, `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 / API 37, `GDPR_realme-Light`)
**Workstream Scope:** `framework.jar`, `services.jar`, `oplus-framework.jar`, `oplus-services.jar`, `framework-graphics.jar`, `subsystem-framework.jar`, `mediatek-framework.jar`, `mediatek-services.jar`
**Verification Status:** Complete (`jadx` decompilation + targeted `baksmali` bytecode verification)

---

## 1. Inspected Artifacts & Hashes

| Artifact | SHA-256 | Decompiled Directory | Decompiled Java Files |
|---|---|---|---|
| `dump/framework/framework.jar` | `d07a48a4567bc9b7cf2c4ba6dc7af858fe5444b8f09137530d8cad7599c9d2ad` | `decompiled/d07a48a4567b__framework` | 12,454 |
| `dump/framework/services.jar` | `0bb35032ddc52ce96c0d6623851ba18ecbad450f62e935b1f881fdd1ef0bd116` | `decompiled/0bb35032ddc52ce96c0d6623851ba18ecbad450f62e935b1f881fdd1ef0bd116` -> `0bb35032ddc5__services` | 8,815 |
| `dump/framework/oplus-framework.jar` | `2a28d4afc87b29ec1185334be2f46f16f98a31460b3a3900abf8b9a43b5b6db7` | `decompiled/2a28d4afc87b__oplus-framework` | 3,278 |
| `dump/framework/oplus-services.jar` | `b22f50fa18edba3c3c98731261551aecca432621ea2603365f7ba2a234fb2298` | `decompiled/b22f50fa18ed__oplus-services` | 3,867 |
| `dump/framework/subsystem-framework.jar` | `5f8cda1ab45b33a6580e6c163872ce15df3747aa8e4e2e7472572694c7b2cdaa` | `decompiled/5f8cda1ab45b__subsystem-framework` | 358 |
| `dump/framework/mediatek-framework.jar` | `fcb574926fcb411c8d6adb9e2904709d89d104500110ebafdaa51a9155927212` | `decompiled/fcb574926fcb__mediatek-framework` | 143 |
| `dump/framework/mediatek-services.jar` | `0147173c400868f54ed859160a3e1378ea7c4fb27eeba39be0d9afab09e845f8` | `decompiled/0147173c4008__mediatek-services` | 85 |
| `dump/framework/framework-graphics.jar` | `50e069e9b4871cefa95bfe7dd8866a59f72c0a2a6b38af5e5526f9176a5e25c4` | `decompiled/50e069e9b487__framework-graphics` | 1 (4,073 B empty jar stub) |

---

## 2. Executive Findings in Framework & System Services

1. **Absence of `sys.oplus.*` Consumers Across Framework (`STATICALLY VERIFIED`):**
   Ripgrep searches across all seven decompiled framework trees show **zero** consumers or producers of `sys.oplus.anim_level`, `sys.oplus.blur.level`, `sys.oplus.device_level`, and `sys.oplus.high_end_device`. All active framework/WM/UI tier switches read `persist.sys.oplus.anim_level` or `ro.oplus.*` / `OplusFeatureConfigManager`.
2. **HWUI Backdrop Blur Hard Gate on `persist.sys.oplus.anim_level` (`STATICALLY VERIFIED`):**
   `android.graphics.RenderNode.setBackgroundRenderEffect(RenderEffect)` (dynamically checked on every call in `framework.jar`) explicitly rejects any `persist.sys.oplus.anim_level > 2` and logs `"setBackgroundRenderEffect() is only available for anim_level 1 or 2"`. At `anim_level = 3` or `4`, every view calling `OplusViewBackgroundRenderEffect.setBackgroundRenderEffect(...)` across SystemUI, SystemUIPlugin, COUI (`AppBarBlurHelper`, `COUIMaterialBlurEffect`, `COUISegmentButtonLayout`, `ProgressiveBlurOverlay`), and OplusLauncher (`PopupScrimView`, `WorkSpaceScrimView`, `AllAppsBlurUtils`, `OplusLauncherAllAppsContainerView`) is cleanly short-circuited (`return false`). Switching `persist.sys.oplus.anim_level=1` immediately **unlocks HWUI backdrop `RenderEffect` shaders/blur** in `RenderNode`!
3. **Notification Dispatch UX Boost Inversion (`STATICALLY VERIFIED`):**
   `com.android.server.notification.NotificationManagerService.<clinit>` (`services.jar`) defines `IS_LOW_ANIM_LEVEL = SystemProperties.getInt("persist.sys.oplus.anim_level", -1) >= 3`. Paradoxically, `prepareNotifyPostedLocked` boosts SystemUI's binder thread (`OplusUIFirstManager.getInstance().setBinderThreadUxFlag(-1, 1)`) **only when `IS_LOW_ANIM_LEVEL` is true (levels 3 and 4)**. At `anim_level=1`, notification-to-SystemUI binder dispatch loses this UX thread priority boost.
4. **WindowManager Transition Architecture Split & Level 3 vs Level 4 Divergence (`STATICALLY VERIFIED`):**
   - `AdaptiveSmoothAnimUtils` (`oplus-services.jar`) classifies `S_ANIMATION_LEVEL == 3 || 4` as `LIGHT_OS_ANIM_LEVEL` (driving `LiteOSAnimController`, `LightOSFadeAnimController`, `DimmerExtImpl.shouldSkipDimAnimation`, and `OplusBlurViewUtils.isSupportBlur`) and `S_ANIMATION_LEVEL == 1 || 2` as `HIGH_PERFORMANCE_ANIM_LEVEL` (unlocking `ENABLE_SPRING_SLIDE_ANIM` and `ContinuousTransitionUtils.SUPPORT_HIGH_ANIM_LEVEL_PREVIEW_BOOT`).
   - Crucially, **level 3 and level 4 are NOT identical** in framework code:
     - `OplusViewSeamlessTransition` (`oplus-services.jar`) and `OplusViewSeamlessRemoteManager` / `ViewSeamlessSpringConfigFactory` (`oplus-framework.jar`) remain **enabled** at `anim_level <= 3` (A+ full blur + smooth corners at `1`; B+ back-dim fallback at `3`) and **disabled** only at `anim_level > 3` (`4`).
     - `InternalPopupWindowExtImpl.shouldUseSmoothCorner()` returns `true` **only** when `persist.sys.oplus.anim_level > 3` (`4`).
     - `LiteOSAnimController.getLowResScaleFactor()` distinguishes `3` (`0.8`) vs `4` (`0.9`).
5. **Global Corner Geometry & Overscroller Behavior Shift at Level 1 (`STATICALLY VERIFIED`):**
   - `OplusSmoothRoundedManager.<clinit>` sets `SMOOTH_ON = true` whenever `ANIM_LEVEL < 3 || UPGRADE_ANIM_LEVEL < 3` (provided `DEFAULT_G1_WEIGHT != 2.0f`).
   - `SpringScrollHelper` switches default spring stiffness from `2300.0` (levels `3`/`4`) to `1500.0` (levels `1`/`2`).
   - `OplusViewCacheRusHelper` enables ViewCache only for levels `2`, `3`, `4` — **disabling ViewCache at `anim_level = 1`**.
   - `LocalFloatingToolbarPopupExtImpl` uses elevated backdrop blur/material parameters only when `S_ANIMATION_LEVEL == 1 || 2`.
6. **HWUI/App Views Unlocked vs Platform Level Unchanged (`STATICALLY VERIFIED`):**
   `OplusPlatformLevelUtils` does **not** read `persist.sys.oplus.anim_level` at all! `getPlatformAnimationLevel()` checks `ro.oplus.animationlevel` (`0`), then `IS_LIGHT_OS` (`ro.oplus.lightos = true`) -> returns **`1` (`LEVEL_LOW`)**, regardless of `persist.sys.oplus.anim_level`. Meanwhile `getPlatformGaussianLevel()` checks `ro.oplus.gaussianlevel` (`1`) -> returns **`1`**. Consequently:
   - `OplusAnimationUtils.getPlatformAnimation()` always swaps XML window animations to low-end res IDs (`201982011`–`201982014`) whenever `platformLevel == 1`.
   - `OplusBlurViewUtils.isSupportBlur()` still evaluates `getGaussianLevelSupport() == false` because `getPlatformGaussianLevel() == 1`.
   - Meanwhile, `RenderNode.setBackgroundRenderEffect`, `OplusViewSeamlessTransition`, `AdaptiveSmoothAnimUtils`, `OplusSmoothRoundedManager`, and `ActivityOptionsExtImpl` switch behavior based on `persist.sys.oplus.anim_level`.
7. **ComposeUni Gating (`GlobalUniRenderRUSHelper`, `STATICALLY VERIFIED`):**
   Without `sys_global_uni_render_list.xml` (absent on RMX3943), `GlobalUniRenderRUSHelper` calls `resetOldProp()`, forcing `persist.sys.unirender.composeuni.enable=false`, `sys.unirender.composeuni.boot=0`, and `sys.unirender.com.android.launcher.enable=0`.

---

## 3. Detailed Consumer & Bytecode Verification

### 3.1 `android.graphics.RenderNode.setBackgroundRenderEffect` (`framework.jar`)
- **DEX / File:** `classes2.dex` (`d07a48a4567b__framework/sources/android/graphics/RenderNode.java:748-756`)
- **Smali (`smali/ws3_3/framework/android/graphics/RenderNode.smali:1825-1869`):**
```smali
.method public blacklist setBackgroundRenderEffect(Landroid/graphics/RenderEffect;)Z
    const/4 v0, 0x2
    const-string v1, "persist.sys.oplus.anim_level"
    const/4 v2, -0x1
    invoke-static {v1, v2}, Landroid/os/SystemProperties;->getInt(Ljava/lang/String;I)I
    move-result v1
    const-string v2, "RenderNode_Blur"
    const/4 v3, 0x0
    if-le v1, v0, :cond_24
    ...
    const-string v5, "setBackgroundRenderEffect() is only available for anim_level 1 or 2, but current anim_level is "
    ...
    invoke-static {v2, v4}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;)I
    return v3
```
- **Evaluation mode:** Dynamic (`SystemProperties.getInt` read per call; no `<clinit>` caching).
- **Effect:** `anim_level = 1` or `2` (or default `-1`) executes `nSetBackdropFilterDisableAncestorEffect` + `setBackdropRenderEffect`. `anim_level = 3` or `4` returns `false` and emits error log. Note `OplusViewBackgroundRenderEffect.setBackgroundRenderEffect` only invalidates parent caches / view properties if `renderNode.setBackgroundRenderEffect(...)` returns `true`.
- **Confidence:** **STATICALLY VERIFIED**

### 3.2 `com.oplus.util.OplusPlatformLevelUtils` (`oplus-framework.jar`)
- **DEX / File:** `classes.dex` (`2a28d4afc87b__oplus-framework/sources/com/oplus/util/OplusPlatformLevelUtils.java:28-32, 187-208`)
- **Smali (`smali/ws3_3/oplus-framework/com/oplus/util/OplusPlatformLevelUtils.smali:896-984`):**
  - `<clinit>`:
    - `IS_LIGHT_OS = SystemProperties.getBoolean("ro.oplus.lightos", false)` -> `true` on RMX3943
    - `ANIMATION_LEVEL = SystemProperties.getInt("ro.oplus.animationlevel", 0)` -> `0` on RMX3943
    - `GAUSSIAN_LEVEL = SystemProperties.getInt("ro.oplus.gaussianlevel", 0)` -> `1` on RMX3943
  - `getPlatformAnimationLevel()`:
    - If `ANIMATION_LEVEL` in `[1..3]`, returns `ANIMATION_LEVEL`.
    - Else if `IS_LIGHT_OS` is true (`0x12` jump skipped), returns `1` (`const/4 v2, 0x1`).
    - Else checks `sGpuLevel` (`2` or `3`), fallback `3`.
  - `getPlatformGaussianLevel()`:
    - If `GAUSSIAN_LEVEL` in `[1..3]`, returns `GAUSSIAN_LEVEL` (`1` on RMX3943).
    - Else returns `sGpuLevel` if `!= -1`, fallback `3`.
- **Note:** Scale semantics are **inverted** vs `persist.sys.oplus.anim_level`: here `1 = LEVEL_LOW`, `2 = LEVEL_MIDDLE`, `3 = LEVEL_HIGH`. In `persist.sys.oplus.anim_level`, `1 = High/A+`, `2 = Mid/A`, `3 = LightHigh/B+`, `4 = LightLow`.
- **Confidence:** **STATICALLY VERIFIED**

### 3.3 `com.android.server.wm.AdaptiveSmoothAnimUtils` (`oplus-services.jar`)
- **DEX / File:** `classes.dex` (`b22f50fa18ed__oplus-services/sources/com/android/server/wm/AdaptiveSmoothAnimUtils.java:55-68`)
- **Smali (`smali/ws3_3/oplus-services/com/android/server/wm/AdaptiveSmoothAnimUtils.smali:87-270`):**
  - Cached once at `system_server` boot in `<clinit>`:
    - `S_ANIMATION_LEVEL = SystemProperties.getInt("persist.sys.oplus.anim_level", 0)`
    - `ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION = DEBUG_ADAPTIVE_SMOOTH_ANIM_PROP || OplusFeatureConfigManager.getInstance().hasFeature("oplus.software.adaptive_smooth_animation")`
    - `LIGHT_OS_ANIM_LEVEL = ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION && (S_ANIMATION_LEVEL == 3 || S_ANIMATION_LEVEL == 4)`
    - `LIGHT_OS_ANIM_LEVEL_HIGH = ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION && S_ANIMATION_LEVEL == 3`
    - `LIGHT_OS_ANIM_LEVEL_LOW = ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION && S_ANIMATION_LEVEL == 4`
    - `HIGH_PERFORMANCE_ANIM_LEVEL = ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION && (S_ANIMATION_LEVEL == 1 || S_ANIMATION_LEVEL == 2)`
    - `ENABLE_SPRING_SLIDE_ANIM = SystemProperties.getBoolean("persist.wm.debug.spring_slide_anim", true) && !LIGHT_OS_ANIM_LEVEL`
- **Important downstream effects:**
  - `ContinuousTransitionUtils.SUPPORT_HIGH_ANIM_LEVEL_PREVIEW_BOOT = HIGH_PERFORMANCE_ANIM_LEVEL && persist.wm.debug.high_anim_level_preview_boot(true)`
  - `DimmerExtImpl.shouldSkipDimAnimation` uses `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` to skip dim animations over starting surfaces on LightOS tiers `3`/`4`. At level `1`, `isLightOSWithStartingSurface` becomes `false` (note `Launcher`/WMS starting surface paths also switch when `LIGHT_OS_ANIM_LEVEL` flips `false`).
- **Confidence:** **STATICALLY VERIFIED**

### 3.4 `com.android.server.notification.NotificationManagerService` (`services.jar`)
- **DEX / File:** `classes.dex` (`0bb35032ddc5__services/sources/com/android/server/notification/NotificationManagerService.java:450, 14428`)
- **Smali (`smali/ws3_3/services/com/android/server/notification/NotificationManagerService.smali:1995-2045`):**
```smali
const-string/jumbo v0, "persist.sys.oplus.anim_level"
const/4 v4, -0x1
invoke-static {v0, v4}, Landroid/os/SystemProperties;->getInt(Ljava/lang/String;I)I
move-result v0
if-lt v0, v1, :cond_28   # v1 = 3
move v0, v2
goto :goto_29
```
- **Effect:** `IS_LOW_ANIM_LEVEL` is `true` for `anim_level >= 3`, and `prepareNotifyPostedLocked` boosts SystemUI notification listener IPC with `OplusUIFirstManager.getInstance().setBinderThreadUxFlag(-1, 1)`. When `anim_level = 1`, `IS_LOW_ANIM_LEVEL` becomes `false`, removing that UIFirst UX boost on notification posts.
- **Confidence:** **STATICALLY VERIFIED**

### 3.5 `com.oplus.view.OplusSmoothRoundedManager` (`oplus-framework.jar`)
- **DEX / File:** `classes.dex` (`2a28d4afc87b__oplus-framework/sources/com/oplus/view/OplusSmoothRoundedManager.java:21-28`)
- **Smali (`smali/ws3_3/oplus-framework/com/oplus/view/OplusSmoothRoundedManager.smali:39-99`):**
```smali
    const-string v0, "persist.sys.oplus.anim_level"
    const/4 v1, 0x3
    invoke-static {v0, v1}, Landroid/os/SystemProperties;->getInt(Ljava/lang/String;I)I
    move-result v0
    sput v0, Lcom/oplus/view/OplusSmoothRoundedManager;->ANIM_LEVEL:I
    const-string v0, "persist.sys.oplus.upgrade_anim_level"
    invoke-static {v0, v1}, Landroid/os/SystemProperties;->getInt(Ljava/lang/String;I)I
    move-result v0
    sput v0, Lcom/oplus/view/OplusSmoothRoundedManager;->UPGRADE_ANIM_LEVEL:I
    sget v0, Lcom/oplus/view/OplusSmoothRoundedManager;->ANIM_LEVEL:I
    if-lt v0, v1, :cond_33
    sget v0, Lcom/oplus/view/OplusSmoothRoundedManager;->UPGRADE_ANIM_LEVEL:I
    if-ge v0, v1, :cond_3d
    :cond_33
    sget v0, Lcom/oplus/view/OplusSmoothRoundedManager;->DEFAULT_G1_WEIGHT:F
    const/high16 v1, 0x40000000    # 2.0f
    cmpl-float v0, v0, v1
    if-eqz v0, :cond_3d
    const/4 v0, 0x1
    goto :goto_3e
    :cond_3d
    const/4 v0, 0x0
    :goto_3e
    sput-boolean v0, Lcom/oplus/view/OplusSmoothRoundedManager;->SMOOTH_ON:Z
```
- **Effect:** `isSmoothRadiusOn()` / `isFullSmoothOn()` are `false` when `anim_level` and `upgrade_anim_level` are both `>= 3`, and flip `true` at `anim_level = 1` or `2`. (Separately, `OplusWindowAnimationManager.getWindowCornerRadius()` still returns `0.0f` when `oplus.software.windowanimaiton.light` is present!)
- **Confidence:** **STATICALLY VERIFIED**

### 3.6 `OplusViewSeamlessTransition` & `OplusViewSeamlessRemoteManager` & `ViewSeamlessSpringConfigFactory`
- **Artifacts:** `oplus-services.jar` (`classes3.dex`) & `oplus-framework.jar` (`classes.dex` / `classes2.dex`)
- **Smali (`OplusViewSeamlessTransition.smali:314-327`):**
  Reads `SystemProperties.getInt("persist.sys.oplus.anim_level", -1)` dynamically; if `> 3` -> returns `false` (`4` is disabled).
- **`OplusViewSeamlessRemoteManager.java:89, 283-290`:**
  Caches `ANIM_LEVEL` statically; `isStaticFeatureEnabled()` and `isFeatureEnable()` require `ANIM_LEVEL <= 3`.
- **`ViewSeamlessSpringConfigFactory.java:9-11, 98-111, 157-189`:**
  Reads `persist.sys.oplus.anim_level` dynamically:
  - `1` (`ANIM_LEVEL_A_PLUS`): `createAPlusEffectConfig` — **enables blur (`!shouldDisableAPlusBlur()`)**, mirror scale min, blend color `{0.10980392f, 0.14901961f, 0.20392157f, 0.3f}`, and smooth corners (`weight=2.7f`, `type=1`), with `backActivityDimEnabled=false`.
  - `2` (`ANIM_LEVEL_A`): `createAEffectConfig` — `backActivityDimEnabled=true` (`0.5f`), no A+ blur.
  - `3` (`ANIM_LEVEL_B_PLUS`): `createBPlusEffectConfig` — `backActivityDimEnabled=true` (`0.5f`), no A+ blur.
  - `4` / other: `OplusViewSeamlessTransition` and `OplusViewSeamlessRemoteManager` are skipped altogether.
- **Confidence:** **STATICALLY VERIFIED**

### 3.7 Other Framework & WM Consumers of `persist.sys.oplus.anim_level`

| Class (`JAR`) | Caching | Branch / Effect across `1` vs `2` vs `3` vs `4` |
|---|---|---|
| `ActivityOptionsExtImpl` (`oplus-framework.jar`) | `<clinit>` `S_ANIMATION_LEVEL` | `ENABLE_SHORTCUT_CONTINUOUS = (S_ANIMATION_LEVEL == 1 \|\| 2)` (`smali/ws3_3/oplus-framework/android/app/ActivityOptionsExtImpl.smali:86-107`) |
| `InternalPopupWindowExtImpl` (`oplus-framework.jar`) | Dynamic `shouldUseSmoothCorner()` | `animLevel > 3` -> `true` ONLY at `4`, `false` at `1/2/3` (`smali/.../InternalPopupWindowExtImpl.smali:233-265`) |
| `LocalFloatingToolbarPopupExtImpl` (`oplus-framework.jar`) | `<clinit>` `S_ANIMATION_LEVEL` | `isHighPerformanceLevel()` = `1 \|\| 2` -> enables `ViewRootManager` material `OplusBlurParam` blur (`BLUR_RADIUS`, `GAUSSIAN_*` params) & shadow (`663` lines; `:617-620`) |
| `SpringScrollHelper` (`oplus-framework.jar`) | `<clinit>` `ANIMATION_LEVEL` | `isLowPerformanceLevel()` = `(3 \|\| 4)` -> stiffness `2300.0d`; `1/2` -> stiffness `1500.0d` (`:154-164`) |
| `OplusOverScrollerRUSHelper` (`oplus-services.jar`) | `<clinit>` `sAnimationLevel` | `1` = Highest, `2` = High, `3 \|\| 4` = Low perf RUS params & RT filter `:548` |
| `OplusViewCacheRusHelper` (`oplus-services.jar`) | `<clinit>` `sAnimationLevel` | `isDeviceEnableViewCache()` = `sDebugViewCache && (sAnimationLevel == 2 \|\| 3 \|\| 4)` -> **disabled at `1`** (`:280`) |
| `OplusBlurViewUtils` (`oplus-services.jar`) | `<clinit>` `S_ANIMATION_LEVEL` | `LIGHT_OS_ANIM_LEVEL = ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION && (3 \|\| 4)`. Also checks `OplusPlatformLevelUtils.getPlatformGaussianLevel() != 1` (so still `false` on RMX3943) |
| `GlobalUniRenderRUSHelper` (`oplus-services.jar`) | Dynamic read from `AdaptiveSmoothAnimUtils.S_ANIMATION_LEVEL` | Checks RUS `<item support_anim_level="..."/>` only if `sys_global_uni_render_list.xml` exists; absent on RMX3943 so forces ComposeUni properties to `false`/`0` |

### 3.8 Fixed Feature & Property Gates (`ro.oplus.lightos` / `oplus.software.windowanimaiton.light`) Independent of `persist.sys.oplus.anim_level`
- `OplusWindowAnimationManager` (`oplus-services.jar`): `isLightOS = hasFeature("oplus.software.windowanimaiton.light")`:
  - Forces `getWindowCornerRadius()` = `0.0f` (`:362`)
  - Disables rounded corners on `loadOplusStyleAnimation()` (`:535`: `!isLightOS`) and rotation animations (`:739-740`)
  - Switches screen rotation animations to `getLightScreenRotationAnimations()` (`:648`)
  - Skips screen rotation back-color (`:758`) and `useOplusCustomScreenRotateAnimation()` returns `!isLightOS` (`:896`)
- `TransitionAnimationExtImpl` (`oplus-framework.jar`): `isLightOS = hasFeature("oplus.software.windowanimaiton.light")` disables rounded corners on XML window animations (`oplus_rounded_corners_anim_*`).
- `ActivityRecordExtImpl` (`oplus-services.jar`): uses both `oplus.software.windowanimaiton.light` (`CONTAINER_SYNC_TIMEOUT_MS = 3500L`) and `ro.oplus.lightos`.
- `OplusAnimationUtils.getPlatformAnimation()` (`oplus-framework.jar`): checks `OplusPlatformLevelUtils.getPlatformAnimationLevel() == 1 || oplus.software.windowanimaiton.light`? Actually checks `OplusPlatformLevelUtils.getPlatformAnimationLevel() == 1 || OPLUS_FEATURE_WINDOW_ANIM_LOW_END_CONFIG` (`oplus.software.windowanimaiton.low.end.config`), mapping resource IDs `201981966/69/72/73` -> `201982011/12/13/14`.

---

## 4. Mechanism of `app_feature` and `OplusFeatureConfigManager`
- `OplusFeatureConfigManager` queries `OplusFeatureCache` (backed by binderless shared memory cache `OplusFeaturesCache` for `ReadonlyFeature` and `PropertyInvalidatedCache` IPC to `PackageManagerService` `hasFeatureIPC` for `MemoryFeature`/`PersistFeature`), resolving XML declarations under partition `etc/extension/` and `etc/permissions/`.
- `AppfeatureHelper` (`oplus-framework.jar`) queries content URIs `content://com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider/{app_feature,app_feature_first,app_feature_second}` via `AppFeatureCache`, parsing semicolon/colon-typed `parameters` and JSON `lists`. Exact RMX3943 partition XML inputs and overlay precedence are verified in Workstream 3.5.

---

## 5. Prompt-listed framework/service targets verified in the close-out pass (addendum)

### 5.1 `ro.oplus.fusionlight` — a sensor/display feature, not an animation gate — `STATICALLY VERIFIED`
- Consumers in the acquired set are exclusively sensor/display statistics:
  - `oplus-services` `com.android.server.display.feature.stat.OplusEventTracker` reads `ro.oplus.fusionlight` + `persist.sys.oplus.fusionlight.naruto` to tag display feature events, i.e. FusionLight ambient-light-sensor data.
  - `oplus-services` `com.android.server.sensors.SensorServiceExtImpl.isUsingOplusFusionLightExtImpl()` selects the sensor pipeline when a "wise light" sensor is present (FusionLight = dual light-sensor colour-temperature fusion).
- **No animation, UI, or tier code reads `ro.oplus.fusionlight`.** Its `true` value on RMX3943 has no bearing on the animation artefact. This closes H-adjacent speculation that FusionLight policy changes animation tiers.

### 5.2 `ro.oplus.os_type` / `debug.ro.oplus.os_type` — `light_base` comparisons are **false** on RMX3943 — `STATICALLY VERIFIED`
- SystemUI (`com.oplusos.systemui.common.feature.FeatureOption`, `com.oplus.keyguard.util.FeatureOption`) and `oplus-framework` (`android.os.ZygoteProcessExtImpl`) / `services` (`ComponentResolver`) all compare `ro.oplus.os_type` against the literal **`light_base`** (never `light_low`).
- RMX3943 ships `ro.oplus.os_type = light_low`, so every `== "light_base"` gate is **false**. The light-tier behaviour on this device is therefore carried by `ro.oplus.lightos=true`, `ro.oplus.ltw.ability_level=light` and the app-feature declarations — **not** by the `os_type` string.
- `debug.ro.oplus.os_type` (override channel) is unset on this firmware, so the dynamic-override case never fires.

### 5.3 `ro.oplus.ltw.ability_level=light` — cross-device only — `STATICALLY VERIFIED`
- The sole consumer in the acquired set is `oplus-services` `com.android.server.wm.CrossDeviceService` (`FEATURE_LTW_ABILITY_LEVEL`). It gates cross-device/continuity capability, not animation.

### 5.4 `ro.oplus.4gb_device=false` — memory class, used by two UI paths — `STATICALLY VERIFIED`
- `SystemUI` `ScrimUtil.<clinit>` caches `IS_4GB_DEVICE = SystemProperties.getBoolean("ro.oplus.4gb_device", false)` (false here, so no low-ram branch).
- `oplus-services` `OplusTheiaScreenMonitor` / `TheiaManagerService` use `LOW_RAM_DEVICE` for Theia screen monitoring only.
- Conclusion: the three device-class properties (`fusionlight`, `ltw.ability_level`, `4gb_device`) are readable in code but none of them participates in animation-tier gating.
