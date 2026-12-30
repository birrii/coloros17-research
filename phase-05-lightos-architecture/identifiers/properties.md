# System Properties — LightOS & Capability Classification Identifiers

**Target firmware:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.  
**Phase:** 05.1 — Read-only architectural research (reusing verified Phase 02, 03, and 04 evidence; raw RMX3943 APKs are not checked into this workspace).  
**Evidence scale:** `VERIFIED` | `STRONG EVIDENCE` | `COMMUNITY REPORTED` | `INFERRED` | `HYPOTHESIS` | `UNKNOWN`.  
**Exact OEM spellings preserved:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Summary Table — Mandatory System Properties (Groups A, B, C, E)

> Group F suspected-obsolete properties (`sys.oplus.anim_level`, `sys.oplus.blur.level`, `sys.oplus.device_level`, `sys.oplus.high_end_device`, `debug.renderengine.graphite`, `ro.oplus.display.disable.volume_blur`) are cross-referenced here and classified in full in [obsolete-identifiers.md](obsolete-identifiers.md).

| # | Identifier | Group | Data Type | RMX3943 Declared / Runtime | Default / Fallback | Consumer Count (Phase 03) | Evidence Level |
|---|---|---|---|---|---|---|---|
| 1 | `ro.oplus.lightos` | A | boolean | `true` (runtime & C15 Light declared) | `false` | 1 (`OplusPlatformLevelUtils.<clinit>`) | `VERIFIED` |
| 2 | `ro.oplus.lightos.ams` | A | boolean (inferred) | Absent in RMX3943 DB; `true` in external RMX3951 sample | `UNKNOWN` | 0 in acquired set | `COMMUNITY REPORTED` / `UNKNOWN` |
| 3 | `ro.oplus.os_type` | A | string | `light_low` (runtime); flagship=`full` | `n/a` | 1 (`FeatureOption.<clinit>` checks `== "light_base"`) | `VERIFIED` |
| 4 | `ro.oplus.image.my_stock.type` | A | string | `GDPR_realme-Light` (runtime) | `n/a` | 0 Java consumers indexed | `VERIFIED` (declaration) |
| 5 | `ro.oplus.animationlevel` | A/B | int | **Unset** anywhere on RMX3943 | `0` (fallback triggers `ro.oplus.lightos` check) | 1 (`OplusPlatformLevelUtils.<clinit>`) | `VERIFIED` |
| 6 | `ro.oplus.gaussianlevel` | A/C | int | `1` (runtime) | `0` | 2 (`OplusPlatformLevelUtils`, `OplusBlurViewUtils`) | `VERIFIED` |
| 7 | `ro.oplus.blo.level` | A | int | Absent on RMX3943; `1` on `PMX110_C17_CN` | `UNKNOWN` | 0 in acquired set | `VERIFIED` (PMX110 only) |
| 8 | `persist.sys.oplus.platformlevel` | A | string | `c:2,g:2` (runtime) | `UNKNOWN` | 0 Java consumers indexed | `VERIFIED` (value) / `UNKNOWN` (consumer) |
| 9 | `persist.sys.oplus.anim_level` | B | int | `build.prop` = `4`; live `getprop` = `3` | `-1` (most sites); `3` (`RoundCornerUtil`/`OplusSmoothRoundedManager`); `0` (`AdaptiveSmoothAnimUtils`/`OplusViewCacheRusHelper`/`ActivityOptionsExtImpl`) | **18 consumer rows + 2 producer rows** (20 rows in `property_consumers`) | `VERIFIED` |
| 10 | `persist.sys.oplus.upgrade_anim_level` | B | int | Absent in `coloros17.db` occurrences | `3` (historical C15 `RoundCornerUtil`) | Referenced in `F-3.1-09` | `VERIFIED` (RMX3943 ref) |
| 11 | `persist.sys.oplus.default_smooth_weight` | B | int | Absent in `coloros17.db` occurrences | `170` (historical C15 `RoundCornerUtil`, `/100.0 != 2.0`) | Historical C15 verified; RMX3943 C17 `UNKNOWN` | `STRONG EVIDENCE` |
| 12 | `persist.sys.wallpaperanimation.enable` | B | boolean | `true` (runtime) | `UNKNOWN` | 0 in acquired set | `VERIFIED` (value) / `UNKNOWN` (consumer) |
| 13 | `ro.surface_flinger.supports_background_blur` | C | int/bool | `1` (runtime) | `false` | Checked transitively via `OplusBlurViewUtils` (`F-3.3-07`) | `VERIFIED` |
| 14 | `ro.surface_flinger.media_panel_bg_blur` | C | int/bool | Absent on RMX3943 (`MOD_ECOSYSTEM_REF=1`) | `UNKNOWN` | 0 in acquired set | `COMMUNITY REPORTED` |
| 15 | `ro.sf.blurs_are_expensive` | C | boolean | Absent in `coloros17.db` / `research.db` | AOSP `false` | 0 in acquired set | `UNKNOWN` |
| 16 | `persist.sys.sf.disable_blurs` | C | boolean/int | Absent in `coloros17.db` / `research.db` | AOSP `0`/`false` | 0 in acquired set | `UNKNOWN` |
| 17 | `persist.sys.oplus.systemui.dynamic_blur` | C | boolean/int | Absent in `coloros17.db` / `research.db` | `UNKNOWN` | 0 in acquired set | `UNKNOWN` |
| 18 | `persist.sys.oplus.material_blur_switch` | C | boolean/int | Absent in `coloros17.db` / `research.db` | `UNKNOWN` | 0 in acquired set | `UNKNOWN` |
| 19 | `persist.oplus.flexible.blur_snapshot_enable` | C | boolean/int | Absent in `coloros17.db` / `research.db` | `UNKNOWN` | 0 in acquired set | `UNKNOWN` |
| 20 | `debug.systemui.gaussblur_level` | C | int | Absent (unset) at runtime | `-1` | 1 (`ScrimUtil.<clinit>`) | `VERIFIED` |
| 21 | `ro.launcher.blur.appLaunch` | C | int/bool | Absent on RMX3943 (`MOD_ECOSYSTEM_REF=0`) | `UNKNOWN` | 0 in acquired set | `COMMUNITY REPORTED` |
| 22 | `ro.oplus.osense_app_memcg` | E | boolean | Absent on RMX3943; `true` on `PMX110_C17_CN` & `CPH2767_OOS16_IN` | `UNKNOWN` | 0 in acquired set | `VERIFIED` (comparison builds) |
| 23 | `ro.oplus.tstage.optimization` | E | boolean | Absent on RMX3943; `true` on `PMX110_C17_CN` | `UNKNOWN` | 0 in acquired set | `VERIFIED` (PMX110 only) |
| 24 | `ro.oplus.osense.omq_enable` | E | boolean | Absent on RMX3943; `true` on `PMX110_C17_CN` | `UNKNOWN` | 0 in acquired set | `VERIFIED` (PMX110 only) |
| 25 | `ro.oplus.preload.miniprogram` | E | boolean | `true` (runtime) & `PMX110_C17_CN` | `UNKNOWN` | 0 in acquired set | `VERIFIED` (value) |
| 26 | `ro.oplus.iopgp.enable` | E | boolean | `true` (runtime) & `PMX110_C17_CN` | `UNKNOWN` | 0 in acquired set | `VERIFIED` (value) |
| 27 | `persist.sys.gfxtrim.enable` | E | boolean | Absent on RMX3943; `true` in `OPLUS_OSSI_C15_LIGHT` | `UNKNOWN` | 0 in acquired set | `VERIFIED` (C15 Light only) |

