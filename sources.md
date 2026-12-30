# Sources Catalog

All sources are classified by origin type, inspection method, and date observed (session date: 2026-12-30). Only directly verified URLs and domains encountered during research are recorded.

---

## 1. Open-Source Repositories (Directly Inspected via Source Files & Docs)

| Project | URL | Primary Author / Org | Last Pushed (API) | Stars | Focus / Relevance |
|---|---|---|---|---|---|
| **ONextBox** | https://github.com/MiToverG422/ONextBox | MiToverG422 | 2026-12-28 | 153 | ColorOS 17 optimization/extension toolbox (Root + Modern Xposed API 102 / YukiHookAPI 1.5.2); AGSL shader hooks (`SoftLight*`), `com.oplus.athena`, Realme Settings features, 3D wallpaper, theme night resources. |
| **Status C17** (`c17-statusbar`) | https://github.com/SANWU5/c17-statusbar | SANWU5 | 2026-12-18 | 184 | ColorOS 17 SystemUI status bar, QS, Fluid Cloud, lockscreen & plugin framework (LibXposed API 101) + Root crash-rescue companion. |
| **ColorOS++** (`ColorOS-Enhance`) | https://github.com/Howard-Tse/ColorOS-Enhance | Howard-Tse | 2026-12-28 (v1.34.6) | — | ColorOS 16/17 LSPosed module (API 102): Fluid Cloud notification conversion, Control Center free edit & Liquid Glass, Dock/Desktop Liquid Glass (Launcher 17.6.3/17.6.4). |
| **ColorTE** (`ThemeEnhancer`) | https://github.com/astella-ryo1/ThemeEnhancer | astella-ryo1 | 2026-12-27 | 14 | ColorOS 17 LSPosed theme & glass enhancer (Xposed API 102): `BlurDrawable`, `VariUIEngine`, `AppThemeBackgrounds`, `UxDesignApplyGuard`, `ThemeStoreApplyGuard`. |
| **What-Color-OS** | https://github.com/AYwlilwYA/What-Color-OS | AYwlilwYA | Active (2026) | — | ColorOS 16/17 Liquid Glass AGSL + native `SurfaceFlinger`/`RenderEngine` trampoline (`libdisplayppex.so`) + `CustomRectFSpringAnim` stiffness/damping hooks + `dreamglass-cos17`. |
| **ColorOS17HomeToolkit** | https://github.com/raj601822-debug/ColorOS17HomeToolkit | raj601822-debug | Active (2026) | — | ColorOS 17 (`OplusLauncher` 17.5.5 / 17.6.4) third-party launcher gesture, `FlexibleTaskController`, `RecentsStackHook`, `AppStartConfirmHook`, `androguard` symbol table. |
| **ColorOS-FoldMotion** | https://github.com/RakhaShi-0/ColorOS-FoldMotion | RakhaShi-0 | 2026-12-30 | 1 | `com.android.launcher` Rust `libgui.so` 4x4/warp transform + `MultiDynamicAnimation` rate scaling + `ParallelLaunchUnlocker` + `OplusLauncherPerfHooks`. |
| **TrueColorOS** | https://github.com/thedeadunknown/TrueColorOS | thedeadunknown | 2026-12-26 | 23 | Rootless (Shizuku / Wireless ADB) & root toggle for `persist.sys.oplus.anim_level`, `debug.systemui.gaussblur_level`, `system_material_*`, panoramic AOD. |
| **NukeColoros** | https://github.com/Aashu731/NukeColoros | Aashu731 | 2026-12-02 | 19 | Built-in Wireless ADB live blur & Glass Live Alerts enabler (`debug.systemui.anim_level`, `debug.systemui.gaussblur_level`, `system_material_blur_enable`). |
| **Matte** | https://github.com/nathanrodrigues2111/matte | nathanrodrigues2111 | 2026-11-14 | 15 | ColorOS 17 notification card solidifier documenting `ScrimUtil.DEBUG_LEVEL` (`debug.systemui.gaussblur_level` values -1..5) on ColorOS 17.0.0.102. |
| **AnimLevel** | https://github.com/Unknown06901/AnimLevel | Unknown06901 | 2026-11-23 | 2 | Dedicated Shizuku/Root setter for `persist.sys.oplus.anim_level` (1/2/3). |
| **ColorOS-Archive-To-Open** | https://github.com/Rove24/ColorOS-Archive-To-Open | Rove24 | 2026-09-29 | 11 | LibXposed API 102 module for ColorOS 17 (Android 17): hooks `AppInfoFeature.isSupportArchingFeature` & `CustomizeFeatureUtils.isExpVersion` (CN vs Global). |
| **OShin** | https://github.com/suqi8/OShin | suqi8 | 2026-12-27 | 1427 | Large-scale ColorOS 16 (+ ColorOS 17 / realme UI 7) Xposed module covering 70+ system apps and 2100+ toggles; docs at https://oshin.mikusignal.top/. |
| **LuckyTool** | https://github.com/luckyzyx/LuckyTool | luckyzyx | 2026-12-29 | 847 | Long-running ColorOS 12–17 Xposed module (YukiHookAPI); docs at https://luckyzyx.gitlab.io/LuckyTool_Doc/. |
| **Oxygen-Customizer** | https://github.com/DHD2280/Oxygen-Customizer | DHD2280 | 2026-12-28 | 462 | Open-source OOS13–16 / ColorOS 17 Xposed customizer; documents KernelSU 3.0+ meta-module (`Mountify`/`Magic Mount`) & LSPosed compatibility. |
| **FrostShade** | https://github.com/MuYuanXing/FrostShade | MuYuanXing | 2026-11-21 | 1 | ColorOS 15/16 LSPosed frosted liquid glass stacked notifications; explicitly notes ColorOS 17 incompatibility for panel hooks. |
| **ColorTweaks** | https://github.com/RainView-ovo/colortweaks | RainView-ovo | 2026-12-14 | 10 | ColorOS 16.0.2 LibXposed API 102 module (`com.oplus.securitypermission`, `com.coloros.codebook`, `com.android.systemui`, `com.android.launcher`). |
| **ColorFeatureEnhance** | https://github.com/Itosang/ColorFeatureEnhance | Itosang | Active (2026) | — | Kotlin/Compose editor + bind-mount Magisk/KernelSU module for `/my_product/etc/extension/com.oplus.app-features.xml` and `com.oplus.oplus-feature.xml`. |
| **BlurEnabler_KernalSU_Module** | https://github.com/BrittoDevForge/BlurEnabler_KernalSU_Module | BrittoDevForge | 2026-12-04 | 1 | KernelSU `post-fs-data.sh` module removing `gauss_blur_disabled` / `pan_view_gauss_blur_disabled` on realme UI 6.0 (RMX3785). |
| **Bye-Blur** | https://github.com/LeanxModulostk/Bye-Blur | LeanxModulostk | 2026-11-14 | 17 | Magisk/KSU module disabling blur properties for performance. |
| **HomeSnap** | https://github.com/mostrowski123/homesnap | mostrowski123 | Active (2026) | — | Rootless Shizuku fix for third-party launcher return-to-home wait delay on ColorOS 17 (`17.0.0.101`, `17.0.2.301`). |
| **Launcher Lag Guard** | https://github.com/fabien0008/launcher-lag-guard | fabien0008 | Active (2026) | — | Accessibility workaround for OPlus Quickstep post-boot task lag (`realmeUI 16.0.5.1010`, `RMX3851`). |
| **fcmfix-coloros** | https://github.com/ByteJuno/fcmfix-coloros | ByteJuno | 2026-12-25 | 186 | LSPosed module fixing blocked Google FCM push on CN ColorOS 16/17. |
| **coogle** | https://github.com/zopulus/coogle | zopulus | 2026-12-30 | 85 | CN ColorOS 17 Google integration module. |
| **Home_Visibility_Fix** | https://github.com/xieincz/Home_Visibility_Fix | xieincz | 2026-10-04 | 15 | ColorOS third-party launcher 1-second wallpaper flash fix. |

