# Hidden Features Catalogue (`app_feature` & Switch Flags)

All identifiers below are directly extracted from `<extend_features>`, `<settings_provider_config>`, and verified modding sources stored in [coloros17.db](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/database/coloros17.db).

## 1. Visual Effects, Blur & LightOS Gating Switches

| Identifier | Type | `RMX3943` (`my_product` / `my_stock`) | `PMX110` (C17 Flagship) | `OPLUS_OSSI` (C15 LightOS) | Purpose / Behavior | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `com.android.systemui.gauss_blur_disabled` | `app_feature` | Declared (`my_product/etc/extension/com.oplus.app-features.xml`) | Absent | Declared | Kill-switch disabling real-time SystemUI Gaussian blur surfaces | **VERIFIED** |
| `com.android.systemui.pan_view_gauss_blur_disabled` | `app_feature` | Declared (`my_product/etc/extension/com.oplus.app-features.xml`) | Absent | Declared | Kill-switch disabling panel/drawer Gaussian blur | **VERIFIED** |
| `com.android.systemui.disable_volume_blur` | `app_feature` | Declared (`my_product/etc/extension/feature_com.android.systemui.xml`) | Absent | Declared | Disables volume panel live blur (paired with `ro.oplus.display.disable.volume_blur=1`) | **VERIFIED** |
| `com.android.systemui.light_os` | `app_feature` | Declared (`my_product`) | Absent | Declared | Enables LightOS branch logic inside SystemUI | **VERIFIED** |
| `com.android.systemui.kg_light_os_level` | `int` | `2` (`my_product`) | Absent | `2` | Keyguard LightOS tier (`2` = light/restricted lockscreen effects) | **VERIFIED** |
| `com.android.systemui.apply_light_os_qs_tile` | `boolean` | `false` (`my_product`) | Absent | Declared (no val) | Conflicting/mixed LightOS QS tile toggle (disabled on RMX3943 C17 while `qs_deform_enable=true`) | **VERIFIED** |
| `com.android.systemui.qs_deform_enable` | `boolean` | `true` (`my_product`) | Absent | Absent | ColorOS 17 Quick Settings elastic tile deformation enabled despite LightOS | **VERIFIED** |
| `com.android.systemui.enable_soa_vfx_in_light_os` | `boolean` | `true` (`my_product`) | Absent | Absent | Allows selective SOA visual effects inside LightOS profile | **VERIFIED** |
| `com.android.systemui.disable_clock_crop_mix_color` | `boolean` | `true` (`my_product`) | Absent | Absent | Disables lockscreen clock wallpaper crop mix-color shader | **VERIFIED** |
| `com.oplus.systemui.enable_lightfeature_notificationshade` | `boolean` | Absent | `true` (`my_stock`) | Absent | Enables full LightFeature shader in notification shade (Flagship) | **VERIFIED** |
| `com.oplus.systemui.livealert_effect_light.enable` | `boolean` | Absent | `true` (`my_stock`) | Absent | Enables Live Alert dynamic lighting effect (Flagship) | **VERIFIED** |
| `com.oplus.appcompat.texture_effect.Enable` | `boolean` | Absent | `true` (`my_stock`) | Absent | Enables app-compat texture/acrylic visual effect | **VERIFIED** |
| `com.oplus.wallpapers.os_version_type` | `String` | `LIGHT_WEIGHT` (`my_stock`) | `FULL_WEIGHT` (`my_stock`) | Absent | Controls full vs lightweight lockscreen/wallpaper engine | **VERIFIED** |
| `com.oplus.wallpapers.LIGHT_WEIGHT_OS_FUNC` | `app_feature` | Declared (`my_product`) | Absent | Declared | Forces lightweight wallpaper picker/engine paths | **VERIFIED** |
| `com.oplus.wallpapers.wallpaper_blur` | `int` | `0` (`my_product` & `my_stock`) | Absent (`CPH2767` / `PMX110` full) | `0` | Disables wallpaper blur (`0`) | **VERIFIED** |
| `com.oplus.wallpapers.home_page_reflection_effect` | `boolean` | Absent | `true` (`my_stock`) | Absent | Home screen wallpaper reflection shader (`CPH2767` & `PMX110` = `true`) | **VERIFIED** |

## 2. Animation, Gesture & Tier Overrides

