# Findings Index — Verified Symbols, Properties, Paths & Hooks

Quick-reference index of concrete technical artifacts observed in primary source code and technical documentation during Phase 1.

---

## 1. System Properties (`getprop` / `setprop` / `resetprop`)

| Property | Observed Values / Role | Evidence | Source |
|---|---|---|---|
| `persist.sys.oplus.anim_level` | `1` = A+ (flagship springs, HWUI backdrop, material base blur), `2` = A, `3` = B+ (LightOS high), `4` = B (LightOS low). **Stock build.prop `RMX3943`: `4`; live snapshot: `3`.** `sys.oplus.anim_level` has **no consumer and no producer** (Phase 03.2). Full per-tier semantics: [phase-03-static-reverse-engineering/animation-tier-matrix.md](phase-03-static-reverse-engineering/animation-tier-matrix.md) | **Verified (Phase 03.2, static)** | `dump/config/getprop.txt:1489`, `dump/config/partitions/my_product/build.prop:250`, `research.db:tier_semantics` |
| `debug.systemui.gaussblur_level` | Reads once at SystemUI start (`ScrimUtil.DEBUG_LEVEL`). `-1` = device default; `1`/`2` = glass/blur; `3`/`4`/`5` = skip card blur (Dark/Grey/Light solid); `6` breaks shade | **Verified** | `Matte` (`Matte.java`), `TrueColorOS` (`BlursScreen.kt`), `NukeColoros` (`Tweaks.kt`) |
| `debug.systemui.anim_level` | `1` enables blurred glass Live Alerts capsule cards | **Verified** | `NukeColoros` (`Tweaks.kt`), `TrueColorOS` (`BlursScreen.kt`) |
| `ro.build.version.oplusrom` / `ro.build.version.oplus.api` | Stock `RMX3943`: `V17.0.0`, `ro.build.version.oplus.api=40` (`sub_api=23`), `ro.build.version.sdk=37`, `ro.oplus.theme.version=17000`, `ro.oplus.ocompiler.version=17.00.0001` | **Verified** | `prop.txt`, `TrueColorOS` (`DeviceInfo.kt`) |
| `ro.surface_flinger.supports_background_blur` | Legacy SurfaceFlinger blur gate; deprecated/removed in Android 17 QPR2 (**Stock `RMX3943` still sets `1`**) | **Verified** | AOSP / `developer.android.com`, `prop.txt` |
| `ro.oplus.gaussianlevel` / `ro.oplus.display.disable.volume_blur` | Stock `RMX3943`: `ro.oplus.gaussianlevel=1`, `ro.oplus.display.disable.volume_blur=1`, `sys.oplus.blur.level=3`, `sys.oplus.blur_enable=1`, `sys.oplus.live_blur=1`, `sys.oplus.support_blur=1` | **Verified** | `prop.txt` |
| `ro.oplus.lightos` / `ro.oplus.os_type` / `ro.vendor.oplus.config.go` | Stock `RMX3943` LightOS tier markers: `ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.oplus.product.series=C_series`, `ro.vendor.oplus.config.go=true`, `ro.oplus.ltw.ability_level=light`, `persist.sys.oplus.platformlevel=c:2,g:2`, `sys.oplus.device_level=3` | **Verified** | `prop.txt` |
| `debug.renderengine.graphite` / `debug.renderengine.backend` | Stock `RMX3943`: `debug.renderengine.graphite=false`, `debug.renderengine.backend=[]`, `debug.hwui.initialize_gl_always=1` | **Verified** | `prop.txt` |
| `ro.oplus.osense.*` / `sys.oplus.hmbird.manager.enable` | Stock `RMX3943`: `persist.sys.oplus.osense.version=3.00`, `uaf_enable=true`, `uaf_key_thread_enable=true`, `uaf_multi_rtg_enable=false`, `uaf_vip_binder_enable=false`, `hmbird.manager.enable=0` | **Verified** | `prop.txt` |
| `debug.keyguard.widget.anim_level` / `debug.capsule.stroke.anim.enable` | Keyguard widget anim tier / capsule stroke animation | **Community reported** | Vietnamese/English ColorOS 16/17 ADB guides |
| `ro.soc.model` / `ro.product.vendor.device` / `ro.separate.soft` | Stock `RMX3943`: `ro.soc.model=MT6835`, `ro.product.vendor.device=RE6092`, `ro.separate.soft=24723`, `ro.vendor.oplus.regionmark=EUEX`, `ro.oplus.memory.size=8` | **Verified** | `prop.txt`, `TrueColorOS` (`DeviceInfo.kt`), `deviceinfohw.ru` |

