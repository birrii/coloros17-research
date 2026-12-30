# Configuration Precedence & Verified Logical Expressions

**Target firmware:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.

All boolean and numeric expressions below are reproduced directly from verified Phase 03 static findings (`research.db:static_findings`, `feature-gate-precedence.md`, `property-consumers.md`) and Phase 04 runtime evidence (`F-4.01..F-4.03`).

---

## 1. Global Precedence Rules

1. **Package installation beats every runtime flag:** `/my_stock/etc/config/app_v2.xml` (`<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>`) excludes `com.oplus.blur` at package-scan time before SystemUI, `AppFeatureProvider`, or any `anim_level` check can run (`F-4.01`, `F-4.02`).
2. **Read-only (`ro.*`) and `oplus.software.*` features outrank `persist.sys.oplus.anim_level`:** `ro.oplus.lightos`, `ro.oplus.gaussianlevel`, and `oplus.software.windowanimaiton.light` are evaluated independently and never yield to tier changes.
3. **`build.prop` duplicate keys are last-wins:** Confirmed on `ro.oplus.fusionlight` (`false,false,true` → `true`) and `debug.renderengine.graphite` (`true:66, false:262` → `false`).
4. **Undeclared AppFeatures resolve to caller default (`false` everywhere):** Crucially, `com.oplus.appcompat.texture_effect.Enable` is undeclared on RMX3943 and defaults to `false` at all 5 verified read sites (`F-3.5-01`).
5. **AppFeature single-partition clarity:** Critical gates are declared once per key (`my_product` for SystemUI, `my_stock` for Launcher, `my_product` for `oplus-feature.xml`). `oplus.software.adaptive_smooth_animation` appears in both `my_product` and `my_stock` with identical value `true`.

---

## 2. Normalized Verified Expressions per Subsystem

### A. Platform Animation Level (`OplusPlatformLevelUtils.getPlatformAnimationLevel`, `F-3.3-02`)
```text
roAnimLevel = SystemProperties.getInt("ro.oplus.animationlevel", 0)   // 0 on RMX3943
isLightOs   = SystemProperties.getBoolean("ro.oplus.lightos", false)  // true on RMX3943

platformAnimationLevel =
    if (roAnimLevel in 1..3) then roAnimLevel
    else if (isLightOs) then 1          // LEVEL_LOW (permanent on RMX3943)
    else UNKNOWN_FALLBACK
```
*Note numeric inversion:* `platformAnimationLevel == 1` means **LOW**, whereas `persist.sys.oplus.anim_level == 1` means **HIGN_END**.

### B. Framework Window Transitions (`OplusAnimationUtils.getPlatformAnimation`, `F-3.5-03`)
```text
useLowTransitionRes = (getPlatformAnimationLevel() == 1)
// Always TRUE on RMX3943 -> maps 201981966/69/72/73 to 201982011..201982014 (*_low)
```

### C. Framework Window Corner Radius (`OplusWindowAnimationManager.getWindowCornerRadius`, `F-3.3-08`)
```text
isLightOS = OplusFeatureConfigManager.hasFeature("oplus.software.windowanimaiton.light")
// Always TRUE on RMX3943 -> returns 0.0f regardless of persist.sys.oplus.anim_level
```

### D. Framework Blur Support (`OplusBlurViewUtils.isSupportBlur`, `F-3.3-07`)
```text
getGaussianLevelSupport = (OplusPlatformLevelUtils.getPlatformGaussianLevel() != 1)
// ro.oplus.gaussianlevel == 1 -> ALWAYS FALSE on RMX3943

isSupportBlur =
    getGaussianSupport()
    AND getGaussianLevelSupport(ctx)
    AND NOT LIGHT_OS_ANIM_LEVEL
// Evaluates to FALSE at every anim_level (1, 2, 3, 4) on RMX3943
```

### E. SystemUI `ScrimUtil` Effective Level (`ScrimUtil.<clinit>`, `F-3.1-01/02`)
```text
debugLevel = SystemProperties.getInt("debug.systemui.gaussblur_level", -1)
animLevel  = SystemProperties.getInt("persist.sys.oplus.anim_level", -1)

effectiveLevel =
    if (debugLevel != -1) then debugLevel
    else if (animLevel != -1) then animLevel
    else platformGaussianLevel

isLowGaussianLevel = (effectiveLevel >= 3)   // true for 3 and 4
isBPAnimLevel      = (effectiveLevel == 3)
isBAnimLevel       = (effectiveLevel == 4)
```

### F. SystemUI Blur Service Start (`OplusBlurStartable.start`, `F-3.1-05`, `F-4.02`)
```text
skipBlurInit =
    GaussBlurUtils.isGaussBlurDisabled()
    OR (isLowGaussianLevel AND NOT isLightOsGaussianLevel)
// On stock RMX3943: gauss_blur_disabled row _id=50 exists -> skipBlurInit = TRUE
// If row deleted: gate opens, Blur.initBlur() runs, then bindService(com.oplus.blur) FAILS (not installed)
```

