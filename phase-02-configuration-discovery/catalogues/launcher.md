# Launcher & Quickstep Configuration Catalogue (`com.android.launcher.*`)

## 1. Feature Declarations Observed Across Builds

| Feature Identifier | `RMX3943` (C17 EU) | `PMX110` (C17 CN) | `CPH2767` (OOS16 IN) | `OPLUS_OSSI` (C15) | Mod (`Blurnie`) | Role / Effect |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `com.android.launcher.light_weight_os` | `declared` (`my_stock`) | Absent | Absent | `declared` (`my_product` & `my_stock`) | Absent | Switches Launcher (`com.android.launcher`) into low-end LightOS profile |
| `com.android.launcher.OVERLAY_DISABLED` | `disabled` (`my_stock`) | Absent | Absent | `disabled` (`my_stock`) | Absent | Disables Launcher icon/widget/glass overlay shaders |
| `com.android.launcher.home_gesture_light_animation` | `declared` (`my_product/feature_com.android.launcher.xml`) | Absent | Absent | `declared` | Absent | Forces simplified swipe-home gesture curve instead of full spring-physics window handoff |
| `com.android.launcher.DEVICE_LEVEL_HIGH` | Absent | Absent | Absent | Absent | `declared` (`Blurnie`) | Unlocks flagship-tier Launcher blur, spring start, and card effects (**STRONG EVIDENCE**) |
| `com.android.launcher.NEW_RECENTS_VIBRATION` | Absent | Absent | Absent | Absent | `declared` (`Blurnie`) | Enables haptic tick on Recents card scroll |
| `com.android.launcher.support_spring_animation_app_start` | Absent | Absent | Absent | Absent | `true` (`Blurnie`) | App-launch spring physics switch |
| `com.android.launcher.grid_layout_x_y` | `4|6` (`my_product/feature_layout_4_6.xml`) | Absent | `4|6` (`my_stock`) | `4|6` (`my_product`) | Absent | Default home grid dimensions (`4x6`) |
| `com.android.launcher.recent_lock_limit_num` | `8|10-16|15-24|20` (`my_stock`) | `8|10-16|15-24|20` (`my_stock`) | `8|10-16|15-24|20` (`my_product`) | Absent | Absent | Max locked tasks in Recents by RAM tier (`<=8GB`: 10? / `8GB` tier parsed from string) |
| `com.android.launcher.DISABLE_PAI_LAYOUT` | `declared` (`my_product`) | Absent | Absent | `declared` (`my_product`) | Absent | Disables Google PAI preloaded layout step |
| `com.android.launcher.DISABLE_HIASSISTANT_RAM_LIST` | `4` (`my_product`) | Absent | Absent | Absent | Absent | Disables HiAssistant/Shelf below/at 4GB RAM threshold |
| `com.android.launcher.default_layout_no_preset_inspiration_clock` | `true` (`my_stock`) | Absent | Absent | Absent | Absent | Omits Inspiration Clock preset widget from default home layout |
| `com.android.launcher.search_entry_type` | `globalsearch` (`my_stock`) | Absent | Absent | `globalsearch` (`my_stock`) | Absent | Global Search bar entry behavior |
| `com.android.launcher.INDICATOR_BREENO_ENTRY_ENABLE` | Absent | `true` (`my_stock`) | Absent | Absent | Absent | CN-only Breeno indicator entry |
| `com.android.launcher.CN_VERSION` / `REGION_NAME` | Absent | `CN` (`my_region`) | `IN` (`my_region`) | Absent | Absent | Controls CN vs export search/feed logic |
| `com.android.launcher.packages_no_app_mono_icon` | `com.bhpl.tacobell` (`my_stock`) | Same (`my_stock`) | Same (`my_stock`) | Absent | Absent | Excludes package from monochrome themed icon tinting |

## 2. Adaptive Icons & Super-Ellipse Geometry (`com.oplus.icons.icon_config`)

Directly verified JSON difference between ColorOS 17 and OxygenOS 16:
- **`RMX3943` (C17) & `PMX110` (C17):**
  ```json
  {"smooth_corner": 30, "smooth_corner_g2": 53.57143, "smooth_weight": 0.99, "smooth_weight_g2": 3.0, "min_corner": 30}
  ```
- **`CPH2767` (OOS16):**
  ```json
  {"smooth_corner": 30, "smooth_weight": 0.99, "min_corner": 30}
  ```
**Finding (VERIFIED):** ColorOS 17 introduces `G2` continuous curvature parameters (`smooth_corner_g2`, `smooth_weight_g2=3.0`) on **both** `RMX3943` and `PMX110`.

## 3. Global Search Entrance Blacklist (`com.oppo.quicksearchbox.entrance_blacklist`)

Present in `my_stock/etc/extension/com.oplus.app-features.xml` on `RMX3943`, `CPH2767`, and `OPLUS_OSSI` (**note:** `RMX3943` itself is **NOT** in the disabled `DrawerSwitch`/`DockSwitch`/`MoreAppsDisabled` list, though newer SKUs like `RMX5341..5343`, `CPH2945..3005`, `CPH2767` are listed).

## 4. Launcher vs LightOS Interaction Notes

On `RMX3943`, Launcher receives **triple gating**:
1. `ro.oplus.lightos=true` / `ro.oplus.os_type=light_low` (`prop.txt`)
2. `com.android.launcher.light_weight_os` + `com.android.launcher.OVERLAY_DISABLED` (`my_stock`)
3. `com.android.launcher.home_gesture_light_animation` + `oplus.software.windowanimaiton.light` (`my_product`) + `persist.sys.oplus.anim_level=3`

Simply toggling `persist.sys.oplus.anim_level=1` leaves items 1–3 untouched, explaining why flagship app-open blur (`ro.launcher.blur.appLaunch`) and Spring Launch animations do not cleanly activate without overriding the `app_feature` XMLs (`Blurnie` targets both `my_product` and `my_stock` via bind mounts).