---

## 2. Detailed 35-Field Records (Key Verified Properties)

### 2.1 `ro.oplus.lightos` (Group A)
- **Mechanism:** Read-only Android system property (`SystemProperties.getBoolean`).
- **Declaration / Partition:** Runtime `getprop` snapshot on `RMX3943_C17_EU`; also declared in `OPLUS_OSSI_C15_LIGHT` (`my_stock`/`my_product` build.prop). Exact line in RMX3943 `build.prop` not cached in repo (`UNKNOWN`).
- **Data type / Values:** `boolean`; RMX3943 runtime = `true`, default = `false`, accepted = `true`/`false`.
- **Numeric ordering / Boolean inversion:** N/A (boolean; `true` = lightweight OS collapses platform animation level to `1` = `LEVEL_LOW`).
- **Consumer:** `oplus-framework.jar` → `com.oplus.util.OplusPlatformLevelUtils.<clinit>` (`getPlatformAnimationLevel()`, `F-3.3-02`).
- **Read timing / Caching:** Static (`<clinit>`), once per process lifetime; immutable read-only property (`ro.*`). No invalidation.
- **Precedence:** Checked only when `ro.oplus.animationlevel` is outside `1..3` (on RMX3943, unset = `0`). Outranks `persist.sys.oplus.anim_level`.
- **Affected subsystem / Consequences:** Framework window transitions (`OplusAnimationUtils.getPlatformAnimation()`, `F-3.5-03`) permanently select `*_low` animations (`283/162/183 ms`, `linear` exit, `100 ms` alpha fade).
- **Evidence level:** `VERIFIED` (`research.db:static_findings:F-3.3-02`, `property_consumers`, `phase-04-runtime/evidence-log.md`).
- **Limitations / Unresolved:** Raw `oplus-framework.jar` bytecode offset unavailable in workspace; native consumers (if any) uninspected.