### G. SystemUI Notification Material Color (`NotificationMaterialColorExImpl.isSupported`, `F-3.1-11`)
```text
isSupported =
    NOT GaussBlurUtils.isGaussBlurDisabled()
    AND NOT ScrimControllerEx.isThirdTheme
    AND ScrimUtil.isMiddleOrHighAnimLevel(ctx)
// Pinned FALSE on RMX3943 -> NO_BLUR_DARK / NO_BLUR_LIGHT at all tiers
```

### H. SystemUI Transparent Colors (`MaterialColorManager.access$shouldSetTransparentColors`, `F-3.1-04`)
```text
shouldSetTransparentColors =
    ScrimUtil.isMiddleOrHighAnimLevel(ctx)                         // anim_level 1 or 2
    OR thirdTheme
    OR superPowerSave
    OR (ScrimUtil.isBPAnimLevel() AND NOT isKeyguardMaterialColorState())  // anim_level 3
// At anim_level 1/2 -> TRUE (writes color=0 transparent without backdrop!)
```

### I. SystemUI Volume Material Capability (`VolumeMaterialCapability.resolve`, `F-3.5-04`)
```text
blurDisabled = (isLowGaussianLevel AND NOT isVolumeDynamicBlurEnable) OR superPowerSave
paintBackend =
    if (blurDisabled) then SOLID
    else if (platform) then PLATFORM
    else VIEW_ROOT
// anim_level 1/2 -> PLATFORM; anim_level 3/4 -> SOLID
// Note: volume_dynamic_blur.enable is undeclared (false)
```

### J. COUI Material State (`COUIMaterialStateManager.updateState$coui_support_effect_release`, `F-3.5-01`)
```text
if (isLowAnimationLevel()) return;   // early return at anim_level 3/4

MATERIAL_BLUR_ENABLE    = themeOk AND (Settings.System["system_material_blur_enable"] == 1)
MATERIAL_STROKE_ENABLE  = themeOk AND (Settings.System["system_material_stroke_enable"] == 1)
MATERIAL_FEATURE_ENABLE = AppFeature.getBoolean("com.oplus.appcompat.texture_effect.Enable", false)
spotlightOrCaustic      = (MATERIAL_BLUR_ENABLE OR MATERIAL_STROKE_ENABLE) AND MATERIAL_FEATURE_ENABLE
// On RMX3943 at anim_level 1/2: BLUR=true, STROKE=false, FEATURE=false -> spotlight/caustic ALWAYS FALSE
```

### K. COUI Smooth Rounded Corners (`RoundCornerUtil.isSmoothRoundRectOn`, `F-3.1-09` & C15)
```text
SMOOTH_ON =
    versionSupported
    AND (animLevel < 3 OR upgradeAnimLevel < 3)
    AND (defaultSmoothWeight / 100.0 != 2.0)
// Turns ON at anim_level 1/2, OFF at 3/4 (conflicts with OplusWindowAnimationManager cornerRadius=0.0f)
```

### L. Launcher Realtime Blur & Light Spring Table (`ui.gdg.gdi`, `ui.gdc.gdb`, `F-3.2-02/03`)
```text
// Realtime blur (F-3.2-02)
isSupportRealtimeBlur =
    (gdj() AND OplusBlurProperties.mSysAnimBlurSwitchEnable)
    OR (NOT gdg() AND gdd(ctx) == 3)
    OR isSupportDynamicBlur()
// Flips FALSE -> TRUE at anim_level=1 (since animationBlurrySwitch=1)

// Light spring table (F-3.2-03)
useLightSpringTable =
    OplusFeatureConfigManager.hasFeature("oplus.software.support_quick_launchapp")
    AND ui.gdg.gdg()
// true -> ta.gdc (tiers 3/4), false -> ta.gdx (tiers 1/2)
```

### M. Launcher Realme Gesture Gate (`AppFeatureUtils.isHomeGestureLightAnimation`)
```text
isHomeGestureLightAnimation =
    hasAppFeature("com.android.launcher.home_gesture_light_animation")
    AND NOT isRLMDevice()     // com.android.launcher.device_rm == true on RMX3943
// Always FALSE on RMX3943 even though home_gesture_light_animation is declared
```

### N. System Server Performance & ViewCache Gates (`F-3.3-05`, `F-3.3-09`, `F-3.3-10`)
```text
NotificationManagerService.IS_LOW_ANIM_LEVEL = (animLevel >= 3)        // UX binder boost ON at 3/4, OFF at 1/2!
OplusViewCacheRusHelper.isDeviceEnableViewCache = sDebugViewCache AND (sAnimationLevel IN {2, 3, 4})  // OFF at 1!
OplusViewSeamlessTransition.isFeatureEnable = (animLevel <= 3)         // OFF at 4 only
```
