# Existing Open-Source Projects

Comprehensive catalog of publicly available repositories and projects relevant to ColorOS 17, OxygenOS, and realme UI customization.

---

## 1. Tier-1 ColorOS 17 Active Modding Projects (Updated Nov–Dec 2026)

| Project & URL | Author | Stack / API | ColorOS 17 Status | Core Scope & Technical Highlights |
|---|---|---|---|---|
| **ONextBox**<br>https://github.com/MiToverG422/ONextBox | MiToverG422 | Root + YukiHookAPI 1.5.2 + `libxposed` API 102 (compileSdk 37) | **Active (Primary target: ColorOS 17)** | Massive ColorOS 17 toolbox: AGSL `DrawableShader` Liquid Glass (`SoftLight*`), `AthenaPolicyHooker` (`com.oplus.athena`), `SettingsRealmeFeatures`, `Wallpaper3DForceHooker` + `NativeEngine` gyro scaling, `ThemeNightResourcesHook`, `BackGestureHooker`, `SmallWindowHooker`, `SettingsRefreshRateHooker`. Tested on CN OPPO Find X9 Ultra. |
| **Status C17**<br>https://github.com/SANWU5/c17-statusbar | SANWU5 | `libxposed` API 101 + optional Root companion (`boot-rescue.sh`) | **Active (ColorOS 17 stable v2.1.0)** | Status bar ordering/padding/fonts, 16 network labels, Control Center 2x1 tiles, Fluid Cloud (13 categories + privacy capsule), lockscreen/AOD, JS/ZIP plugin spec (`SANWU5/c17-plugins`), 5x Vol-Up SystemUI crash rescue. Tested primarily on OnePlus 13. |
| **ColorOS++ (`ColorOS-Enhance`)**<br>https://github.com/Howard-Tse/ColorOS-Enhance | Howard-Tse | `libxposed` API 102 (compileSdk 37) | **Active (v1.34.2 stable / v1.34.6 preview)** | ColorOS 16 & 17: Notification-to-Fluid-Cloud conversion, notification folders, Control Center free grid edit + portrait/landscape Liquid Glass, Desktop & Dock Liquid Glass (Launcher 17.6.3/17.6.4 experimental), live audio visualizer, nav-bar transitions, preserve 3rd-party themes in dark mode. |
| **ColorTE (`ThemeEnhancer`)**<br>https://github.com/astella-ryo1/ThemeEnhancer | astella-ryo1 | `libxposed` API 102 | **Active (v1.0-preview)** | Theme presets, `BannerLiquidRim` (7-tap chromatic AGSL), `BlurDrawable` + `panelBlurRadius` for volume/power/shade, `VariUIEngine` charging replacement, 3-layer theme lock (`com.oplus.uxdesign`, `com.heytap.themestore`, `DesktopWallpaperServerHook`), app backgrounds (`AppThemeBackgrounds`). Tested on `PYK110_17.0.1.201(CN01)`. |
| **What-Color-OS** (+ `dreamglass-cos17`)<br>https://github.com/AYwlilwYA/What-Color-OS | AYwlilwYA / V0idream | `libxposed` API 102 + C++ SF trampoline (`libdisplayppex.so`) | **Active (ColorOS 16 core + ColorOS 17 `dreamglass-cos17` ref)** | Intercepts `com.oplus.posteffect` `HardwareBuffer` for AGSL Liquid Glass, hooks `CustomRectFSpringAnim` stiffness/damping & `LauncherContentAnimManager` fade duration (`LauncherAnimHook.kt`), `ZuyqaWindowTilt`, `HardwareBackdropBlur`, and SurfaceFlinger Skia `KawaseBlurDualFilter` trampoline. |
| **ColorOS17HomeToolkit**<br>https://github.com/raj601822-debug/ColorOS17HomeToolkit | raj601822-debug | `libxposed` + offline `androguard` symbol generator | **Active (v1.8.2–1.8.5)** | Fixes 3rd-party launchers (Niagara, Nova) on `OplusLauncher` 17.5.5 & 17.6.4: restores `MultiTriggerPanelView`, fixes landscape flex-window rotation (`FlexibleTaskController`, `DisplayContentExtImpl`), restores Home surface visibility, bypasses `OplusAppStartConfirmManager` from Home, unlocks `RecentsStackHook`. |
| **ColorOS-Archive-To-Open**<br>https://github.com/Rove24/ColorOS-Archive-To-Open | Rove24 | `libxposed` API 102 | **Active (v1.0+)** | Disables Android 17 app archiving in ColorOS 17 Settings (`AppInfoFeature.isSupportArchingFeature` on `EX01`, `OplusHibernationSwitchPreferenceController` + `AppOps` on `CN01`). |
| **Oxygen-Customizer**<br>https://github.com/DHD2280/Oxygen-Customizer | DHD2280 | Root + Xposed (`LSPosed 2.2.0+`) | **Beta/Nightly supports ColorOS 17** | Comprehensive OOS13–16 / ColorOS 17 UI/SystemUI/Launcher customizer. Crucial documentation for KernelSU 3.0+ meta-modules (`Mountify`, `Magic Mount`, `Hybrid Mount`). |
| **LuckyTool**<br>https://github.com/luckyzyx/LuckyTool | luckyzyx | YukiHookAPI / LSPosed | **Active (ColorOS 12–17)** | Mature all-in-one ColorOS module (40+ system apps, framework, SystemUI, Launcher). Tested on OnePlus 15. |

