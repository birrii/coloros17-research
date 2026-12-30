# Modding Opportunities — Prioritized for `RMX3943_17.0.0.110(EX01)`

Opportunities are ranked by **impact-to-risk ratio** for a KernelSU-Next-rooted `realme 14x 5G` (`RMX3943` EU, Dimensity 6300 / Mali-G57 MC2, HD+ 120Hz LCD).

---

## Tier 1 — High Impact, Low Risk, KernelSU-Native (No Xposed Required Initially)

### 1. Dynamic `my_product` + `my_stock` XML Capability Patching (`oplus_dump` Verified)
- **Mechanism:** Use a KernelSU-Next `post-fs-data.sh` bind-mount (plus a KSU 3.0+ meta-module like `Mountify` or `Magic Mount`) to dynamically patch **both** `/my_product/etc/extension/*.xml` and `/my_stock/etc/extension/*.xml` in RAM (OTA-safe).
- **Exact Verified Kill-Switches to Test/Strip on `RMX3943`:**
  - *Blur:* `com.android.systemui.gauss_blur_disabled`, `com.android.systemui.pan_view_gauss_blur_disabled`, `com.android.systemui.disable_volume_blur`, `com.oplus.wallpapers.wallpaper_blur=0`, `com.android.systemui.disable_clock_crop_mix_color=true`.
  - *LightOS Animation Caps:* `com.android.launcher.home_gesture_light_animation`, `oplus.software.windowanimaiton.light`, `com.android.launcher.light_weight_os`, `com.android.launcher.OVERLAY_DISABLED`, `com.android.systemui.light_os`, `com.android.systemui.kg_light_os_level=2`, `oplus.software.support_lite_livealert`.
  - *Caution:* Keep `os.personalization.theme.inspiration_aod.disable=true` (IPS LCD panel).

### 2. Persistent `resetprop` Tier & Scheduling Overrides (`prop.txt` Verified)
- **Mechanism:** Use KernelSU `resetprop` + boot `service.sh`:
  - Override `persist.sys.oplus.anim_level=1` (stock is `3`), `sys.oplus.device_level=1` (stock `3`), `persist.sys.oplus.platformlevel=c:1,g:1` (stock `c:2,g:2`), `ro.oplus.display.disable.volume_blur=0` (stock `1`), and test `ro.oplus.lightos=false` / `ro.oplus.os_type` carefully.
  - Tune `debug.systemui.gaussblur_level` (`1`/`2` for panel blur vs `3`/`4`/`5` matte if 120Hz stutters), `system_material_blur_enable`, `system_material_stroke_enable`, `debug.systemui.anim_level`, and `animationBlurrySwitch`.
  - Investigate `ro.oplus.osense.uaf_multi_rtg_enable` / `uaf_vip_binder_enable` (stock `false`) and `debug.renderengine.graphite` (stock `false`) in Phase 2 benchmarks.

---

## Tier 2 — High Impact, Medium Complexity (Modern Xposed / `libxposed` API 102)

*(Requires `Zygisk Next` or `ReZygisk` + `LSPosed 2.2.0+` / `Irena` / `ReLSPosed` + anti-bootloop protection such as `c17-statusbar`'s `boot-rescue.sh`)*

### 3. Precision Spring Physics & Parallel Launch Tuning (`com.android.launcher`)
- **Mechanism:** Port `LauncherAnimHook.kt` (`CustomRectFSpringAnim` 8-field stiffness/damping, `LauncherContentAnimManager` fade duration, `AbsAnimation.getScaledStiffness`) and `MultiDynamicAnimation` rate control / `ParallelLaunchUnlocker` (`MultiOpenPreStartHelper`, `IconSurfacePool`) after verifying `RMX3943` `OplusLauncher` symbols offline via `find_launcher_symbols.py`.
- **Why High-Value:** Pure CPU/matrix smoothness upgrade with near-zero Mali-G57 MC2 GPU penalty—unlocking flagship motion feel even if heavy blurs are kept light.

### 4. Launcher UI-Thread Telemetry & Log Overhead Elimination
- **Mechanism:** Port `OplusLauncherPerfHooks.java` (`OplusUIFirstManager.setBinderThreadUxFlag`, `ChoreographerExtImpl.recordSkippedFrames`/`traceFrameInfo`, `TransitionJankTracker`, `AppLaunchRespondTracker`, `OplusFileLog`, `DebugLogPUtils`) verified for `RMX3943`'s `OplusLauncher` build.
- **Why High-Value:** Eliminates `/proc` `ErrnoException` + `WalkStack` storms and synchronous Binder/statsd writes on Cortex-A76/A55 cores.

### 5. Surgical `Athena` Protection & EU App-Archiving Removal
- **Mechanism:**
  - Install `ColorOS-Archive-To-Open` (`com.android.settings`) to restore "Open" over "Archive" on `EX01` App Info pages (**ready out of the box**).
  - Adapt `ONextBox`'s `AthenaPolicyHooker` (`com.oplus.athena`) to protect critical background/VPN/foreground-service apps from `swipeup_forcestop_clear` without disabling Athena globally.

### 6. Native-Pipeline `SoftLight` / `BlurDrawable` Glass Toning
- **Mechanism:** Prefer `ONextBox`'s `SoftLightGlassHooker` (modifying ColorOS's own `com.oplus.posteffect.agsl.DrawableShader` uniforms with `uniBDFBitmap`) or `ThemeEnhancer`'s `BlurDrawable` (`panelBlurRadius`) over continuous full-screen capture-based 7-tap shaders (`BannerLiquidRim` / `HardwareBackdropBlur`).
- **Why:** Reuses SurfaceFlinger's existing backdrop pass without extra `ImageReader` + `HardwareBuffer` copies on LPDDR4X.

### 7. Third-Party Launcher Continuity (If Not Using Stock Launcher)
- **Mechanism:** Adapt `ColorOS17HomeToolkit` (`system_server` unobfuscated hooks + `find_launcher_symbols.py` generated `LauncherSymbols` row for `RMX3943`'s `OplusLauncher`) to restore `MultiTriggerPanelView`, landscape floating-window transitions, and 0ms return-to-home visibility.

---

## Tier 3 — Low Priority / Discouraged on `RMX3943`

- **Panoramic AOD (`Setting_AodState=2`):** Physically unsuitable for IPS LCD (keeps backlight on).
- **Binary SurfaceFlinger Trampoline (`libdisplayppex.so`):** High bootloop/maintenance risk across OTAs when `DrawableShader` + `debug.systemui.gaussblur_level` already expose SystemUI/Launcher tuning.
- **Full-Screen 7-Tap Dispersion Capture Glass (`What-Color-OS` capture mode):** Likely to cause frame drops and thermal blur throttling on Mali-G57 MC2 + LPDDR4X.
