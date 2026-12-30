# Unresolved Technical Questions (Queued for Phase 2)

The following questions cannot be answered reliably from public internet sources alone and require read-only inspection of `RMX3943_17.0.0.110(EX01)` firmware/APKs in Phase 2:

## 1. Device Capability & Tier Baseline (`RMX3943_17.0.0.110(EX01)`)
1. **[RESOLVED via `prop.txt`]:** Stock values confirmed: `persist.sys.oplus.anim_level=3`, `sys.oplus.anim_level=1`, `sys.oplus.device_level=3`, `persist.sys.oplus.platformlevel=c:2,g:2`, `ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.vendor.oplus.config.go=true`, `ro.oplus.gaussianlevel=1`, `ro.oplus.display.disable.volume_blur=1`, `ro.surface_flinger.supports_background_blur=1`, `ro.soc.model=MT6835`, `debug.renderengine.graphite=false`.
2. **[RESOLVED via `oplus_dump`]:** `/my_product/etc/extension/` and `/my_stock/etc/extension/` XMLs verified: `gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `disable_volume_blur`, `wallpaper_blur=0`, `light_os`, `kg_light_os_level=2`, `home_gesture_light_animation`, `windowanimaiton.light`, `light_weight_os`, `OVERLAY_DISABLED`, `athena.kill.light.os`. *Remaining:* inspect `/my_region/etc/extension/` and `/my_product/overlay/` + `/my_stock/overlay/` RRO APKs (not included in `oplus_dump`).
3. What `Settings.System` / `Settings.Secure` defaults (`system_material_blur_enable`, `system_material_stroke_enable`, `animationBlurrySwitch`, `qs_settings_fluid_glass_switch`) are present out-of-the-box?

## 2. Animation & `OplusLauncher` (`com.android.launcher`) Internals
4. What is the exact `versionCode` and `versionName` of `com.android.launcher` in `RMX3943_17.0.0.110(EX01)` (e.g., `17.3.x`, `17.5.5`, `17.6.4`, or a realme `light_weight_os` variant)?
5. How does `OplusLauncher` branch on `com.android.launcher.light_weight_os`, `com.android.launcher.OVERLAY_DISABLED`, and `com.android.launcher.home_gesture_light_animation` — and are `CustomRectFSpringAnim`, `LauncherContentAnimManager`, `AbsAnimation`, `MultiDynamicAnimation`, `OplusUIFirstManager`, and `ChoreographerExtImpl` present/unobfuscated?
6. What default spring stiffness/damping tables does `CustomRectFSpringAnim.setAnimParamByType` select when `light_weight_os` / `anim_level=3` is active vs `anim_level=1`?
7. Does `OplusLauncher` on `RMX3943` include `com.oplus.posteffect.agsl.DrawableShader` / `com.oplus.posteffect.drawable.b` (inline RenderNode blur) or strip them under `GDPR_realme-Light`?

## 3. Visual Effects & RenderEngine
8. Does `com.android.systemui` on `RMX3943_17.0.0.110(EX01)` still contain `com.oplus.posteffect.agsl.BlurDrawableShaderBaseStringKt`, `com.oplus.posteffect.BlurDrawable`, `OplusRenderEffect`, and `OplusMultiLayerBlurManager` under `light_os` / `kg_light_os_level=2`, or are some classes omitted from the `GDPR_realme-Light` build?
9. Which RenderEngine backend (`SkiaGL` vs `GaneshVk` vs `GraphiteVk`) is active when `debug.renderengine.backend=[]` and `debug.renderengine.graphite=false`, and does `/odm/etc/precache/com.android.systemui/oplus_precache_configs.json` exist?
10. What is the actual frame-time (`dumpsys gfxinfo` / SurfaceFlinger latency) and thermal impact of clearing `gauss_blur_disabled` + `pan_view_gauss_blur_disabled` + `disable_volume_blur` on Mali-G57 MC2 at `720x1604` 120Hz?

## 4. System Services, Theme Engine & KernelSU-Next Environment
11. Since `my_heytap` is `empty` (`version_stub`) in `prop.txt`, does `RMX3943` `EX01` ship `com.heytap.themestore` / `com.oplus.themestore` at all, or only `com.oplus.uxdesign`?
12. What is the exact `versionCode` of `com.oplus.athena` on `RMX3943_17.0.0.110(EX01)`, and how does `athena.kill.light.os` modify `sys_athena_custom_config_list.xml` behavior?
13. Which realme-specific packages (`com.realme.wellbeing`, `com.oplus.heartrate.detect`, `com.oplus.exsystemservice`) and Settings controllers (`LaboratorySettingsFragment`) exist in `RMX3943` `EX01`?
14. Does enabling `ro.oplus.osense.uaf_multi_rtg_enable` / `uaf_vip_binder_enable` or `sys.oplus.hmbird.manager.enable` have kernel/BPF support in the stock `MT6835` 5.15 kernel, and which KernelSU-Next / SUSFS / meta-module versions are running?