---

## 2. Specialized, Adjacent & Cross-Version Projects

| Project & URL | Author | Target OS | Focus & Relevance to ColorOS 17 |
|---|---|---|---|
| **ColorOS-FoldMotion**<br>https://github.com/RakhaShi-0/ColorOS-FoldMotion | RakhaShi-0 | ColorOS 16.0.7 / 16.1 (KernelSU-Next + LSPosed 2.2.2) | Rust `libfoldmotion_rs.so` calling `libgui.so` 4x4/warp transforms + `MultiDynamicAnimation` rate scaling + `ParallelLaunchUnlocker` + `OplusLauncherPerfHooks`. Highly relevant launcher physics/perf code; R8 symbols need checking on ColorOS 17. |
| **OShin**<br>https://github.com/suqi8/OShin | suqi8 | ColorOS 16 (+ partial ColorOS 17 / realme UI 7) | 76 system apps, 2100+ options (some paid visual effects like Liquid Glass / Immersive Light). Uses DexKit + per-version cache. |
| **ColorFeatureEnhance**<br>https://github.com/Itosang/ColorFeatureEnhance | Itosang | ColorOS 14/15/16 (compileSdk 37) | Kotlin/Compose GUI + KernelSU/Magisk `bind mount` module for `/my_product/etc/extension/` & `/my_region/etc/extension/` XMLs. Architecture directly applicable to ColorOS 17. |
| **BlurEnabler_KernalSU_Module**<br>https://github.com/BrittoDevForge/BlurEnabler_KernalSU_Module | BrittoDevForge | realme UI 6.0 (RMX3785) | OTA-safe `post-fs-data.sh` XML patcher stripping `gauss_blur_disabled` & `pan_view_gauss_blur_disabled`. Pattern directly reusable on `RMX3943` ColorOS 17. |
| **FrostShade**<br>https://github.com/MuYuanXing/FrostShade | MuYuanXing | ColorOS 15 / 16 | Stacked frosted notifications; **explicitly incompatible with ColorOS 17**. |
| **ColorTweaks**<br>https://github.com/RainView-ovo/colortweaks | RainView-ovo | ColorOS 16.0.2 (`API 102`) | Monet dynamic wallpaper theming, `com.oplus.securitypermission` whitelist bypass, `com.coloros.codebook`. |
| **fcmfix-coloros**<br>https://github.com/ByteJuno/fcmfix-coloros | ByteJuno | CN ColorOS 16 / 17 | Fixes blocked Google FCM push on CN ROMs (less needed on `EX01` EU, useful reference). |
| **Home_Visibility_Fix**<br>https://github.com/xieincz/Home_Visibility_Fix | xieincz | ColorOS 16 | Fixes 1s wallpaper flash on 3rd-party launchers. |
| **Bye-Blur**<br>https://github.com/LeanxModulostk/Bye-Blur | LeanxModulostk | OPlus ROMs | Magisk/KSU module disabling blur properties for maximum GPU performance. |