## 2. `Settings.System` & `Settings.Secure` Keys

| Namespace | Key | Observed Role | Evidence | Source |
|---|---|---|---|---|
| `system` | `system_material_blur_enable` | `1` / `0` — live material blur behind SystemUI panels | **Verified** | `TrueColorOS` (`BlursScreen.kt`), `NukeColoros` (`Tweaks.kt`) |
| `system` | `system_material_stroke_enable` | `1` / `0` — contour glow outline around UI surfaces | **Verified** | `TrueColorOS` (`BlursScreen.kt`) |
| `system` | `animationBlurrySwitch` | `1` / `0` — wallpaper/transition blur in system animations | **Verified** | `TrueColorOS` (`BlursScreen.kt`) |
| `secure` | `qs_settings_fluid_glass_switch` | `1` / `0` — Fluid Glass switch in Quick Settings | **Community reported** | 4PDA / Vietnamese ColorOS 17 guides |
| `secure` | `is_desktop_wallpaper_blur_enable` | `1` / `0` — desktop wallpaper blur toggle | **Community reported** | Vietnamese ColorOS 17 guides |
| `secure` | `Setting_AodState`, `Setting_AodState_Local`, `Setting_AodUserEnergySavingSet`, `panoramic_aod_enable`, `oplus_keyguard_panoramic_aod_support`, `oplus_keyguard_panoramic_aod_all_day_support`, `oplus_keyguard_workshop_aod_support` | Panoramic AOD 7-key control set | **Verified** | `TrueColorOS` (`AodSettings.kt`) |
| `secure` | `com.oplus.icons.icon_config` | Launcher icon configuration JSON/string | **Verified** | `ColorOS-FoldMotion` (`FoldHook.java`) |

## 3. Verified Classes, Methods & Packages

