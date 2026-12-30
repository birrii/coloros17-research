# AppFeature Declarations & `AppFeatureProvider` Architecture

**Target firmware:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.  
**Exact OEM spellings preserved:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. `AppFeatureProvider` Storage & Ingestion Mechanics (`F-4.03`, `VERIFIED`)

Verified at runtime on RMX3943 (`phase-04-runtime/findings.md` F-4.03 & `evidence-log.md` S0.2/S0.2b/S1b):

- **ContentProvider Authority:** `com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider`
- **Host Process:** `android` (`system_server`)
- **Provider Class:** `com.oplus.customize.appfeature.configprovider.AppFeatureProvider`
- **SQLite Backing Store:** `/data/system/config_feature.db` (size observed on device backup: `212,992` bytes)
- **Tables:**
  - `app_feature(_id INTEGER PRIMARY KEY, featurename TEXT, parameters TEXT, lists TEXT)`
  - `app_feature_first`, `app_feature_second` (dual-SIM slot variants)
- **Read Path:** `ContentResolver.query(uri, "featurename=?", [key])` via helper wrappers:
  - `AppFeatureProviderUtils.isFeatureSupport(key)` / `hasAppFeature(key)` → **row-existence semantics** (returns `true` iff a matching row exists, even when `parameters=NULL`).
  - `AppFeatureProviderUtils.getBoolean(cr, key, default)` → **typed-value semantics** (parses `parameters` formatted as `"type:value"`, e.g. `"boolean:true"`, `"int:2"`, `"long:210000"`; returns caller default when row absent).
- **Write Permission Gating:** Protected by `oplus.permission.OPLUS_COMPONENT_SAFE`. `adb shell` (uid 2000) receives `SecurityException`; `root` (uid 0) succeeds.
- **Boot Re-import:** `ConfigManager.execAppFeatureInit()` re-imports XML definitions (from `/my_product/etc/extension/com.oplus.app-features.xml`, `/my_stock/etc/extension/com.oplus.app-features.xml`, etc.) at every boot, so runtime DB edits do not persist across reboot.

---

## 2. Mandatory AppFeatures (Groups C, D, E)

> Group F AppFeatures (`com.android.systemui.disable_volume_blur`, `com.android.systemui.qs_deform_enable`) are classified in [obsolete-identifiers.md](obsolete-identifiers.md).