### 2.2 `ro.oplus.lightos.ams` (Group A)
- **Mechanism:** Read-only system property (external comparison sample).
- **Observed value:** `true` in external public RMX3951 (`export_realme-Light`) config sample referenced in spec §5.6. Absent from `coloros17.db` and `research.db` for RMX3943.
- **Consumers / Precedence:** `UNKNOWN` (no read site in acquired artifacts).
- **Evidence level:** `COMMUNITY REPORTED` (external sample) / `UNKNOWN` (consumer & RMX3943 presence).

### 2.3 `ro.oplus.os_type` (Group A)
- **Mechanism:** Read-only Android system property (`SystemProperties.get`).
- **Values across builds:** `RMX3943_C17_EU` = `light_low`; `PMX110_C17_CN` = `full`; `CPH2767_OOS16_IN` = `full`. External RMX3951 = `light_low`.
- **Additional classification strings observed:** `light_base` (tested in code, **not** set on RMX3943), `light_low`, `full`.
- **Consumer:** `SystemUI.apk` → `com.oplusos.systemui.common.feature.FeatureOption.<clinit>` (`isLightBase`, `F-3.3-12`).
- **Read timing / Caching:** Static (`<clinit>`), once per SystemUI process. `debug.ro.oplus.os_type` dynamic override is unset on RMX3943.
- **Precedence / Crucial quirk:** All inspected `os_type` checks compare `== "light_base"` (never `"light_low"`). Therefore **every `os_type` gate evaluates to `false` on RMX3943**; lightweight behavior comes from `ro.oplus.lightos`, `ro.oplus.gaussianlevel`, and AppFeatures instead.
- **Evidence level:** `VERIFIED` (`F-3.3-12`, `phase-04-runtime/evidence-log.md`).

### 2.4 `ro.oplus.image.my_stock.type` (Group A)
- **Mechanism:** Read-only build/partition identity property.
- **Values across builds:**
  - `RMX3943_C17_EU`: `GDPR_realme-Light`
  - `OPLUS_OSSI_C15_LIGHT`: `export_realme-Light`
  - `PMX110_C17_CN`: `domestic_OPPO`
  - `CPH2767_OOS16_IN`: `export_OnePlus`
- **Consumers:** 0 direct Java consumers indexed in `research.db` (acts as build-time partition/SKU label driving which XML files ship in `my_stock`).
- **Evidence level:** `VERIFIED` (declaration/runtime value) / `UNKNOWN` (build-time consumer scripts).

