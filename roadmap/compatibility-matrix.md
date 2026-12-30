# Compatibility Matrix — `RMX3943_17.0.0.110(EX01)` & ColorOS 17

| Stack / Tool / Module | Compatibility with ColorOS 17 (API 37) | Compatibility with `RMX3943` EU (`EX01`) | Prerequisites & Caveats |
|---|---|---|---|
| **KernelSU-Next (3.0+)** | **Supported** (GKI 5.15 / custom kernel) | **User's Active Environment** | Needs a **meta-module** (`Mountify`, `Magic Mount`, or `Hybrid Mount`) for `/system` / `/my_product` mounts. |
| **Zygisk Next (534+) / ReZygisk (CI)** | **Supported** | **Required for Xposed** | Needed because KernelSU-Next has no built-in Zygisk. |
| **LSPosed 2.2.0+ / Irena (7280+) / ReLSPosed (7200+)** | **Supported (`libxposed` API 101/102)** | **Expected Compatible** | Legacy upstream `LSPosed/LSPosed` is **incompatible** with ColorOS 15–17. |
| **ColorOS-Archive-To-Open** | **Verified ColorOS 17 (API 37)** | **High (`EX01` target)** | Hooks `AppInfoFeature.isSupportArchingFeature` in `com.android.settings`. |
| **Status C17 (`c17-statusbar` v2.1.0)** | **Verified ColorOS 17 (`API 101`)** | **Medium–High** | Primarily tested on OnePlus 13 (`CN01`); includes 5x Vol-Up SystemUI crash rescue. |
| **ColorOS++ (`ColorOS-Enhance` v1.34.2 / v1.34.6)** | **Verified ColorOS 17 (`API 102`)** | **Medium–High** | Desktop glass targets Launcher `17.6.3`/`17.6.4`; Fluid Cloud tint limited to `PLG110`; disable experimental glass if Mali-G57 MC2 lags. |
| **ONextBox** | **Verified ColorOS 17 (`API 102`)** | **Partial (CN01 primary)** | Includes `SettingsRealmeFeatures` (directly relevant!), `SoftLight*`, `AthenaPolicyHooker`; CN-specific hooks (Breeno/Wallet/eSIM) may be irrelevant or skip cleanly on `EX01`. |
| **ColorTE (`ThemeEnhancer`)** | **Verified ColorOS 17 (`API 102`)** | **Partial** | Hard-tuned to a specific CN theme on `PYK110_17.0.1.201(CN01)`; `BlurDrawable` & theme-lock concepts applicable. |
| **LuckyTool** | **ColorOS 12–17** | **Medium** | Switch availability varies per exact ColorOS 17 sub-version; test per switch. |
| **Oxygen-Customizer (Beta / Nightly)** | **Supported (Beta/Nightly only)** | **Medium** | Stable variant only supports up to OOS14; must use Beta/Nightly. |
| **ColorOS17HomeToolkit** | **Verified `OplusLauncher` 17.5.5 / 17.6.4** | **Verify `versionCode` first** | `system_server` hooks unobfuscated; `OplusLauncher` hooks require matching `versionCode` or running `find_launcher_symbols.py` in Phase 2. |
| **TrueColorOS / NukeColoros / Matte / AnimLevel** | **Verified ColorOS 17** | **High** | Rootless/Root prop & Settings toggles; Panoramic AOD in `TrueColorOS` should **not** be enabled on `RMX3943` IPS LCD. |
| **ColorFeatureEnhance / BlurEnabler KSU** | **Template valid for ColorOS 17** | **High (Bind-mount)** | Do not flash `BlurEnabler` XMLs blindly from RMX3785; extract `RMX3943`'s own `/my_product/etc/extension/*.xml` first. |
| **ColorOS-FoldMotion / What-Color-OS (core)** | **Built for ColorOS 16** | **Reference / Needs porting** | `OplusLauncher` R8 names & SystemUI classes changed in ColorOS 17 (`dreamglass-cos17` documents ColorOS 17 port). |
| **FrostShade** | **Incompatible with ColorOS 17** | **Incompatible** | Author explicitly confirms settings-UI-only on ColorOS 17. |
| **CN01 OTA / Cross-Region Flash** | **Dangerous** | **Incompatible / Brick Risk** | Causes `NO_RF_CALIBRATION_INFO` (Error 71) on ColorOS 17 cross-flashes. |