| # | Identifier | Group | RMX3943 Declaration & Value | Comparison Builds | Consumer / Resolver (`research.db`) | Default | Caching | Evidence |
|---|---|---|---|---|---|---|---|---|
| 1 | `com.android.systemui.gauss_blur_disabled` | C | `my_product` XML, DB row `_id=50`, `parameters=NULL` (row-existence = `true`) | `OPLUS_OSSI_C15_LIGHT`: declared | `NotificationFeatureOption.<clinit>` (`AppFeatureProviderUtils.isFeatureSupport`) → blocks `OplusBlurStartable.start()`, `PlatformBlurManagerImpl`, `NotificationMaterialColorExImpl.isSupported()`, `ViewBlurManager.decideBlurType()`, `ScrimControllerExImp` | `false` | static | `VERIFIED` (`F-3.1-03/05/06/11`, `F-4.02`) |
| 2 | `com.android.systemui.pan_view_gauss_blur_disabled` | C | `my_product` XML, DB row `_id=231`, `parameters=NULL` (row-existence = `true`) | `OPLUS_OSSI_C15_LIGHT`: declared | `NotificationFeatureOption.<clinit>` (`AppFeatureProviderUtils.isFeatureSupport`) | `false` | static | `VERIFIED` (`feature-gate-precedence.md`, `F-4.03`) |
| 3 | `com.oplus.appcompat.texture_effect.Enable` | C | **UNDECLARED** (absent in DB & all XML) | `PMX110_C17_CN`: `boolean:true` | **5 consumers**: `SystemUI`, `Launcher`, `UXDesign`, `ColorfulEngine`, `SystemUIPlugin` (`COUIMaterialStateManager`, `com.coui.appcompat.a.a`) | `false` | static | `VERIFIED` (`F-3.5-01`, `F-4.03`) |
| 4 | `com.oplus.blur.support_upgrade_anim_material_blur` | C | **UNDECLARED** on RMX3943 | Community ref | `UXDesign` → `r0.h` (`AppFeature`); note `anim_level` 1/2 still true via OR | `false` | static | `VERIFIED` (`feature-gate-precedence.md`) |
| 5 | `com.oplus.wallpapers.wallpaper_blur` | C | `int:0` (declared) | `OPLUS_OSSI_C15_LIGHT`: `int:0` | No Java consumer indexed in `research.db` | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) / `UNKNOWN` (consumer) |
| 6 | `com.android.launcher.light_weight_os` | D | `my_stock` XML, row-existence (`""`) = `true` | `OPLUS_OSSI_C15_LIGHT`: declared | `OplusLauncher` → `jj.gdd.gde` (`AppFeatureProviderUtils`) | `false` | static | `VERIFIED` (`F-3.2-05`) |
| 7 | `com.android.launcher.OVERLAY_DISABLED` | D | `my_stock` XML, state=`disabled` (`""`) | `OPLUS_OSSI_C15_LIGHT`: disabled | `OplusLauncher` → `jj.gdd.gdd` (`AppFeatureProviderUtils`) | `false` | static | `VERIFIED` |
| 8 | `com.android.launcher.LAUNCH_APP_QUICK_SPEED` | D | Absent on RMX3943 DB | `OPLUS_OSSI_C15_LIGHT`: declared | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (C15) |
| 9 | `com.oppo.launcher.LAUNCH_APP_QUICK_SPEED` | D | Absent on RMX3943 DB | `OPLUS_OSSI_C15_LIGHT`: declared | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (C15) |
| 10 | `com.android.launcher.lock_app_limit` | D | Absent on RMX3943 DB | `OPLUS_OSSI_C15_LIGHT`: `32\|10-24\|10-16\|10` | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (C15) |
| 11 | `com.android.launcher.recent_lock_limit_num` | D | `8\|10-16\|15-24\|20` | `PMX110_C17_CN` & `CPH2767_OOS16_IN`: identical | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) |
| 12 | `com.android.launcher.device_rm` | D | `my_stock` XML, declared (`""`) = `true` | `OPLUS_OSSI_C15_LIGHT`: declared | `OplusLauncher` → `AppFeatureUtils.isRLMDevice` (`AppFeatureProviderUtils`) — disables `home_gesture_light_animation` | `false` | static | `VERIFIED` |
| 13 | `com.android.launcher.packages_no_app_mono_icon` | D | Declared (`pkgs`) | `PMX110_C17_CN` & `CPH2767_OOS16_IN`: declared | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) |
| 14 | `com.android.systemui.light_os` | D | Declared (`""`) = `true` | `OPLUS_OSSI_C15_LIGHT`: declared | `SystemUI` → `FeatureOption.<clinit>` (`hasAppFeature`) | `false` | static | `VERIFIED` |
| 15 | `com.android.systemui.apply_light_os_qs_tile` | D | `boolean:false` (disabled) | `OPLUS_OSSI_C15_LIGHT`: declared (`""`) | `SystemUI` → `FeatureOption.<clinit>` (`hasAppFeature`) — *note existence vs value semantics hazard!* | `false` | static | `VERIFIED` |
| 16 | `com.android.systemui.device_rm` | D | Absent on RMX3943 DB | `OPLUS_OSSI_C15_LIGHT`: declared | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (C15) |
| 17 | `com.android.systemui.keep_auto_brightness` | D | Absent on RMX3943 DB | `OPLUS_OSSI_C15_LIGHT`: declared | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (C15) |
| 18 | `com.oplus.systemui.livealert_effect_light.enable` | D | Absent on RMX3943 | `PMX110_C17_CN`: `boolean:true` | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (PMX110) |
| 19 | `com.oplus.systemui.enable_lightfeature_notificationshade` | D | Absent on RMX3943 | `PMX110_C17_CN`: `boolean:true` | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (PMX110) |
| 20 | `com.oplus.systemui.media_immersive_fullscreen` | D | Absent on RMX3943 | `PMX110_C17_CN`: `boolean:true` | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (PMX110) |
| 21 | `athena.boot.optimize.delay.ms` | E | Absent on RMX3943 DB | `OPLUS_OSSI_C15_LIGHT`: `long:210000` | 0 indexed (Athena daemon) | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (C15) |
| 22 | `com.oplus.ai.magicstudio.light_os.level` | E | `int:2` | `OPLUS_OSSI_C15_LIGHT`: `int:2` | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) |
| 23 | `com.oplus.oassist.light_os_level` | E | `int:2` | `OPLUS_OSSI_C15_LIGHT`: `2`; `PMX110_C17_CN`: `0` | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) |
| 24 | `com.oplus.weather.light_os` | E | `boolean:true` | `OPLUS_OSSI_C15_LIGHT`: `true` | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) |
| 25 | `com.oplus.smartsidebar.light_os` | E | `int:2` | `OPLUS_OSSI_C15_LIGHT`: `2` | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) |
| 26 | `oplus.ptc.light_os_level` | E | `int:2` | `OPLUS_OSSI_C15_LIGHT`: `2` | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) |
| 27 | `os.graphic.gallery.light_os_level` | E | `int:2` | — | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) |
| 28 | `com.oplus.permission.light_os_level` | E | `int:2` | — | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) |
| 29 | `com.oplus.deepthinker.lightweight.flag` | E | `int:1` | — | 0 indexed | `UNKNOWN` | `UNKNOWN` | `VERIFIED` (decl.) |