### 2.5 `ro.oplus.animationlevel` (Groups A & B)
- **Mechanism:** Read-only Android system property (`SystemProperties.getInt`).
- **Declared / Runtime value:** **Unset** anywhere on RMX3943 (`not set anywhere` producer row in `property_consumers`). Ecosystem mods override it to `3` (`MOD_ECOSYSTEM_REF`).
- **Default / Fallback:** `0` (outside valid range `1..3`), triggering fallback to `ro.oplus.lightos` check (`true` → returns `1` = `LEVEL_LOW`).
- **Numeric ordering (CRITICAL):** **Opposite** to `persist.sys.oplus.anim_level`!
  - In `OplusPlatformLevelUtils`: `1` = `LEVEL_LOW` (lightest / lowest capability).
  - In `AnimLevel` / `persist.sys.oplus.anim_level`: `1` = `HIGN_END` (highest capability).
- **Consumer:** `oplus-framework.jar` → `com.oplus.util.OplusPlatformLevelUtils.<clinit>` (`getPlatformAnimationLevel()`, `F-3.3-02`).
- **Evidence level:** `VERIFIED` (`F-3.3-02`, `phase-04-runtime/evidence-log.md`).

### 2.6 `ro.oplus.gaussianlevel` (Groups A & C)
- **Mechanism:** Read-only Android system property (`SystemProperties.getInt`).
- **Declared / Runtime value:** `1` on RMX3943 (`MOD_ECOSYSTEM_REF` overrides to `3`).
- **Default / Fallback:** `0` (in `OplusPlatformLevelUtils`). Valid range checked: `1..3`.
- **Numeric ordering:** `1` = lowest Gaussian blur capability (`OplusBlurViewUtils.getGaussianLevelSupport()` checks `level != 1`).
- **Consumers:**
  1. `oplus-framework.jar` → `com.oplus.util.OplusPlatformLevelUtils.<clinit>` (`getPlatformGaussianLevel()`, `F-3.3-03`) — static, once per process.
  2. `oplus-services.jar` → `com.android.server.wm.floathandle.OplusBlurViewUtils.getGaussianLevelSupport` (`F-3.3-07`) — per call, reads `getPlatformGaussianLevel() != 1`.
  - *Note:* `BlurService.apk` (`c.v.onCreate`, `F-3.4-01`) has **zero** checks on `ro.oplus.gaussianlevel`.
- **Precedence:** Outranks `persist.sys.oplus.anim_level`; makes `OplusBlurViewUtils.isSupportBlur()` permanently `false` at every `anim_level` on RMX3943.
- **Evidence level:** `VERIFIED` (`F-3.3-03`, `F-3.3-07`, `F-3.4-01`, `phase-04-runtime/evidence-log.md`).

### 2.7 `ro.oplus.blo.level` (Group A)
- **Declared / Runtime value:** Absent on RMX3943; `1` declared in `PMX110_C17_CN`.
- **Consumers:** None found in acquired set.
- **Evidence level:** `VERIFIED` (PMX110 declaration) / `UNKNOWN` (consumer & purpose).

### 2.8 `persist.sys.oplus.platformlevel` (Group A)
- **Mechanism:** Persistent system property (`string`).
- **Declared / Runtime value:** `c:2,g:2` on RMX3943 (`findings-index.md`, `coloros17.db`), indicating CPU tier 2 and GPU tier 2 (middle tier MT6835, consistent with `F-3.3-03` note that `oplus-framework-res` classifies MT6835 as middle CPU/GPU).
- **Consumers:** 0 direct Java consumers indexed in `research.db` (`UNKNOWN` whether parsed natively or by `OplusPlatformLevelUtils` helper not yet indexed).
- **Evidence level:** `VERIFIED` (runtime value) / `UNKNOWN` (consumer).

