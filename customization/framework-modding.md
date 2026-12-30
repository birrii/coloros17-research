# Framework-Level Modding — KernelSU-Next & Modern Xposed on ColorOS 17

## 1. Root & Module Mounting Stack (KernelSU-Next)

Target device uses **KernelSU-Next** on Android 17 (API 37). Based on `Oxygen-Customizer` (`beta` branch README) and KernelSU 3.0+ documentation (**Verified**):

1. **Meta-Module Requirement (KernelSU / KernelSU-Next 3.0+):**
   - KernelSU 3.0+ no longer mounts module files into `/system` / `/my_product` natively; a **meta-module** is required for any systemless overlay or file replacement (**Verified** — [Oxygen-Customizer](https://github.com/DHD2280/Oxygen-Customizer)).
   - Recommended meta-modules for OPlus ROMs:
     - **Mountify** (`backslashxx/mountify`) — configure `mountify_mount = 2`, `mount_device_name = KSU`, and `mountify_custom_umount = 2` (for SUSFS 2.0.0+) or `1` (older SUSFS).
     - **Magic Mount** (`7a72/meta-magic_mount`) — zero user configuration required.
     - **Hybrid Mount** (`Hybrid-Mount/meta-hybrid_mount`).
   - *Note:* In KernelSU Manager, `Unmount modules` can break modules targeting SystemUI/framework unless configured via meta-module (`Oxygen-Customizer` README).
2. **Zygisk Injection Layer:**
   - KernelSU-Next requires a standalone Zygisk module: **Zygisk Next** (534+) or **ReZygisk** (CI) (**Verified** — `Oxygen-Customizer`, [kernelsu.org](https://kernelsu.org/)).
3. **Xposed / LSPosed Compatibility on Android 17 / ColorOS 17:**
   - Legacy `LSPosed` (upstream archived) only works up to OxygenOS/ColorOS 14.
   - ColorOS 17 (API 37) requires **LSPosed 2.2.0+** / **LSPosed IT** / **LSPosed Irena (7280+)** / **ReLSPosed (7200+)** supporting **`libxposed` API 101 / 102** (**Verified** — `ONextBox`, `ThemeEnhancer`, `ColorOS-Archive-To-Open`, `c17-statusbar`, `Oxygen-Customizer`).
   - *Hook Entry Timing Nuance (`ColorOS17HomeToolkit`):* In modern LSPosed, `handleLoadPackage` / `onPackageReady` fires *before* `Application.attach`, whereas older hooks expecting `Application.attach` in `handleLoadPackage` could miss initialization unless hooked via `Application.attach` + `Instrumentation.callApplicationOnCreate` inside `onPackageReady`.

---

## 2. `system_server` (`android` Scope) Hooking Opportunities

Unlike `OplusLauncher` (`com.android.launcher`) or `Athena`, OPlus classes in `system_server` are **unobfuscated**, making them durable targets across OTA patches (**Verified** — `ColorOS17HomeToolkit`, `ONextBox`):

| Target Class | Methods / Hooks | Purpose | Source |
|---|---|---|---|
| `com.android.server.wm.FlexibleTaskController` | `isFixRotationLandScapeRecentToFlexible`, `shouldApplyFixedRotationForNonTopVisibleActivity`, `applyFixedRotationIfNeeded` | 3rd-party Home fixed rotation & floating-window transitions | `ColorOS17HomeToolkit` |
| `DisplayContentExtImpl` | `isLauncherActivity` | Seamless `FixedRotationTransform` for 3rd-party Home | `ColorOS17HomeToolkit` |
| `OplusAppStartConfirmManager` | `checkStartActivityForConfirm` | Bypass "App A wants to open App B" prompt from Home | `ColorOS17HomeToolkit` |
| `com.android.server.wm.FloatHandleController` / `FloatHandleView` | `getMovingEdgeLimit`, visibility/bar hooks | Floating window handle bar styling & safe insets | `ONextBox` |
| `android.content.res.OplusBaseFile` & `OplusThemeResources` | `rejectTheme(IResourcesImplExt, String)`, `checkUpdate()` | Prevent dark mode / system from rejecting custom themes | `ONextBox` |
| `com.oplus.theme.OplusThirdPartUtil` | `getDefaultTheme(int)` | Theme presence check | `ONextBox` |
| `com.android.server.wm.ActivityTaskManagerService` | `onSystemReady` | Early system-context attachment | `ColorOS17HomeToolkit` |
| `DesktopWallpaperServerHook` (in `system_server`) | Wallpaper reset interception | Prevent background trial-theme wallpaper reset | `ThemeEnhancer` |

---

## 3. Feature Manager Hooking (`OplusFeatureConfigManager`)

- Class: `com.oplus.content.OplusFeatureConfigManager` (`hasFeature(String)`).
- While XML bind-mounts (`ColorFeatureEnhance`) modify feature declarations before boot, Xposed hooks on `OplusFeatureConfigManager.hasFeature(...)` or package-specific feature helpers (such as `AppInfoFeature.isSupportArchingFeature()` in `com.android.settings`, or `AppFeatureUtil` in `com.oplus.wallpapers`) allow **per-process, reversible, OTA-safe** overrides without touching system files (**Verified** — `ColorOS-Archive-To-Open`, `ONextBox`).

---

## 4. Safety & Crash Recovery Patterns Observed in ColorOS 17 Modules

Because Android 17 + ColorOS 17 SystemUI/framework changes can trigger bootloops if a hook crashes `system_server` or `com.android.systemui`:
- **`c17-statusbar` "SystemUI Anti-Crash" (`boot-rescue.sh`):** Monitors volume-up key (5 short presses within 5 seconds during boot animation) to reset SystemUI user data cleanly (**Verified**).
- **`ONextBox` Hot-Reload & Safe Mode (`SafeModePolicy`, `HotReloadLifecycle`):** Detaches `RenderNode`/hook state cleanly without restarting SystemUI and blocks hooks automatically under safe mode (**Verified**).
- **`ColorOS17HomeToolkit` `SymbolShapePolicy`:** Validates field/method types and `Modifier.isStatic` via `Class.forName(..., initialize=false, ...)` *before* installing any hook; skips broken hook groups instead of crashing the host (**Verified**).