| Component | Package / Class | Key Members / Purpose | Evidence | Source |
|---|---|---|---|---|
| **PostEffect AGSL** | `com.oplus.posteffect.agsl.DrawableShader` (`com.oplus.posteffect.agsl.b`), `BlurDrawableShaderBaseStringKt` (`com.oplus.posteffect.agsl.a`), `com.oplus.posteffect.drawable.b`, `com.oplus.posteffect.params.CornerType` | Generates ColorOS 17 AGSL `RuntimeShader` (`uniBDFBitmap`, `ShapeResult`, `updateShaderBlendParams`) | **Verified** | `ONextBox` (`SoftLightGlassHooker.kt`, `SoftLightLauncherPass.kt`), `What-Color-OS` (`Cos17Contract.kt`) |
| **PostEffect Drawable** | `com.oplus.posteffect.BlurDrawable` | Native ColorOS panel/overlay blur drawable (with `panelBlurRadius`) | **Verified** | `ThemeEnhancer` (`docs/guide.md`) |
| **Graphics / Blur** | `com.oplus.graphics.OplusRenderEffect` | `createGradientBlurEffect(...)` (8 args returning `RenderEffect`) | **Verified** | `ONextBox` (`SoftLightNativeBlurPass.kt`) |
| **Keyguard Blur** | `com.oplus.systemui.keyguard.anim.transition.OplusMultiLayerBlurManager` | `applyBlur(..., SurfaceControl)` returning `SurfaceControl.Transaction` | **Verified** | `ONextBox` (`SoftLightNativeBlurPass.kt`) |
| **AOSP Blur** | `com.android.internal.graphics.drawable.BackgroundBlurDrawable` | Standard AOSP window blur drawable | **Verified** | AOSP, `ONextBox`, `ThemeEnhancer` |
| **Launcher Blur** | `com.android.launcher3.uioverrides.states.blurdrawable.LayerBlurDrawable`, `RenderEffectDrawable` | `mBlurDrawable`, `mUniRenderDrawable`, `mIsFolder`, `type`/`mType` (`3`=bar, `4`=dock, `5/6/8`=card, `7`=widget) | **Verified** | `ONextBox` (`SoftLightLauncherPass.kt`) |
| **Launcher Springs** | `com.android.quickstep.util.animation.CustomRectFSpringAnim` | `setAnimParamByType(AnimType, boolean)`, `initAllAnimations()`, `mCenterXDamping`/`Stiffness`, `mRectYDamping`/`Stiffness`, `mWidthDamping`/`Stiffness`, `mRadioDamping`/`Stiffness` | **Verified** | `What-Color-OS` (`LauncherAnimHook.kt`) |
| **Launcher Anim Mgr** | `com.oplus.quickstep.anim.LauncherContentAnimManager`, `com.android.quickstep.util.animation.AbsAnimation` | `getLauncherViewAnimParam(AnimType)`, `getScaledStiffness(float)` | **Verified** | `What-Color-OS` (`LauncherAnimHook.kt`) |
| **Launcher Multi-Spring** | `com.android.quickstep.util.animation.MultiDynamicAnimation`, `OplusLauncherAppTransitionValueAnimator`, `AppTransitionValueAnimator` | `doAnimationFrame(long)`, `getAppLaunch*AnimDuration` | **Verified** | `ColorOS-FoldMotion` (`FoldHook.java`) |
| **Launcher Perf/Parallel** | `com.oplus.uifirst.OplusUIFirstManager`, `android.view.ChoreographerExtImpl`, `com.android.common.util.TransitionJankTracker`, `AppLaunchRespondTracker`, `OplusFileLog`, `OplusDepthController`, `MultiOpenPreStartHelper` | UIFirst UX flags, frame telemetry, depth/zoom, parallel launch limits | **Verified** | `ColorOS-FoldMotion` (`OplusLauncherPerfHooks.java`, `ParallelLaunchUnlocker.java`) |
| **WM / System Server** | `com.android.server.wm.FlexibleTaskController`, `DisplayContentExtImpl`, `OplusAppStartConfirmManager`, `FloatHandleController` | Fixed rotation, flexible/floating windows, launcher recognition, app-start confirm | **Verified** | `ColorOS17HomeToolkit` (`SystemServerHook.java`), `ONextBox` (`SmallWindowHooker.kt`) |
| **SystemUI** | `OplusQSSimpleHeader`, `OplusQSQuickEntranceComponent`, `OplusQSFooterImpl`, `OplusSecondCarrierText`, `FullScreenBannerContainer`, `OplusCustomRow`, `CardBackgroundView`, `SideGestureDetector` | QS header/footer/carrier, banners, custom notification rows, Fluid Cloud expanded card, back gesture | **Verified** | `ONextBox`, `What-Color-OS` (`dreamglass-cos17`) |
| **3D Wallpaper / VFX** | `com.oplus.vfxsdk.naive.coe.engine.NativeEngine`, `com.oplus.wallpapers.rely.utils.AppFeatureUtil` | `nativeSendMessage`, `nativeSensorEvent`, `loadWallpaper3DData`, `3d_wallpaper` gate | **Verified** | `ONextBox` (`Wallpaper3DForceHooker.kt`, `WallpaperMotionHooker.kt`) |
| **Theme Engine** | `android.content.res.OplusBaseFile.rejectTheme`, `OplusThemeResources.checkUpdate`, `com.oplus.theme.OplusThirdPartUtil`, `com.oplus.uxdesign`, `com.heytap.themestore` | Theme rejection/reset, night resources, third-party theme lock | **Verified** | `ONextBox` (`ThemeNightResourcesHook.kt`), `ThemeEnhancer` |
| **Process Manager** | `com.oplus.athena`, `sys_athena_config_list.xml` | `swipeup_forcestop_clear`, `ProcDetailInfo`, VPN/FGS kill protection | **Verified** | `ONextBox` (`AthenaPolicyHooker.kt`) |
| **Settings (Realme)** | `com.oplus.settings.feature.*`, `com.realme.wellbeing`, `com.oplus.heartrate.detect`, `ScreenRefreshUtils` | Realme Lab entries, brightness range, app volume, refresh-rate gates | **Verified** | `ONextBox` (`SettingsRealmeFeatures.kt`, `SettingsRefreshRateHooker.kt`) |
| **RenderEngine (Native)** | `android::renderengine::skia::IBlurUtilsExt`, `KawaseBlurFilter`, `KawaseBlurDualFilter`, `GaussianBlurFilter`, `BlurFilter::drawBlurRegion` | Native Skia blur filters in SurfaceFlinger / `libdisplayppex.so` | **Verified** | `What-Color-OS` (`lg-sf/symtab.txt`, `service.sh`) |
| **Archive / Region** | `AppInfoFeature.isSupportArchingFeature`, `CustomizeFeatureUtils.isExpVersion` | Android 17 app archiving CN vs Global (`EX01`) branch | **Verified** | `ColorOS-Archive-To-Open` (`README.md`) |