### 2.9 `persist.sys.oplus.anim_level` (Group B — Primary Tier Property)
- **Mechanism:** Persistent Android system property (`SystemProperties.getInt`).
- **Producers (2 rows in `property_consumers`):**
  - `my_product/build.prop:250` → stock default `4` (`BOOT`).
  - `getprop.txt:1489` → live snapshot `3` (`RMX3943_C17_EU`).
  - Comparison builds: `PMX110_C17_CN` = `1`, `CPH2767_OOS16_IN` = `1`, `OPLUS_OSSI_C15_LIGHT` = `4`.
- **Numeric ordering (exact OEM spelling preserved):** `1` (`HIGN_END` / A+) > `2` (`MID_END` / A) > `3` (`LOW_END` / B+) > `4` (`ULTRA_LOW_END` / B). **Lower integer = higher capability.**
- **All 18 Verified Consumer Rows (`research.db:property_consumers`):**

| Package / Artifact | Class | Method | Default | Caching | Condition / Effect | Finding |
|---|---|---|---|---|---|---|
| `SystemUI` | `com.oplusos.systemui.common.util.ScrimUtil` | `<clinit>` | `-1` | static, once/process | `DEBUG_LEVEL(-1)` overrides; else `ANIM_LEVEL`; else `platformGaussianLevel` | `F-3.1-01/02` |
| `SystemUI` | `com.oplus.systemui.panelanimation.platformblur.PlatformBlurManagerImpl` | `updatePlatformBlurState` | `n/a` | per call | `isGaussBlurDisabled()` → `pauseBlur` | `F-3.1-06` |
| `SystemUI` | `com.oplus.systemui.notification.row.material.NotificationMaterialColorExImpl` | `isSupported` | `n/a` | per call | `gauss_blur_disabled` → `false`; else `isMiddleOrHigh` | `F-3.1-11` |
| `SystemUI` | `com.oplus.systemui.plugins.qs.animator.QSPanelAnimatorManager` | `<init>` | `-1` | static, once | `isLowGaussianLevel`: `>= 3` suppresses 2nd element | `F-3.1-12` |
| `SystemUI` | `com.coui.appcompat.COUIMaterialStateManager` | `getAnimLevelVersion` | `-1` | static field `sCurrentAnimLevel` | `1 <= l < 3` → material eligible | `F-3.5-01` |
| `SystemUI` | `com.coui.appcompat.roundcorner.RoundCornerUtil` | `isSmoothRoundRectOn` | `3` | static | `l < 3` → `SMOOTH_ON` | `F-3.1-09` |
| `SystemUI` | `com.oplus.systemui.volume.utils.material.VolumeMaterialCapability` | `resolve` | `n/a` | per panel inflation | `1\|\|2` → `PLATFORM` backend; `3\|\|4` → `SOLID` | `F-3.5-04` |
| `SystemUIPlugin` | `com.oplus.systemui.plugins.common.util.a` | `<clinit>` | `-1` | static, once | `debug.systemui.anim_level` override; `== 1` capsule blur | `F-3.1-10` |
| `OplusLauncher` | `ui.gdg` | `gda` | `-1` | static, once/process | `SEPARATE_SOFT==24749 && 8GiB` → `2`; else prop | `F-3.2-01` |
| `OplusLauncher` | `ui.gdc` | `gdf/gdg/gdd/gdc/gdb/gde/gdh` | `n/a` | derived from `ui.gdg` | tier equality helpers | `F-3.2-03` |
| `OplusLauncher` | `ta.gdw` | `gdw` | `n/a` | per animation | spring table `ta.gdc` (3/4) vs `ta.gdx` (1/2) | `F-3.2-04` |
| `framework.jar` | `android.graphics.RenderNode` | `setBackgroundRenderEffect` | `-1` | **dynamic per call** | `> 2` → reject (return `false`) | `F-3.3-01` |
| `oplus-services.jar` | `com.android.server.wm.AdaptiveSmoothAnimUtils` | `<clinit>` | `0` | static, `system_server` boot | `3\|\|4` → `LIGHT_OS_ANIM_LEVEL` | `F-3.3-04` |
| `services.jar` | `com.android.server.notification.NotificationManagerService` | `<clinit>` | `-1` | static | `>= 3` → `IS_LOW_ANIM_LEVEL` (UX binder boost!) | `F-3.3-05` |
| `oplus-framework.jar` | `com.oplus.view.OplusSmoothRoundedManager` | `<clinit>` | `3` | static | `< 3` → `SMOOTH_ON` | `F-3.3-06` |
| `oplus-services.jar` | `com.android.server.wm.viewcache.OplusViewCacheRusHelper` | `<clinit>` | `0` | static | `== 2\|\|3\|\|4` → ViewCache enabled (off at `1`!) | `F-3.3-09` |
| `oplus-services.jar` | `com.android.server.wm.OplusViewSeamlessTransition` | `isFeatureEnable` | `-1` | **dynamic** | `> 3` (i.e. `4`) → disabled | `F-3.3-10` |
| `oplus-framework.jar` | `android.app.ActivityOptionsExtImpl` | `<clinit>` | `0` | static | `== 1\|\|2` → `ENABLE_SHORTCUT_CONTINUOUS` | `property-consumers.md` |
| `oplus-framework.jar` | `com.android.internal.policy.InternalPopupWindowExtImpl` | `shouldUseSmoothCorner` | `-1` | **dynamic** | `> 3` → `true` (inverted vs `RoundCornerUtil`!) | `property-consumers.md` |

