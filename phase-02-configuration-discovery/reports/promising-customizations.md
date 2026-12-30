# Promising Customization Targets for `RMX3943` (Phase 02 Evidence-Based Assessment)

> [!CAUTION]
> **Research Only — No Modifications Applied.** Do not blindly deploy modules (`Blurnie` writes conflicting duplicate `persist.sys.oplus.anim_level=1` and `=2` lines plus `disable_window_blurs=1` in its `system.prop`). Any future Phase 3 testing should isolate changes cleanly via KernelSU-Next bind mounts or reversible `debug.*` / `settings` commands after backing up stock state.

## 1. Non-Destructive / Ephemeral ColorOS 17 Testing Vector (`TrueColorOS` + `Matte` Pattern)

Because `RMX3943` already reports `ro.surface_flinger.supports_background_blur=1`, `sys.oplus.support_blur=1`, `sys.oplus.live_blur=1`, `qs_deform_enable=true`, and `ro.oplus.fusionlight=true`, the core blur/shader framework may exist in SystemUI even under LightOS (`HYPOTHESIS` / `INFERRED`, blocked at runtime by feature flags + `gaussblur_level`):

| Target Surface | Mechanism Observed in C17 Tooling | Exact Keys / Values | Expected Scope & Caveats |
| :--- | :--- | :--- | :--- |
| **Control Center & Live Blur Test** | `Settings.System` + SystemUI startup prop (`TrueColorOS`) | `system_material_blur_enable=1`, `animationBlurrySwitch=1`, `system_material_stroke_enable=1`, `debug.systemui.gaussblur_level=1` (+ `am crash com.android.systemui`) | Temporary (`debug.*` resets on reboot); likely still partially gated if `gauss_blur_disabled` / `light_os` take precedence over `ScrimUtil.DEBUG_LEVEL`. |
| **Matte Solid Notification Fix** | SystemUI `ScrimUtil.DEBUG_LEVEL` (`Matte`) | `debug.systemui.gaussblur_level=3` (`3`=Dark, `4`=Grey, `5`=Light) | Useful if enabling blur causes unreadable white-on-grey banners on `RMX3943`'s LCD screen. |
| **Launcher & Full Blur Unlock (Requires Root / KSU Overlay)** | KernelSU bind-mount replacement of `/my_product/etc/extension/` & `/my_stock/etc/extension/` | Remove `gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `disable_volume_blur`, `light_os`, `OVERLAY_DISABLED`, `light_weight_os`, `home_gesture_light_animation`; flip `os_version_type` to `FULL_WEIGHT`, `wallpaper_blur=1`, `kg_light_os_level=0`, add `DEVICE_LEVEL_HIGH` (matching `PMX110`/`Blurnie`), plus `ro.oplus.gaussianlevel=3`, `ro.oplus.display.disable.volume_blur=0`, `ro.oplus.os_type=full`, `ro.oplus.lightos=false` | Removing LightOS XML flags together *alongside* setting `anim_level=1` avoids the split-state visual glitches observed when only changing `persist.sys.oplus.anim_level=1`. Watch GPU frame times on Mali-G57 MC2 (`debug.renderengine.graphite=false`). |

## 2. Subsystem Feature Unlock Candidates Discovered in Diff vs `PMX110`

- **SmartSidebar / Gallery / Assistant Feature Caps:** Removing `light_os_level=2` / `light_os` on `com.oplus.smartsidebar`, `com.oplus.floatassistant`, `com.oplus.oassist`, `os.graphic.gallery` (if full resources exist inside the shipped APKs).
- **Screen Recorder FPS Cap:** `RMX3943` enforces `com.oplus.screenrecorder.frame_rate_limit=30` and `dynamic_frame_rate_limit=30`; absent on `PMX110` and `CPH2767` (hardware encoder capability permitting).
- **DeepThinker & Memory Nirvana:** Compare `sys_custom_memory_nirvana_config.xml` and `oplus.software.memory_nirvana.enable` (`RMX3943` already carries Nirvana XMLs and `10GB` NAND swap).
- **What NOT to Target on `RMX3943`:** Panoramic/All-Day AMOLED AOD (`os.personalization.theme.inspiration_aod.disable=true` protects the `720x1604` IPS LCD backlight from continuous power draw), ADFR/LTPO `vrr.adfr`, AON NPU camera gestures (`MT6835` lacks AON ISP), and `sys_graphic_enhancement_config.json` frame-interpolation chip features.