- `com.android.launcher.home_gesture_light_animation` — Declared on `RMX3943` (`my_product/etc/extension/feature_com.android.launcher.xml`) and `OPLUS_OSSI`; switches Launcher home-swipe animation to Light mode. (**VERIFIED**)
- `com.android.launcher.OVERLAY_DISABLED` — Declared on `RMX3943` (`my_stock/etc/extension/com.oplus.app-features.xml`) and `OPLUS_OSSI`; disables Launcher overlay/heavy surface paths. (**VERIFIED**)
- `com.android.launcher.light_weight_os` — Declared on `RMX3943` (`my_stock`) and `OPLUS_OSSI`. (**VERIFIED**)
- `com.android.launcher.DEVICE_LEVEL_HIGH` — Not present in `RMX3943`, `PMX110`, or `CPH2767`; injected by `Blurnie` module (`feature_com.android.launcher_premium.xml`) to force high-tier Launcher animations/blur. (**VERIFIED** in module / **COMMUNITY REPORTED** runtime behavior)
- `com.android.launcher.NEW_RECENTS_VIBRATION` & `com.android.launcher.support_spring_animation_app_start` (`boolean:true`) — Observed in `Blurnie` overrides (`my_product/etc/extension/com.oplus.app-features.xml`), absent in `RMX3943`. (**STRONG EVIDENCE**)

## 3. Subsystem LightOS Levels on `RMX3943` vs `PMX110` / `CPH2767`

| Feature Key | `RMX3943` | `PMX110` | `CPH2767` | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `com.oplus.oassist.light_os_level` | `int:2` | `int:0` | Absent | Assistant feature degradation tier |
| `com.oplus.ridermode.light_os` | `int:4` | `int:0` | `int:0` | Highest LightOS downgrade seen (`4` vs `0`) |
| `com.oplus.linker.ability_level` | `int:2` | `int:0` | `int:0` | Cross-device Linker capability gate |
| `com.oplus.smartsidebar.light_os` | `int:2` | Absent | Absent | Strips smart sidebar visual/feature set |
| `com.oplus.sys_opt.light_os_level` | `int:2` | Absent | Absent | System optimizer LightOS level |
| `com.oplus.location.light_os_level` | `int:2` | Absent | Absent | Location service light tier |
| `com.oplus.permission.light_os_level` | `int:2` | Absent | Absent | Security/permission UI light tier |
| `com.oplus.ai.magicstudio.light_os.level` | `int:2` | Absent | Absent | AI Magic Studio light tier |
| `os.graphic.gallery.light_os_level` | `int:2` | Absent | Absent | Gallery photo/editor light tier |
| `oplus.ptc.light_os_level` | `int:2` | Absent | Absent | Package/process tier level |
| `com.oplus.deepthinker.lightweight.flag` | `int:1` | Absent | Absent | DeepThinker AI lightweight flag |
| `com.oplus.deepthinker.component.force_disable` | `501..523;402..406` (`21` IDs) | Absent | Absent | Disables `21` DeepThinker AI subcomponents on `RMX3943` |
| `com.oplus.calculator.light_weight_low` | `boolean:true` | Absent | Absent | Lightweight calculator UI |
| `com.oplus.screenshot.light` | `boolean:true` | Absent | Absent | Lightweight screenshot effects |

## 4. SettingsProvider Hidden Keys & Direct Overrides (`TrueColorOS` & `config_product_*`)

- **ColorOS 17 Blur & Contour System Settings** (`Settings.System`, **VERIFIED** in `TrueColorOS/AodViewModel.kt`):
  - `system_material_blur_enable` = `1` (live Control Center glass blur)
  - `animationBlurrySwitch` = `1` (wallpaper blur & Control Center live blur)
  - `system_material_stroke_enable` = `1` (contour highlight stroke / glow)
- **AOD & Panoramic Lockscreen Keys** (`Settings.Secure`, **VERIFIED** in `TrueColorOS/AodSettings.kt`):
  - `Setting_AodState` (`1`=partial, `2`=full, `0`=off), `Setting_AodState_Local`, `Setting_AodUserEnergySavingSet` (`0`), `panoramic_aod_enable`, `oplus_keyguard_panoramic_aod_support`, `oplus_keyguard_panoramic_aod_all_day_support`, `oplus_keyguard_workshop_aod_support`.
  - Note: On `RMX3943`, `os.personalization.theme.inspiration_aod.disable=true` and missing `oplus.software.display.aod_support` indicate LCD (`720x1604`) + LightOS AOD gating.
- **Display CABC Settings (`my_product/etc/extension/config_product_com.android.providers.settings.xml`):**
  - `lcd_cabc_mode=3` (`category="system"`) on `RMX3943` (aggressive content-adaptive backlight control on LCD). (**VERIFIED**)