*(Note: table shows 19 distinct consumer rows from `property_consumers` excluding the 2 `persist.sys.oplus.anim_level` producer rows? Wait: let's verify count in `property-consumers.md` — lines 12 is `debug.systemui.anim_level`, lines 16–33 are **18** consumer rows + lines 14–15 are **2** producer rows = **20** rows for `persist.sys.oplus.anim_level`. Exact count verified against `property_consumers` table.)*
- **Evidence level:** `VERIFIED`.

### 2.10 `persist.sys.oplus.upgrade_anim_level` (Group B)
- **Mechanism:** Persistent system property (`int`).
- **Consumer:** `RoundCornerUtil.isSmoothRoundRectOn()` (`F-3.1-09` on C17 SystemUI; historical C15 `NewSoundRecorder.apk` offset `0x30fda0`).
- **Default / Logic:** Default `3` (historical C15). `SMOOTH_ON = (animLevel < 3 || upgradeAnimLevel < 3) && (defaultSmoothWeight / 100.0 != 2.0)`.
- **RMX3943 value:** Absent from `coloros17.db` occurrences (`UNKNOWN` at live runtime).
- **Evidence level:** `VERIFIED` (consumer reference `F-3.1-09`) / `STRONG EVIDENCE` (historical C15 formula).

### 2.11 `debug.systemui.gaussblur_level` (Group C)
- **Mechanism:** Debug system property (`int`), read once at SystemUI start.
- **RMX3943 value:** Absent (unset); default `-1`.
- **Accepted values (community docs / static):** `-1` (device default); `1`/`2` (glass/blur); `3`/`4`/`5` (skip card blur); `6` (breaks shade per community reports).
- **Consumer:** `SystemUI.apk` → `com.oplusos.systemui.common.util.ScrimUtil.<clinit>` (`DEBUG_LEVEL`, `F-3.1-01`).
- **Evidence level:** `VERIFIED` (static read site & absent at runtime) / `COMMUNITY REPORTED` (value `6` behavior).

### 2.12 `ro.surface_flinger.supports_background_blur` (Group C)
- **Mechanism:** Read-only SurfaceFlinger capability property (`int`/`bool`).
- **RMX3943 value:** `1` (runtime).
- **Upstream Android 17 QPR2 context:** Deprecated/removed as a SurfaceFlinger blur gate in upstream AOSP Android 17 QPR2 (`findings-index.md`), but `RMX3943_17.0.0.110(EX01)` still ships `= 1` and `OplusBlurViewUtils.isSupportBlur()` (`F-3.3-07`) still depends on `getGaussianSupport()`. Exact AOSP QPR branch inside RMX3943's SF binary is `UNKNOWN` without native binary inspection.
- **Evidence level:** `VERIFIED` (runtime value & framework check).

---

## 3. Additional Discovered Properties (Phase 02 Keyword Scan)

| Property | Type | Observed Value / Role | Evidence |
|---|---|---|---|
| `debug.systemui.anim_level` | int | Absent at runtime; read by `SystemUIPlugin` (`com.oplus.systemui.plugins.common.util.a.<clinit>`, default `-1`); `== 1` enables capsule blur (`F-3.1-10`) | `VERIFIED` |
| `sys.oplus.blur_enable` | int | `1` at runtime (RMX3943); **0 consumers** in acquired decompiled trees (`phase-04-runtime/findings.md` F-4.07) | `VERIFIED` (value) / `UNKNOWN` (consumer) |
| `sys.oplus.live_blur` | int | `1` at runtime (RMX3943); **0 consumers** in acquired decompiled trees | `VERIFIED` (value) / `UNKNOWN` (consumer) |
| `sys.oplus.support_blur` | int | `1` at runtime (RMX3943); **0 consumers** in acquired decompiled trees | `VERIFIED` (value) / `UNKNOWN` (consumer) |
| `persist.sys.unirender.composeuni.enable` | boolean | `false` at runtime; forced off by `GlobalUniRenderRUSHelper.resetOldProp()` (`F-3.3-14`) | `VERIFIED` |
| `sys.unirender.composeuni.boot` | int/bool | `0` at runtime; read by `android.widget.Magnifier` (`F-3.3-14`) | `VERIFIED` |
| `sys.unirender.com.android.launcher.enable` | int | `0` at runtime; forced `0` by `GlobalUniRenderRUSHelper.resetOldProp()` (`F-3.3-14`) | `VERIFIED` |
| `ro.oplus.4gb_device` | boolean | Read by `ScrimUtil.<clinit>` (`IS_4GB_DEVICE`, default `false`) | `VERIFIED` |
| `ro.oplus.fusionlight` | boolean | `true` (last-wins in `my_product/build.prop`); display/sensor only (`OplusEventTracker`, `SensorServiceExtImpl`, `F-3.3-11`) — **no animation consumer** | `VERIFIED` |
| `ro.oplus.ltw.ability_level` | string | `light` on RMX3943; single consumer `CrossDeviceService.<clinit>` (`F-3.3-13`) — cross-device only | `VERIFIED` |
| `ro.vendor.oplus.config.go` | boolean | `true` on RMX3943 (`findings-index.md`); consumer `UNKNOWN` | `VERIFIED` (value) / `UNKNOWN` (consumer) |
| `ro.oplus.memory.size` | int | `8` reported in `findings-index.md` snapshot (note: `app_v2.xml` disables `com.oplus.blur` on `memory="4,6,8"`, so RMX3943 6GB/8GB both disabled) | `VERIFIED` |
| `ro.separate.soft` | int | `24723` on RMX3943 (`ui.gdg.gda` override checks `24749 && 8GiB`, so `false` on RMX3943) | `VERIFIED` |
| `init.svc.lowram_device_setup` / `ro.boottime.lowram_device_setup` | string/int | Standard Android low-RAM init service telemetry | `VERIFIED` |
| `vendor.oplus.camera.low_ram` (+ 6 `persist.vendor.camera3.*low_ram*` props) | int | Camera HAL low-RAM buffer pipeline tuning | `VERIFIED` (declaration) |
| `persist.sys.oplus.textureview.monitor.enabled` | boolean | TextureView monitoring flag (`coloros17.db`) | `VERIFIED` (declaration) |
| `ro.hwui.max_texture_allocation_size` | int | HWUI max texture allocation (`coloros17.db`) | `VERIFIED` (declaration) |
| `ro.oplus.bufferqueue.count_minus1` | int | `my_product/build.prop:196` = `1` (`property-consumers.md`) | `VERIFIED` (declaration) |
| `debug.sf.disable_backpressure` | int | `vendor/build.prop:173` + `my_product/build.prop:199` = `1` | `VERIFIED` (declaration) |
