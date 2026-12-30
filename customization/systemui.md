# SystemUI Customization (`com.android.systemui`)

## 1. ColorOS 17 SystemUI Subsystems (Verified)

Active ColorOS 17 modules (`c17-statusbar`, `ColorOS-Enhance`, `ONextBox`, `ThemeEnhancer`, `dreamglass-cos17`, `Matte`) document a consistent internal package structure inside `com.android.systemui`:

| Subsystem | Verified Classes / Targets | Capabilities & Modding Surfaces |
|---|---|---|
| **Status Bar** | `com.android.systemui.statusbar.phone.PhoneStatusBarView` (`getPhoneStatusBarViewEx().updateContentsPadding()`) | Element reordering (left/right), padding, tabular clock fonts, dual-row layout, stacked dual-SIM signals, network speed/type labels, privacy capsule (`c17-statusbar`, `ONextBox`, `ColorOS-Enhance`) |
| **Control Center (QS)** | `OplusQSSimpleHeader` (`getSettingsButton`), `OplusQSQuickEntranceComponent`, `OplusQSMoreButtonPopupWindowController`, `OplusQSFooterImpl`, `OplusSecondCarrierText` | Hide edit/settings/more/carrier, free tile grid editing (1x1..4x2), 2x2 combo tiles, vertical/horizontal sliders, portrait/landscape dual-panel split, iOS 27 tile icons & glass (`ONextBox`, `ColorOS-Enhance`) |
| **Notifications & Banners** | `ExpandableNotificationRow`, `OplusCustomRow`, `FullScreenBannerContainer`, `HeadsUpLayout` | Corner radius control (`SystemUiAppearanceHooker`), solid matte cards (`debug.systemui.gaussblur_level=3..5`), frosted/liquid glass, notification folders/stacking, adaptive text contrast (`ONextBox`, `ThemeEnhancer`, `Matte`) |
| **Fluid Cloud / Live Alerts** | `com.oplus.systemui.plugins.seedling.card.ui.view.CardBackgroundView`, `CapsuleView` | Notification-to-capsule conversion, auto-hide timers, 13 business category styles, lockscreen/AOD unbinding, expanded card AGSL glass (`dreamglass-cos17`, `ColorOS-Enhance`, `c17-statusbar`) |
| **Keyguard & AOD** | `OplusMultiLayerBlurManager.applyBlur`, `AbstractSubPlugin` / `IOplusStyleBase`, `VariUIEngine` (`com.oplus.uiengine`) | Custom lockscreen clock materials, shortcuts (camera/flashlight/WeChat/Alipay), charging animation frame replacement, live audio visualizer (`ONextBox`, `ThemeEnhancer`, `ColorOS-Enhance`) |
| **Side Back Gesture** | `SideGestureDetector`, `SideGestureViewManager`, `SideGestureConfiguration`, `SideGestureNavView`, `VibrationHelper` | Left/right trigger width & height (`10%-100%`), AOSP haptics override, predictive back routing, gesture bar theming (`ONextBox`, `ColorOS-Enhance`) |
| **Floating Window Handle** | `com.oplus.zoom.ui.floathandle.FloatHandleView` / `FloatHandleStatus` | White-bar styling & safe edge insets (`ONextBox`) |
| **Volume & Power Overlays** | `volumedialog`, `BlurDrawable` + `panelBlurRadius` | Percentage readouts, custom timeout, glass/gradient sliders, lockdown button, power-menu blur (`ONextBox`, `ThemeEnhancer`) |

---

## 2. ColorOS 16 → 17 SystemUI Compatibility Breakages

- **`FrostShade` (`MuYuanXing/FrostShade`)** explicitly warns: works on ColorOS 15 & 16, **does NOT work on ColorOS 17** (settings UI only) (**Verified**).
- **`What-Color-OS`** (`ColorOS 16`) required a separate downstream contribution (`dreamglass-cos17`, based on SystemUI `17.99.02`) to adapt lockscreen clock glyphs (`KeyguardGlassHook`), Fluid Cloud (`CardBackgroundView`), and banners (`FullScreenBannerContainer`) to ColorOS 17 (**Verified**).
- **`c17-statusbar`**, **`ThemeEnhancer`**, **`ONextBox`**, and **`ColorOS-Enhance` (1.34.2+)** are actively built for ColorOS 17 and share a crucial architectural shift:
  - ColorOS 17 introduces native `com.oplus.posteffect.agsl.DrawableShader` (`RuntimeShader`) materials and `HardwareRenderer.setupDiskCache` Vulkan precaching (`oplus_precache_configs.json`), alongside `ScrimUtil.DEBUG_LEVEL` (`debug.systemui.gaussblur_level`).

---

## 3. Crash Rescue & Safety on `RMX3943`

Modifying `com.android.systemui` on a new firmware build (`RMX3943_17.0.0.110(EX01)`) carries risk of SystemUI crash loops:
- `c17-statusbar` includes a KernelSU/Magisk companion module (`boot-rescue.sh`) that watches for **5 volume-up presses within 5 seconds during boot** to reset SystemUI user data (`com.android.systemui`) (**Verified**).
- Modules like `ONextBox` and `ColorOS-Enhance` use `libxposed` API 102 with protective exception wrappers and safe-mode gating.
- Always test SystemUI property tweaks (`debug.systemui.gaussblur_level`) via temporary `setprop` + `am crash com.android.systemui` before baking them into boot scripts.