## 4. Key Partition & Configuration Paths

- `/my_product/etc/extension/com.oplus.app-features.xml` — Product-level application feature switches (contains `gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `light_os`, `qs_deform_enable`, `wallpaper_blur=0`, `athena.kill.light.os` on `RMX3943`) (**Verified** — `oplus_dump`)
- `/my_product/etc/extension/com.oplus.oplus-feature.xml` — Product-level OPlus features (contains `oplus.software.windowanimaiton.light`, `support_lite_livealert`, `adaptive_smooth_animation`, `spring_over_scroller` on `RMX3943`) (**Verified** — `oplus_dump`)
- `/my_product/etc/extension/feature_com.android.launcher.xml` & `feature_com.android.systemui.xml` — Targeted kill-switches (`home_gesture_light_animation`, `disable_volume_blur`) (**Verified** — `oplus_dump`)
- `/my_stock/etc/extension/com.oplus.app-features.xml` & `com.oplus.oplus-feature.xml` — Stock (`GDPR_realme-Light`) layer switches (`com.android.launcher.light_weight_os`, `com.android.launcher.OVERLAY_DISABLED`, `com.oplus.wallpapers.os_version_type=LIGHT_WEIGHT`, `com.android.systemui.support_keyguard_widget=false`) (**Verified** — `oplus_dump`)
- `/my_region/etc/extension/com.oplus.oplus-feature.xml` — Regional feature overrides (**Verified**)
- `/my_product/overlay/` & `/my_region/overlay/` — Static/dynamic OEM Runtime Resource Overlays (**Strong evidence**)
- `/system_ext/media/themeInner/` & `/data/theme/<package>` — Preinstalled inner themes & active per-package theme archives (**Verified**)
- `/odm/etc/precache/<pkg>/oplus_precache_configs.json` & `/data/oplus/multimedia/precache/` — Vulkan/shader pipeline precache policy (**Verified**)
- `/system_ext/lib64/oplusex/libdisplayppex.so` — OPlus display/RenderEngine native extension library (**Verified**)

---

## 12. Phase 03.2 — Firmware-verified corrections and additions

All entries below were established from the Phase 03.1 `dump/` baseline by static analysis only
(JADX + baksmali). Evidence ids refer to `phase-03-static-reverse-engineering/research.db:static_findings`.

| Symbol | Verified behaviour on `RMX3943` | Evidence |
|---|---|---|
| `com.oplus.appcompat.texture_effect.Enable` | **Declared nowhere** on this firmware; read with default `false` by SystemUI, SystemUIPlugin, UXDesign, ColorfulEngine and OplusLauncher, so COUI spotlight (flag 4) and caustic shadow (flag 8) can never enable even when `MATERIAL_BLUR_ENABLE=true` at `anim_level` 1/2 | `F-3.5-01` |
| `OplusAnimationUtils.getPlatformAnimation()` | Maps `oplus_open/close_slide_*` (`201981966/69/72/73`) to `*_low` (`201982011..14`) because `getPlatformAnimationLevel()==1` permanently (`ro.oplus.lightos=true`, `ro.oplus.animationlevel` unset). `_low` = 283/162/183 ms, 25 %/6.5 %/50 % travel, `linear` exit, 100 ms alpha fade | `F-3.5-03` |
| `OplusBlurViewUtils.isSupportBlur()` | `getGaussianSupport() && getGaussianLevelSupport(ctx) && !LIGHT_OS_ANIM_LEVEL`; `getGaussianLevelSupport()` is `getPlatformGaussianLevel()!=1` and `ro.oplus.gaussianlevel=1`, so it is **false at every tier** while Launcher's `ui.gdg.gdi()` turns true at `anim_level=1` | `F-3.3-07` |
| `MaterialColorManager.access$shouldSetTransparentColors()` | true at `anim_level` 1/2 (`isMiddleOrHighAnimLevel`), true at 3 when `!ViewBlurManager.isKeyguardMaterialColorState()`, false at 4; caller then sets material/capsule/button colours to `0` | `F-3.1-04` |
| `com.oplus.framework.rro.devicecase` | **Not installed** (`overlay_list.txt` `---`), so devicecase resources cannot affect the live device | `catalogues/overlays.json` |
| `com.android.systemui.disable_volume_blur`, `ro.oplus.display.disable.volume_blur` | Declared/set but **never read** by any acquired Java class or native binary | `F-3.5-05` |
| `debug.renderengine.graphite` | No consumer; SurfaceFlinger reads `vendor.debug.sf.renderengine.backend`, `persist.renderengine.graphite`, `debug.renderengine.graphite_{preview,preview2,desktop}_optin`. `vendor/build.prop` sets it twice (`true`:66, `false`:262) | `F-3.5-05` |

| `NotificationMaterialColorExImpl.isSupported()` | `!GaussBlurUtils.isGaussBlurDisabled() && !ScrimControllerEx.isThirdTheme && ScrimUtil.isMiddleOrHighAnimLevel(ctx)`; `gauss_blur_disabled=true` ⇒ `false` at every tier ⇒ `NotificationBlurMode` pinned `NO_BLUR_*` (shade blur off, tier-independent) | `F-3.1-11` |
| `QSPanelAnimatorManager` | caches `isLowGaussianLevel`; 2nd QS element animates only at `anim_level` 1/2, suppressed at 3/4 (`initStatusWhenExpandStarted` early-returns) | `F-3.1-12` |
| `TileDeformOutlineProvider` / `CornerOutlineProvider` | pure geometry (corner radius/weight), no `SystemProperties`/feature/`anim_level` read ⇒ QS deformation is unconditional; `qs_deform_enable` is dead | `F-3.1-13` |
| `LauncherContentAnimManager` | **absent** in `OplusLauncher.apk` (R8 build); equivalents `wi.gde` (BaseAnimationEngine), `wi.gdf` (ContentAnimConfig), enum `LauncherContentAnimType`; no direct tier read | `F-3.2-07` |
| `AbsAnimation` | `com.android.quickstep.util.animation.AbsAnimation` (HandFollowScene) — generic hand-follow base, no `anim_level`/feature read | `F-3.2-08` |
| `ro.oplus.fusionlight` | sensor/display FusionLight (dual light-sensor CT fusion): only `OplusEventTracker` (display stats) + `SensorServiceExtImpl`; **no animation consumer** | `F-3.3-11` |
| `ro.oplus.os_type` | all code compares `== "light_base"` (never `light_low`); RMX3943 is `light_low` ⇒ these gates are all **false**; light tier carried by `ro.oplus.lightos` + `ltw.ability_level` + app features instead | `F-3.3-12` |
| `ro.oplus.ltw.ability_level` | single consumer `CrossDeviceService` (cross-device/continuity) — not animation | `F-3.3-13` |
| "Liquid Acrylic"/"OplusControlCenter" | no such classes ship; equivalents are `COUIMaterial*Effect` + `com.oplusos.systemui.common.blurability.*`; QS/Control-Center animation lives in `com.oplus.systemui.plugins.qs.animator.*` | WS 3.1 §4.4 |
| `GlobalUniRenderRUSHelper` | no `sys_global_uni_render_list.xml` ⇒ `resetOldProp()` forces `persist.sys.unirender.composeuni.enable=false`, `sys.unirender.composeuni.boot=0`, `sys.unirender.com.android.launcher.enable=0`; even with a list, `matchesAnimAndDevice()` gates on `support_anim_level` ∧ adaptive-smooth; `android.widget.Magnifier` reads the boot/enable props downstream | `F-3.3-14` |

Start here: [phase-03-static-reverse-engineering/root-cause-report.md](phase-03-static-reverse-engineering/root-cause-report.md).

## 13. Phase 04 — Runtime-verified (device, 2026-12-30)

| Symbol / Path / Key | Runtime fact | Evidence | Ref |
|---|---|---|---|
| `/my_stock/etc/config/app_v2.xml` | Per-SKU disable list; `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` prevents the blur engine from ever being installed. Also disables `aipaint`, `aiwidgets`, `leftscreen`, `beaconlink`, `nearcomm`, `dfs`, `qualityprotect`, satellites, `heytap.wallet` | **Verified (device file)** | `F-4.01` |
| `com.oplus.blur` | Absent from PMS (`pm path` empty, `dumpsys package` not found) while 119 other `/system_ext` packages are installed; APK present at `/system_ext/priv-app/BlurService/BlurService.apk` | **Verified** | `F-4.01`, `F-4.05` |
| `com.oplus.blur.BlurService` | Manifest `exported=true`; after a data-app install PMS reports `exported=false` → `SecurityException: Not allowed to bind to service`. Priv-app only | **Verified** | `F-4.04` |
| `OplusBlurStartable.start()` | Gate `isGaussBlurDisabled || (isLowGaussianLevel && !isLightOsGaussianLevel)`; with the feature row deleted the gate opens and `Blur.initBlur()` runs (observed via `ServiceConnector` activity) | **Verified** | `F-4.02` |
| `AppFeatureProvider` | `authority=com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider`, `db=/data/system/config_feature.db`, table `app_feature(_id, featurename, parameters, lists)`; `isFeatureSupport(key)` = row exists; writes need `oplus.permission.OPLUS_COMPONENT_SAFE` (root OK, shell uid denied); re-imported from XML at boot | **Verified** | `F-4.03` |
| `com.android.systemui.gauss_blur_disabled` | Row `_id=50`, `parameters=NULL`; deleting it flips the engine gate | **Verified** | `F-4.02` |
| `com.oplus.appcompat.texture_effect.Enable` | Row absent → `MATERIAL_FEATURE_ENABLE=false` → spotlight/caustic never fire; `checkOPlusViewSubSDK(40,12)` already passes on this build (SDK 40 / sub 23) | **Verified** | `F-4.03` |
| `backgroundBlurRadius` | 160/160 layers = 0 at `anim_level=3`; `BlurUtils::setPersistentEarlyWakeup` present but unserviceable | **Verified** | `F-4.02` |
| `cmd overlay list` | 56 enabled overlays at runtime vs 22 OPlus-only in the Phase 03.5 catalogue | **Verified** | `F-4.06` |