---

## 2. Official & Platform Documentation

| Source | URL / Domain | Topic | Notes |
|---|---|---|---|
| **ColorOS Official Site** | https://www.coloros.com/ | ColorOS 17 Living Flow Design, Aurora Engine, Tidal Engine, Fluid Cloud | First-party marketing & architecture overview (launched 2026-09-17). |
| **OPPO Official / Newsroom** | https://www.oppo.com/ | Luminous Rendering Engine, Laminar Flow Engine, Adaptive Scheduling | Official global terminology and claimed percentage improvements. |
| **OPPO Open Platform** | https://open.oppomobile.com/ | Android 17 adaptation guides, Fluid Cloud / Live Updates, Theme Store, `OplusFeatureConfigManager` | Official developer portal. |
| **Android Developers / AOSP** | https://developer.android.com/ · https://android.googlesource.com/ | Android 17 (API 37): `BackgroundBlurDrawable`, `setBackdropRenderEffect()`, `ro.surface_flinger.supports_background_blur` deprecation in 17 QPR2, `RenderEngine` Skia (`GaneshVk`/`GraphiteVk`), WM Shell resizability, lock-free `MessageQueue`, DCL native restrictions. | Authoritative AOSP/SDK source. |
| **realme Official** | https://www.realme.com/ | Bootloader policy, beta rules (locked bootloader requirement), software convergence | Official OEM statements. |
| **KernelSU Official Docs** | https://kernelsu.org/ | GKI patching, Linux 5.15 KMI, meta-module mounting architecture | Primary KernelSU documentation. |

