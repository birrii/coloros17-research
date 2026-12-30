# Component Map — Packages, Classes, Paths & Dependencies

Consolidated map of publicly documented packages, internal classes, native libraries, and filesystem paths in ColorOS 17.

---

## 1. System Applications & Packages

| Package Name | Role | Modding / Scope Notes | Evidence |
|---|---|---|---|
| `android` (`system_server`) | Core framework + `oplus-services` | Unobfuscated OPlus WM/AMS extensions; requires device reboot after Xposed hook updates | **Verified** |
| `com.android.systemui` | Status bar, QS/Control Center, Notifications, Lockscreen, Volume, Power Menu | Hosts `com.oplus.systemui.*`, `FullScreenBanner`, `CardBackgroundView`, `SideGestureDetector` | **Verified** |
| `com.android.launcher` | `OplusLauncher` (Home screen, Dock, Folders, Quickstep/Recents) | Heavily R8-obfuscated per version (`17.3.12`, `17.5.5`, `17.6.3`, `17.6.4`); also provides Quickstep for 3rd-party launchers | **Verified** |
| `com.android.settings` | System Settings (COUI + realme Lab controllers) | Hosts `OplusTopLevelSettings`, `LaboratorySettingsFragment`, `ScreenRefreshUtils`, `AppInfoFeature` | **Verified** |
| `com.oplus.athena` | Athena background killer & RAM cleanup | `versionCode 700` on ColorOS 17; `sys_athena_config_list.xml`; `system_server` + `ActivityThread` bridge | **Verified** |
| `com.oplus.exsystemservice` | OPlus extended system service container | **Do not debloat:** removal breaks screenshots and causes bootloops | **Strong evidence** |
| `com.oplus.posteffect` | Post-processing blur & AGSL shader host/library | Associated with `com.oplus.blur` / `BlurDrawable` / `agsl` | **Strong evidence** |
| `com.oplus.uxdesign` | Wallpapers & Personalizations ("Wallpapers & Style") | Hosts theme apply/trial reset logic (`UxDesignApplyGuard` target) | **Verified** |
| `com.heytap.themestore` / `com.oplus.themestore` | Theme Store | Trial theme timer/reset (`ThemeStoreApplyGuard` target) | **Verified** |
| `com.oplus.wallpapers` | Live & 3D Wallpapers | `NativeEngine` (`lib` VFX SDK), `AppFeatureUtil` (`com.oplus.wallpapers.3d_wallpaper`) | **Verified** |
| `com.oplus.aod` | Always-On Display | Panoramic AOD (`Setting_AodState` = `2`), `VariUIEngine` (`com.oplus.uiengine`) | **Verified** |
| `com.coloros.smartsidebar` | Smart Sidebar | Hosts AGSL `SoftLightPanelPass` target | **Verified** |
| `com.heytap.quicksearchbox` | Global Search | Hosts AGSL `SoftLightPanelPass` target | **Verified** |
| `com.oplus.securitypermission` | Permission Manager | App-list permission whitelist (`ColorTweaks`) | **Verified** |
| `com.oplus.multiapp` | App Cloner | Receives theme/UI hooks separately from primary user | **Verified** |
| `com.realme.wellbeing` | Realme Wellbeing / Sleep Capsule | Dependency checked by `SettingsRealmeDependencies` | **Verified** |
| `com.oplus.heartrate.detect` | Heart Rate detection | Dependency checked by `SettingsRealmeDependencies` | **Verified** |
| `com.android.contacts`, `com.android.mms`, `com.android.incallui`, `com.heytap.browser` | Core communication & browser apps | COUI theme surfaces (`AppThemeBackgrounds.java`) | **Verified** |
| `com.nearme.instant.platform`, `com.android.permissioncontroller` | Quick Apps / Permissions | Theme & background scopes (`ThemeEnhancer`) | **Verified** |

---

## 2. Internal Class Map by Subsystem

