# Cross-Tier Comparison: Budget LightOS vs Flagship ColorOS 17

Compares `RMX3943` (`realme 14x 5G`, `MT6835`, `8GB`, `720x1604` LCD, ColorOS 17 `17.0.0.110` EU) against flagship `PMX110` (`OPPO Find X10 Pro Max`, `MT6995`, ColorOS 17 `17.0.0.109` CN) and `CPH2767` (`OnePlus 15R`, `SM8845`, OxygenOS 16 `16.0.10.500` IN).

## 1. Tier Classification Matrix

| Dimension | `RMX3943` (Budget / `C_series`) | `PMX110` (Flagship / `Find_series`) | `CPH2767` (Performance Flagship / `OnePlus_Ace_Series`) |
| :--- | :--- | :--- | :--- |
| **`ro.oplus.os_type`** | `light_low` | `full` | `full` |
| **`ro.oplus.lightos`** | `true` | Absent (`false` implied) | Absent (`false` implied) |
| **`ro.oplus.image.my_stock.type`** | `GDPR_realme-Light` | `domestic_OPPO` | `export_OnePlus` |
| **`ro.vendor.oplus.config.go`** | `true` | Absent | Absent |
| **`persist.sys.oplus.anim_level`** | `3` (runtime prop) | `1` (`my_product/build.prop`) | `1` (`my_product/build.prop`) |
| **`sys.oplus.device_level` / `platformlevel`** | `3` / `c:2,g:2` | N/A | N/A |
| **`ro.oplus.ltw.ability_level`** | `light` | `full` | N/A |
| **Non-radio `oplus.software`/`hardware` count** | `48` | `295` | `195` |
| **Launcher Mode** | `light_weight_os` + `OVERLAY_DISABLED` + `home_gesture_light_animation` | Full launcher + `INDICATOR_BREENO_ENTRY_ENABLE` | Full launcher (`DEFAULT_DRAWER_MODE`) |
| **Wallpaper Tier** | `LIGHT_WEIGHT` + `LIGHT_WEIGHT_OS_FUNC` + `wallpaper_blur=0` | `FULL_WEIGHT` + `3d_wallpaper` + `weather_mountain_wallpaper` + `ai_camera_movement` + `home_page_reflection_effect` | `FULL_WEIGHT` + `livephoto_wallpaper` + `home_page_reflection_effect` |

## 2. Software Restrictions vs Hardware Limitations on `RMX3943`

### Hardware-Dependent Restrictions (Do NOT Expect Software Toggles to Reproduce Flagship Behavior)
1. **720×1604 IPS LCD Display (`ro.oplus.display.screenSizeInches.primary=6.67`):**
   - Lacks AMOLED hardware; thus `oplus.software.display.aod_support`, `oplus.software.display.aod_prevent_burn_support`, `com.oplus.systemui.panoramic_aod.enable`, `os.personalization.theme.inspiration_aod.disable=true`, `persist.oplus.display.vrr.adfr`, and `oplus.hardware.display.highfrequency_pwm` reflect real panel differences (alongside `lcd_cabc_mode=3`). Even if AOD keys are flipped via `TrueColorOS`, LCD AOD drains battery without pixel-level self-emission.
2. **Dimensity 6300 (`MT6835` / Mali-G57 MC2 GPU) & `debug.renderengine.graphite=false`:**
   - Limited GPU fill-rate compared to `MT6995` / `SM8845`. Multi-pass full-screen live Gaussian blur + AGSL `OpticsEffect` + `InnerShadowEffect` on notifications and shade will impose measurable GPU bandwidth and frame-time cost (`ro.oplus.bufferqueue.count_minus1=1`).
3. **Missing Dedicated Sensor/Actuator Hardware (`PMX110`/`CPH2767`):**
   - Absent on `RMX3943`: linear X-axis motor (`oplus.hardware.vibrator_xlinear_type`), IR blaster (`oplus.hardware.type.rear_IR`), AON always-on NPU/camera (`oplus.hardware.aon_enable`), wireless reverse charging (`oplus.hardware.wired_reverse_charging`).

### Purely Software / Policy Restrictions (`LightOS` Gating Despite `8GB` RAM & `sys.oplus.high_end_device=true`)
1. **Gaussian Blur Kill-Switches (`gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `disable_volume_blur`, `wallpaper_blur=0`):** Explicitly disabled in `my_product` XML even though `ro.surface_flinger.supports_background_blur=1`, `sys.oplus.support_blur=1`, and `sys.oplus.live_blur=1` exist on the device!
2. **Launcher & Motion Gating (`light_weight_os`, `OVERLAY_DISABLED`, `home_gesture_light_animation`, `oplus.software.windowanimaiton.light`):** Deliberately switches Launcher and WindowManager animations to simplified LightOS curves.
3. **App Subsystem LightOS Caps (`light_os_level=2` across SmartSidebar, OAssist, Gallery, MagicStudio, RiderMode=`4`):** Software feature pruning independent of RAM (`8GB` matches `PMX110`'s base `8-0.7` snapshot tier!).
4. **Disabled Preload & Background Services:** `hmbird.manager.enable=0` and `oplus.software.memory_nirvana.enable` omitted from `com.oplus.oplus-feature.xml` even though `sys_custom_memory_nirvana_config.xml` and `ro.sys.oplus.hmbird_bpf.version=2` exist on disk.
5. **Dual Render Flag (`qs_deform_enable=true`, `ro.oplus.fusionlight=true`):** Proves `RMX3943` actually retains select ColorOS 17 motion/deformation codepaths inside its `SystemUI` APK despite the `LightOS` profile!