---

## 3. Multilingual Community, Press & Hardware Databases

| Platform / Source | Language | Topics Covered |
|---|---|---|
| **IT之家 (ithome.com), 少数派 (sspai.com), 什么值得买 (smzdm.com), 安兔兔, 爱范儿, 老杳吧** | Simplified Chinese | ColorOS 17 launch (2026-09-17), Living Flow Design, Liquid Acrylic vs Liquid Glass debate, Aurora/Tidal Engine analysis, rollout schedule. |
| **酷安 (Coolapk), Bilibili, 知乎, CSDN, 掘金 (juejin.cn)** | Simplified Chinese | `persist.sys.oplus.anim_level` behavior, blur controversies, `FlexibleTaskController`, `OplusUIFirstManager`, `OplusFeatureConfigManager`. |
| **XDA Forums (xdaforums.com) & Reddit (r/Oppo, r/oneplus, r/Realme)** | English | `OOSHomeDelayFix`, `anim_level` / `gaussblur_level` tweaks, `com.oplus.athena` disabling, cross-region OTA `NO_RF_CALIBRATION_INFO` (Error 71) warning, KernelSU-Next + Zygisk Next/ReZygisk + SUSFS setups. |
| **4PDA (4pda.to)** | Russian | OPlus `resetprop persist.sys.oplus.anim_level` via Termux/root, `setprop debug.systemui.gaussblur_level`, `realme 14x 5G` / `RMX3943` specs & service discussions, LSPosed forks on ColorOS 17. |
| **DeviceInfoHW / Notebookcheck / Nanoreview** | English / Russian | `RMX3943` (`realme 14x 5G` / `realme C75 5G`) hardware specs: MediaTek `MT6835` Dimensity 6300, Arm Mali-G57 MC2, LPDDR4X, UFS 2.2, Linux 5.15 GKI kernel, Mali-G57 compute/shader limits. |
| **Vietnamese Tech Media (vietnamnews.vn, thegioididong.com, nghenhinvietnam.vn, dienthoaihay.vn)** | Vietnamese | ColorOS 17 global rollout, Laminar Flow Engine metrics, realme UI blur/anim tweaks. |