```
ColorOS 17 System Stack
├── SystemUI (com.android.systemui)
│   ├── QS / Control Center
│   │   ├── com.oplus.systemui.separate.OplusQSSimpleHeader
│   │   ├── com.oplus.systemui.plugins.qs.quickentrance.OplusQSQuickEntranceComponent
│   │   ├── com.oplus.systemui.plugins.qs.quickentrance.popupwindow.OplusQSMoreButtonPopupWindowController
│   │   ├── com.oplus.systemui.qs.OplusQSFooterImpl
│   │   └── com.oplus.systemui.qs.widget.OplusSecondCarrierText
│   ├── Notifications & Fluid Cloud
│   │   ├── com.android.systemui.statusbar.notification.row.ExpandableNotificationRow (AOSP)
│   │   ├── com.oplus.systemui.statusbar.notification.customcard.OplusCustomRow
│   │   ├── com.oplus.systemui.notification.interruption.fullscreenbanner.view.FullScreenBannerContainer
│   │   └── com.oplus.systemui.plugins.seedling.card.ui.view.CardBackgroundView
│   ├── Keyguard & AOD
│   │   ├── com.oplus.systemui.keyguard.anim.transition.OplusMultiLayerBlurManager
│   │   └── com.oplus.keyguard.plugin.AbstractSubPlugin / IOplusStyleBase
│   ├── Side Back Gesture & Floating Handle
│   │   ├── com.oplus.systemui.navigationbar.gesture.sidegesture.SideGestureDetector
│   │   ├── com.oplus.systemui.navigationbar.gesture.sidegesture.view.SideGestureViewManager
│   │   ├── com.oplus.systemui.navigationbar.gesture.sidegesture.SideGestureConfiguration
│   │   ├── com.oplus.systemui.navigationbar.gesture.VibrationHelper
│   │   └── com.oplus.zoom.ui.floathandle.FloatHandleView / FloatHandleStatus
│   └── Scrim / Blur Control
│       └── ScrimUtil.DEBUG_LEVEL (reads debug.systemui.gaussblur_level)
│
├── OplusLauncher (com.android.launcher)
│   ├── Spring & Transition Physics
│   │   ├── com.android.quickstep.util.animation.CustomRectFSpringAnim (+ AnimType)
│   │   ├── com.android.quickstep.util.animation.MultiDynamicAnimation
│   │   ├── com.android.quickstep.util.animation.AbsAnimation
│   │   ├── com.oplus.quickstep.anim.LauncherContentAnimManager
│   │   ├── com.android.launcher3.OplusLauncherAppTransitionValueAnimator
│   │   ├── com.oplus.quickstep.taskviewremoteanim.common.AppTransitionValueAnimator
│   │   └── com.android.quickstep.util.animation.ZuyqaWindowTilt / ZuyqaAnimationTuning
│   ├── Quickstep & Icons
│   │   ├── com.oplus.quickstep.gesture.OplusBaseSwipeUpHandler / FallbackSwipeHandler
│   │   ├── com.android.quickstep.util.animation.RectTransformHelper
│   │   ├── com.android.quickstep.util.animation.IconLayerUpdater
│   │   └── com.android.launcher3.views.OplusClipIconView / BaseDragLayer
│   ├── Launcher Blur Drawables
│   │   ├── com.android.launcher3.uioverrides.states.blurdrawable.LayerBlurDrawable
│   │   └── com.android.launcher3.uioverrides.states.blurdrawable.RenderEffectDrawable
│   └── Telemetry / Perf
│       ├── com.oplus.uifirst.OplusUIFirstManager
│       ├── android.view.ChoreographerExtImpl
│       ├── com.android.common.util.TransitionJankTracker
│       ├── com.android.common.util.AppLaunchRespondTracker
│       └── com.oplus.basecommon.log.OplusFileLog
│
├── PostEffect & Graphics (Framework / Boot Classpath)
│   ├── com.oplus.posteffect.BlurDrawable
│   ├── com.oplus.posteffect.agsl.DrawableShader / BlurDrawableShaderBaseStringKt
│   ├── com.oplus.posteffect.drawable.b / com.oplus.posteffect.params.CornerType
│   ├── com.oplus.graphics.OplusRenderEffect (createGradientBlurEffect)
│   └── com.android.internal.graphics.drawable.BackgroundBlurDrawable (AOSP)
│
└── Native SurfaceFlinger / RenderEngine
    ├── /system_ext/lib64/oplusex/libdisplayppex.so
    └── android::renderengine::skia::{IBlurUtilsExt, KawaseBlurFilter, KawaseBlurDualFilter, GaussianBlurFilter, BlurFilter}
```

---

## 3. Documented Dependency Chains

1. **SystemUI Glass & Blur:** `SystemUI` → `com.oplus.posteffect` (`BlurDrawable` / `DrawableShader` AGSL) + `OplusRenderEffect` → `SurfaceFlinger` / `RenderEngine` (`Skia` `KawaseBlurDualFilter` / `libdisplayppex.so`) + Vulkan pipeline cache (`/odm/etc/precache/com.android.systemui/oplus_precache_configs.json`).
2. **Launcher Gesture Transitions (3rd-Party Home):** 3rd-party launcher → `com.android.launcher` (`RecentsActivity` + `FallbackSwipeHandler`) → `system_server` (`FlexibleTaskController`, `DisplayContentExtImpl`) (**Verified** — `ColorOS17HomeToolkit`).
3. **Theme Night & Lock Protection:** `com.oplus.uxdesign` + `com.heytap.themestore` + `system_server` (`DesktopWallpaperServerHook`) + `android.content.res.OplusBaseFile.rejectTheme` (**Verified** — `ThemeEnhancer`, `ONextBox`).
4. **KernelSU-Next 3.0+ Module Mounting:** `KernelSU-Next` (kernel space) + meta-module (`Mountify` / `Magic Mount` / `Hybrid Mount`) + `Zygisk Next` or `ReZygisk` + `LSPosed` (`libxposed` API 101/102) (**Strong evidence** — `Oxygen-Customizer`, `kernelsu.org`).