---

## 3. Existence vs. Value Semantics Warning

A critical architectural finding from `feature-gate-precedence.md` and `F-4.03`:
- `hasAppFeature(key)` / `isFeatureSupport(key)` checks **only whether a row exists** in `app_feature` — ignoring `parameters`!
- For `com.android.systemui.apply_light_os_qs_tile`, `RMX3943_C17_EU` declares `value_raw='false'` (`state='disabled'`), while `FeatureOption.<clinit>` calls `hasAppFeature`. On Android/ColorOS, XML `<app_feature ...>` entries written with `args="boolean:false"` **still insert a row** unless omitted, OR `hasAppFeature` returns `true` if a row exists. Raw APK bytecode inspection is needed to confirm whether `FeatureOption` uses `hasAppFeature` or `getBoolean` on that specific line.
- For `com.android.systemui.gauss_blur_disabled` and `com.android.systemui.pan_view_gauss_blur_disabled`, `parameters=NULL` in `/data/system/config_feature.db`, confirming pure **row-existence** gating.

---

## 4. `com.oplus.appcompat.texture_effect.Enable` — All 5 Verified Consumers

This single undeclared AppFeature prevents **spotlight (flag 4)** and **caustic shadow (flag 8)** across the entire COUI stack even at `anim_level=1`/`2` and even though `checkOPlusViewSubSDK(40, 12)` already passes on RMX3943 (`SDK 40 / sub 23`):

1. `SystemUI.apk` → `com.coui.appcompat.COUIMaterialStateManager.updateState$coui_support_effect_release` (`AppFeatureProviderUtils.getBoolean(..., false)`, static)
2. `OplusLauncher.apk` → `com.coui.appcompat.COUIMaterialStateManager.<clinit>` (`AppFeatureProviderUtils.getBoolean(..., false)`, static)
3. `UXDesign.apk` → `com.coui.appcompat.COUIMaterialStateManager.updateState` (`AppFeatureProviderUtils.c(..., false)`, static)
4. `ColorfulEngine.apk` → `com.coui.appcompat.COUIMaterialStateManager.updateState` (`AppFeatureProviderUtils.c(..., false)`, static)
5. `SystemUIPlugin.apk` → `com.coui.appcompat.a.a` (`AbstractC0324kl.u(cr, key, "boolean")`, `null -> false`, static)

---

## 5. Additional LightOS AppFeatures Discovered in `coloros17.db`

