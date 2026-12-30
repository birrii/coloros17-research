# Modules Matrix — Xposed & KernelSU Compatibility

Detailed technical comparison of ColorOS 17-relevant modules, their privilege models, scopes, dependencies, and limitations.

---

## 1. Xposed / LSPosed Modules

| Module | Package ID | API Requirement | Required Scopes | Maintenance | Known Risks / Limitations for `RMX3943` EU |
|---|---|---|---|---|---|
| **ONextBox** | `com.mi.onextbox` | Root + `libxposed` API 102 | `android`, `com.android.systemui`, `com.android.launcher`, `com.android.settings`, `com.oplus.athena`, `com.oplus.wallpapers`, `com.coloros.smartsidebar`, `com.heytap.quicksearchbox`, `com.oplus.aod` | Very active (Dec 2026) | Primary test target is **CN01** OPPO Find X9 Ultra. Several CN-only hooks won't apply on `EX01`; `SettingsRealmeFeatures` targets realme Settings controllers directly! |
| **ColorOS++ (`ColorOS-Enhance`)** | `io.github.howard_tse.colorosenhance` | Root + `libxposed` API 102 | `com.android.systemui`, `com.android.launcher`, `com.android.settings`, `android` | Very active (Dec 2026) | Desktop/Control Center Liquid Glass marked experimental (power/FPS impact on Mali-G57 MC2); Launcher glass requires `17.6.3`/`17.6.4`. |
| **Status C17** | `dev.puitheme.iosstatusbar` | `libxposed` API 101 (+ optional Root companion) | `com.android.systemui` | Active (v2.1.0, Dec 2026) | Tested primarily on OnePlus 13; status-bar ordering & shade wallpaper remain experimental. Includes SystemUI crash rescue (`5x Vol+`). |
| **ColorTE (`ThemeEnhancer`)** | `io.github.themeenhancer` | `libxposed` API 102 | `com.android.systemui`, `com.android.settings`, `com.android.contacts`, `com.android.mms`, `com.android.incallui`, `com.heytap.browser`, `com.oplus.uxdesign`, `com.heytap.themestore`, `android` | Active (Dec 2026) | Currently tailored around one reference theme on `PYK110_17.0.1.201(CN01)`; `BlurDrawable` + `BannerLiquidRim` concepts are broadly portable. |
| **ColorOS17HomeToolkit** | `io.github.c17hometoolkit` | `libxposed` | `android`, `com.android.launcher` | Active (v1.8.5, 2026) | Only needed if using a 3rd-party launcher (Niagara/Nova); `OplusLauncher` symbols locked to `17.5.5` & `17.6.4` (uses `priorCandidateFor()` + shape validation on unknown versions). |
| **ColorOS-Archive-To-Open** | — | `libxposed` API 102 | `com.android.settings` | Active (Sep 2026) | Specifically fixes Android 17 `EX01` archiving button replacing "Open" in App Info. Directly useful on `RMX3943` EU! |
| **LuckyTool** | `com.luckyzyx.luckytool` | YukiHookAPI / LSPosed | System Framework, SystemUI, Launcher, Settings, 40+ apps | Active (Dec 2026) | Broad ColorOS 12–17 support; per-switch availability depends on exact ColorOS 17 build adaptation. |
| **Oxygen-Customizer** | — | Root + `LSPosed 2.2.0+` | System Framework, SystemUI, Launcher | Active (Beta/Nightly) | Must use **Beta** or **Nightly** for ColorOS 17; Stable stops at OOS14. |
| **ColorOS-FoldMotion** | `me.rk.foldmotion` | LSPosed (legacy Xposed API) | `com.android.launcher` | Active (Dec 2026) | Tested on ColorOS 16.0.7/16.1; `MultiDynamicAnimation` & `OplusLauncherPerfHooks` useful as reference, but `FoldHook` R8 fields need Phase 2 verification for ColorOS 17. |
| **What-Color-OS** | `com.coloros16.liquidglass` | `libxposed` API 102 (+ optional SF module) | `com.android.systemui`, `com.android.launcher` | Active (2026) | Core targets ColorOS 16 (`PJZ110`/`PDEM30`), while `contrib/dreamglass-cos17` documents ColorOS 17 SystemUI `17.99.02` & `Cos17Contract` (`17.3.12`) + `LauncherAnimHook`. |

---

## 2. KernelSU / Root Systemless Modules (Infrastructure & Tweaks)

| Module | Type | Role on `RMX3943` + KernelSU-Next | Notes |
|---|---|---|---|
| **Mountify** / **Magic Mount** / **Hybrid Mount** | KernelSU 3.0+ Meta-Module | **Mandatory** if mounting any `/system`, `/system_ext`, or `/my_product` files under KernelSU-Next 3.0+ | `Oxygen-Customizer` notes `Mountify` (`mountify_mount=2`, `mount_device_name=KSU`) or `Magic Mount` for OPlus devices. |
| **Zygisk Next** (534+) / **ReZygisk** | Zygisk Provider | Required to load LSPosed on KernelSU-Next | Pair with `LSPosed 2.2.0+` / `LSPosed Irena 7280+` / `ReLSPosed 7200+`. |
| **SUSFS** (KernelSU patch + module) | Stealth / Root Hiding | Hides mounts, props, SELinux from banking/DRM checks | Requires kernel-level SUSFS patches in the `5.15` GKI kernel (verify if already compiled into user's KernelSU-Next kernel). |
| **ColorFeatureEnhance** companion | XML `bind mount` module | Recursively mounts `/my_product/etc/extension/*.xml` via `post-fs-data.sh` | Does not use overlayfs; pure `mount --bind`. |
| **BlurEnabler_KernalSU_Module** | `post-fs-data.sh` XML patcher | Dynamically strips blur kill-switches at boot (OTA-safe) | Written for realme UI 6.0; template ideal for `RMX3943` ColorOS 17 once XMLs are inspected. |
| **Bye-Blur** | Prop / blur disabler | Disables blur for battery/FPS | Opposite of blur-unlocker; useful reference for which props turn blur off. |
