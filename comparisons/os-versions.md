# Cross-Version & Cross-Region Comparison

## 1. ColorOS 15 vs. ColorOS 16 vs. ColorOS 17

| Dimension | ColorOS 15 (Android 15) | ColorOS 16 (Android 16) | ColorOS 17 (Android 17 / API 37) |
|---|---|---|---|
| **Rendering / Animation Marketing** | Aurora Engine v1 (Parallel Drawing) | Aurora Engine v2 ("Seamless Architecture") + Star Compiler | **Living Flow Design** + **Luminous Rendering Engine** (Fusion Rendering) + **Laminar Flow / Tidal Engine** ("Memory Background") |
| **Blur / Glass Pipeline** | `BackgroundBlurDrawable` + `OplusRenderEffect` + legacy props | `com.oplus.posteffect` + early AGSL shaders | Native AGSL `DrawableShader` (`uniBDFBitmap`, `ShapeResult`), `BlurDrawable` (`panelBlurRadius`), `ScrimUtil.DEBUG_LEVEL` (`debug.systemui.gaussblur_level`), Android 17 QPR2 `setBackdropRenderEffect()` & removal of `ro.surface_flinger.supports_background_blur` |
| **Brand Convergence (realme / OnePlus)** | realme UI 6.0 / OxygenOS 15 (separate skins, shared OPlus core) | realme UI 7.0 / OxygenOS 16 | Unified **ColorOS 17** rollout across OPPO, OnePlus, and eligible realme devices (while retaining realme Settings controllers like `LaboratorySettingsFragment`) (**Strong evidence**) |
| **Android 17 Platform Shifts** | Pre-API 36 | `API 36` | `API 37`: Native App Archiving (`AppInfoFeature.isSupportArchingFeature`), mandatory $\ge 600\text{dp}$ resizability, lock-free `MessageQueue`, expanded native DCL restrictions |
| **Xposed / Hooking Ecosystem** | Legacy LSPosed / Zygisk | `libxposed` API 101/102 (`OShin`, `What-Color-OS`, `FrostShade`, `ColorOS-FoldMotion`) | Requires **`libxposed` API 101/102** (`LSPosed 2.2.0+` / `Irena 7280+` / `ReLSPosed 7200+`) + `Zygisk Next`/`ReZygisk`. Legacy ColorOS 15/16 SystemUI mods like `FrostShade` break on ColorOS 17! |
| **KernelSU Compatibility** | KSU / KSU-Next | KSU-Next | KSU-Next 3.0+ requires **meta-modules** (`Mountify` / `Magic Mount` / `Hybrid Mount`) to mount `/system` or `/my_product` overlays |

---

## 2. Which Legacy Tweaks Still Work vs. Obsolete

### Still Relevant in ColorOS 17
- `persist.sys.oplus.anim_level` (`1`/`2`/`3`) (**Verified** — `TrueColorOS`, `AnimLevel`, `NukeColoros`).
- `/my_product/etc/extension/com.oplus.app-features.xml` & `com.oplus.oplus-feature.xml` bind-mounts (**Strong evidence** — `ColorFeatureEnhance`, `BlurEnabler`).
- `system_material_blur_enable`, `system_material_stroke_enable`, `animationBlurrySwitch`, `debug.systemui.gaussblur_level`, `debug.systemui.anim_level` (**Verified** — `TrueColorOS`, `Matte`, `NukeColoros`).
- `system_server` unobfuscated WM hooks (`FlexibleTaskController`, `DisplayContentExtImpl`, `OplusAppStartConfirmManager`) (**Verified** — `ColorOS17HomeToolkit`).

### Changed or Obsolete in ColorOS 17
- `ro.surface_flinger.supports_background_blur`: Deprecated/removed in Android 17 QPR2 (**Verified** — [developer.android.com](https://developer.android.com/)).
- ColorOS 15/16 SystemUI notification panel hooks (`FrostShade`, unadapted ColorOS 16 `What-Color-OS` hooks): Broken on ColorOS 17 due to SystemUI `17.x` view & `CardBackgroundView` changes (**Verified** — `FrostShade`, `dreamglass-cos17`).
- Hardcoded `OplusLauncher` obfuscated class names from ColorOS 15/16 (`FoldMotion` 16.1, `17.3.12` vs `17.5.5` vs `17.6.4`): R8 renames obfuscated classes on nearly every minor Launcher OTA (**Verified** — `ColorOS17HomeToolkit`, `Cos17Contract.kt`).
- Legacy LSPosed (`LSPosed/LSPosed` archived): Fails on Android 15–17; must use API 102 forks (**Verified** — `Oxygen-Customizer`).

---

## 3. Regional Firmware Differences: `CN01` vs. `EX01` (`EUEX` / `IN`)

| Aspect | Mainland China (`CN01`) | Global / EU (`EX01` / `EUEX`) — Target `RMX3943` |
|---|---|---|
| **GMS & Assistant** | GMS toggleable, FCM throttled (`fcmfix-coloros` needed), Breeno Assistant & Breeno Feed | Native GMS & FCM, Google Assistant/Gemini, Google Discover |
| **Dialer & Recording** | OPlus Dialer with silent native call recording | Google Phone or restricted regional dialer with recording announcement / disabled |
| **Android 17 App Archiving (`ArchiveToOpen`)** | "Auto free up space" switch defaulted ON (`OplusHibernationSwitchPreferenceController`) | First App Info button replaced by **"Archive"** instead of "Open" (`AppInfoFeature.isSupportArchingFeature`) (**Verified**) |
| **Fluid Cloud & Smart Sidebar** | Deep CN app ecosystem (takeout, ride-hailing, WeChat/Alipay shortcuts) | Global Live Updates / media / O+ Connect |
| **Cross-Flashing Danger** | **NEVER cross-flash `CN01` ↔ `EX01` OTAs blindly:** ColorOS 17 OTAs overwrite `oplusstanvbk` / `my_region`, triggering `NO_RF_CALIBRATION_INFO` (Error 71) and killing cellular/SIM (**Strong evidence** — [xdaforums.com](https://xdaforums.com/)) |