| Feature Name | RMX3943_C17_EU | OPLUS_OSSI_C15_LIGHT | PMX110 / CPH2767 | Category / Role |
|---|---|---|---|---|
| `com.android.systemui.enable_soa_vfx_in_light_os` | `my_product`: `boolean:true` | — | — | Consumed by `FeatureOption.<clinit>` (`hasAppFeature`) |
| `com.android.systemui.kg_light_os_level` | `my_product`: `int:2` | `my_product`: `int:2` | — | Keyguard LightOS tier |
| `com.oplus.sys_opt.light_os_level` | `my_product`: `int:2` | `my_product`: `int:2` | — | System optimization LightOS tier |
| `com.oplus.location.light_os_level` | `my_product`: `int:2` | — | — | Location service LightOS tier |
| `athena.kill.light.os` | `my_product`: declared (`""`) | `my_product`: declared (`""`) | — | Athena aggressive process kill policy for LightOS |
| `andes.oplus.documentsreader.high_level_light_os` | `my_stock`: `boolean:true` | — | — | Documents reader LightOS gate |
| `com.oplus.ridermode.light_os` | `my_stock`: `int:4` | — | `int:0` (both) | Rider mode LightOS tier |
| `com.oplus.calculator.light_weight_low` | `my_stock`: `boolean:true` | — | — | Calculator low LightOS |
| `com.oplus.screenshot.light` | `my_stock`: `boolean:true` | — | — | Screenshot lightweight mode |
| `com.oplus.wallpapers.os_version_type` | `my_stock`: `String:LIGHT_WEIGHT` | — | `String:FULL_WEIGHT` (both) | Wallpaper OS tier label |
| `com.oplus.wallpapers.LIGHT_WEIGHT_OS_FUNC` | `my_product`: declared | `my_product`: declared | — | Wallpaper lightweight features |
| `com.android.wallpaper.livepicker.LIGHT_WEIGHT_OS_FUNC` | `my_product`: declared | `my_product`: declared | — | Live wallpaper picker lightweight features |
| `com.oplus.alarmclock.light_weight_os` | `my_stock`: declared | `my_product`/`my_stock`: declared | — | Clock lightweight mode |
| `com.oplus.floatassistant.light_weight_os` | `my_stock`: declared | `my_stock`: declared | — | Float assistant lightweight mode |
| `com.oplus.screenrecorder.light_weight_os` | `my_stock`: declared | `my_product`/`my_stock`: declared | — | Screen recorder lightweight mode |
| `os.personalization.theme.inspiration_aod.disable` | `my_product`+`my_stock`: `boolean:true` | `my_product`: `boolean:true` | — | Disables Inspiration AOD |
| `com.android.systemui.support_keyguard_widget` | `my_stock`: `boolean:false` | — | — | Disables keyguard widgets |
| `com.android.launcher.home_gesture_light_animation` | `my_product`: declared (`""`) | `my_product`: declared (`""`) | — | **Canceled by `&& !isRLMDevice()`** (`com.android.launcher.device_rm`!) |
| `com.android.systemui.volume_dynamic_blur.enable` | **UNDECLARED** | — | — | Read by `VolumeFeatureOption.isVolumeDynamicBlurEnable` (lazy, default `false`) |
| `com.oplus.soundrecorder.lightos` | — | `my_product`: declared | — | C15 Light only |
| `com.oplus.filemanager.light_os` | — | `my_product`: declared | — | C15 Light only |
| `com.oplus.bootreg.light_os_func` | — | `my_product`: declared | — | C15 Light only |
| `com.oplus.phonemanager.voip_light_os_level` | — | — | `CPH2767`: `int:0` | Phone Manager VoIP tier |
| `os.tool.onetrace.liteos.*` (5 features: `thermal.metric`, `thermal.ostats`, `thermal.detect`, `performance.ottrace`, `performance.ood`) | `my_stock`: `boolean:false` | `my_stock`: `boolean:false` | — | OneTrace LiteOS telemetry/thermal flags |
| `com.android.launcher.DEVICE_LEVEL_HIGH` | — | — | `MOD_ECOSYSTEM_REF` (Blurnie) | Third-party/mod reference only; not observed in stock firmware |
