# `oplus.software.*` & `oplus.hardware.*` Feature Catalogue

Database counts for **non-radio** `oplus.software.*` and `oplus.hardware.*` declarations (including `<oplus-feature>` and `<feature>` in `etc/extension/` and `etc/permissions/`):
- **`RMX3943_C17_EU`:** `48` features (plus `80` radio/telephony features in `my_product/etc/extension/com.oplus.oplus-feature.xml`)
- **`PMX110_C17_CN`:** `295` non-radio features
- **`CPH2767_OOS16_IN`:** `195` non-radio features

## 1. Features Exclusive to `RMX3943` (Absent in Both `PMX110` & `CPH2767`)

Verified `24` non-radio `oplus.software.*` declarations unique to `RMX3943` across the compared flagship builds—overwhelmingly **LightOS / low-RAM / GT-budget overrides**:

| Feature Identifier | Partition / Path | State | Classification |
| :--- | :--- | :--- | :--- |
| `oplus.software.windowanimaiton.light` *(vendor spelling)* | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Animation tier cap (Light window animations) |
| `oplus.software.support_lite_livealert` | `my_stock/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Live Alert Lite mode |
| `oplus.software.view.spring_over_scroller` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Spring overscroll physics (also on `OPLUS_OSSI`) |
| `oplus.software.support_blockable_animation` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Interruptible/blockable window animation |
| `oplus.software.light.preload` | `my_stock/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | LightOS preload policy |
| `oplus.software.pms_light_dexopt` | `my_stock/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | LightOS PackageManager dexopt mode |
| `oplus.software.hans_ab_kill_policy` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | HANS aggressive background AB-kill policy |
| `oplus.software.keep_alive_ext` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Extended keep-alive whitelist rule |
| `oplus.software.multiapp_max_open_number_limited` | `my_stock/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Caps concurrent Multi-App instances |
| `oplus.software.multiuser_entry_disabled` | `my_stock/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Hides multi-user switcher UI |
| `oplus.software.support.gt.mode` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | realme GT performance toggle |
| `oplus.software.ai_outdoor_mode` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Outdoor display/audio boost mode |
| `oplus.software.enable_aiengine_v2` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | AI Engine v2 |
| `oplus.software.level_protect_support` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Feature-level protection guard |
| `oplus.software.settings.preinflate_view_scene` | `my_stock/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Settings view pre-inflation optimization |
| `oplus.software.preload.camera` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Camera preloading |
| `oplus.software.camera.control.preview` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Camera preview control hook |
| `oplus.software.enable_process_preload` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Process preload flag |
| `oplus.software.key_quickoperate_torch` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Hardware key quick-torch gesture |
| `oplus.software.notify_wellbeing` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Wellbeing notification hook |
| `oplus.software.olc_crop` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | OLC crash log crop |
| `oplus.software.power_screen_on_ux` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Screen-on UX power optimization |
| `oplus.software.sensor.collect_sensor_usage_v2` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Sensor usage telemetry v2 |
| `oplus.software.support_quick_launchapp` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` | Quick-launch app gesture |

*(Note: `RMX3943` `my_stock/etc/extension/com.oplus.oplus-feature.xml` also explicitly declares `<unavailable-oplus-feature name="os.tool.midas"/>`, whereas `PMX110` enables `os.tool.midas` and its sub-daemons.)*

## 2. Shared Cross-Tier Capabilities on `RMX3943` & Flagships

Verified `enabled` across `RMX3943`, `PMX110`, and `CPH2767`:
- `oplus.software.adaptive_smooth_animation` (`my_product` & `my_stock`)
- `oplus.software.flexible_freeform.support` (`my_product`)
- `oplus.software.pocketstudio.support` (`my_product`)

## 3. Major Flagship Capabilities Missing from `RMX3943` (`etc/extension` + `etc/permissions`)

*(Caveat: `oplus_dump` lacks `my_product/etc/permissions/`, so permission-partition declarations on `RMX3943` remain uninspected unless present in `etc/extension/`.)*

Verified `110+` capabilities declared in **both `PMX110` (C17) and `CPH2767` (OOS16)** absent from `RMX3943` `etc/extension/`:
- **Fluid Cloud & Motion:** `oplus.software.support_fluid_entry`, `oplus.software.fluid_replace_ntf`, `oplus.software.scroll.animation_opt`, `oplus.software.systemui.navbar_pick_color`, `oplus.software.flexible_exchange_animation` (`PMX110`), `oplus.software.starting_window_app_snapshot_support`
- **Memory & Preload:** `oplus.software.memory_nirvana.enable` (note: `RMX3943` DOES have `sys_custom_memory_nirvana_config.xml` & `sys_memory_nirvana_config.xml`!), `oplus.software.osense.compress.enable`, `oplus.software.alwaysalive.enable`, `oplus.software.parallel_preload`, `oplus.software.next_preload`, `oplus.software.activity_preload`, `oplus.software.oguard.enable` (Note: `oplus.software.vip_preload` IS present in `RMX3943` `my_stock/etc/extension/com.oplus.oplus-feature.xml`.)
- **Display & AOD:** `oplus.software.display.aod_support`, `oplus.software.display.aod_prevent_burn_support`, `oplus.software.display.autobrightctl_animation_support`, `oplus.software.display.adfr_v32_lp`, `oplus.software.display.colormode_support`, `oplus.software.display.dynamic_fps_switch`, `oplus.software.display.refreshrate_default_smart`, `oplus.software.display.wcg_2.0_support`
- **Haptics & Audio:** `oplus.hardware.vibrator_oplus_v1`, `oplus.hardware.vibrator_xlinear_type`, `oplus.software.vibrator_lmvibrator`, `oplus.software.vibrator_richctap`, `oplus.software.spatializer_speaker`
- **AON & AI:** `oplus.hardware.aon_enable`, `oplus.software.aon_enable`, `oplus.software.directservice.finger_flashnotes_enable` (`PMX110` & `CPH2767`!), `oplus.software.pcconnect.support`
