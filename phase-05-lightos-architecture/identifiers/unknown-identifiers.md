# Unknown & Unresolved Identifiers

**Target firmware:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.  
This file tracks every mandatory, runtime-observed, or keyword-discovered identifier whose consumer, semantics, or presence on RMX3943 remains `UNKNOWN` without raw APK / native binary inspection.

---

## 1. Mandatory Identifiers with Zero Inspected Evidence / Unknown Consumer

| # | Identifier | Group | Status on RMX3943 | What Is Known | Why Unresolved |
|---|---|---|---|---|---|
| 1 | `ro.oplus.lightos.ams` | A | Absent in `coloros17.db` | Observed `= true` in external `RMX3951` sample (`export_realme-Light`, spec §5.6) | No consumer in acquired RMX3943 decompiled trees; retail OS revision of RMX3951 unresolved |
| 2 | `ro.oplus.blo.level` | A | Absent in `coloros17.db` | Declared `= 1` on `PMX110_C17_CN` | Purpose and reader `UNKNOWN` |
| 3 | `persist.sys.oplus.platformlevel` | A | `c:2,g:2` at runtime | CPU tier 2 / GPU tier 2 string | 0 Java consumers indexed in `research.db`; may be parsed natively or in unindexed `oplus-framework` class |
| 4 | `persist.sys.oplus.default_smooth_weight` | B | Absent in `coloros17.db` | Historical C15 default `170` in `RoundCornerUtil` (`/100.0 != 2.0`) | C17 RMX3943 live value & exact bytecode reference `UNKNOWN` (requires raw APK) |
| 5 | `persist.sys.wallpaperanimation.enable` | B | `true` at runtime | Present in runtime `getprop` | 0 consumers indexed in `research.db` |
| 6 | `ro.surface_flinger.media_panel_bg_blur` | C | Absent on RMX3943 | `MOD_ECOSYSTEM_REF = 1` | No consumer in acquired set |
| 7 | `ro.sf.blurs_are_expensive` | C | Absent in DB | Standard AOSP RenderEngine property | No occurrence in acquired RMX3943 files; native SF check unverified |
| 8 | `persist.sys.sf.disable_blurs` | C | Absent in DB | Standard AOSP blur disable property | No occurrence in acquired RMX3943 files; native SF check unverified |
| 9 | `persist.sys.oplus.systemui.dynamic_blur` | C | Absent in DB | Listed in spec §6 Group C | Zero rows in `coloros17.db`, `research.db`, and `phase-04` logs |
| 10 | `persist.sys.oplus.material_blur_switch` | C | Absent in DB | Listed in spec §6 Group C | Zero rows in `coloros17.db`, `research.db`, and `phase-04` logs |
| 11 | `persist.oplus.flexible.blur_snapshot_enable` | C | Absent in DB | Listed in spec §6 Group C | Zero rows in `coloros17.db`, `research.db`, and `phase-04` logs |
| 12 | `ro.launcher.blur.appLaunch` | C | Absent on RMX3943 | `MOD_ECOSYSTEM_REF = 0` | No consumer in acquired set |
| 13 | `system_material_blur_changed_by_user` | C | Absent in DB | Community research lead (spec §5.7) | Never sampled in `phase-04-runtime/evidence-log.md`; no consumer indexed |
| 14 | `ro.oplus.osense_app_memcg` | E | Absent on RMX3943 | `true` on `PMX110_C17_CN` & `CPH2767_OOS16_IN` | Consumer not in acquired Java decompilation |
| 15 | `ro.oplus.tstage.optimization` | E | Absent on RMX3943 | `true` on `PMX110_C17_CN` | Consumer not in acquired set |
| 16 | `ro.oplus.osense.omq_enable` | E | Absent on RMX3943 | `true` on `PMX110_C17_CN` | Consumer not in acquired set |
| 17 | `ro.oplus.preload.miniprogram` | E | `true` at runtime | Also `true` on `PMX110_C17_CN` | Consumer not indexed |
| 18 | `ro.oplus.iopgp.enable` | E | `true` at runtime | Also `true` on `PMX110_C17_CN` | Consumer not indexed (likely native/daemon) |
| 19 | `persist.sys.gfxtrim.enable` | E | Absent on RMX3943 | `true` in `OPLUS_OSSI_C15_LIGHT` | Consumer not indexed |
| 20 | `athena.boot.optimize.delay.ms` | E | Absent on RMX3943 | `long:210000` in `OPLUS_OSSI_C15_LIGHT` | Consumer in Athena package not in acquired set |

---

## 2. Runtime-Observed Properties Without Identified Consumer (`F-4.07`)

From `phase-04-runtime/findings.md` F-4.07 and `evidence-log.md` S0.1:

| Property | RMX3943 Runtime Value | Notes |
|---|---|---|
| `sys.oplus.blur_enable` | `1` | Present at runtime; 0 consumers in acquired decompiled trees. May be read by native code or an unacquired APK. |
| `sys.oplus.live_blur` | `1` | Same as above. |
| `sys.oplus.support_blur` | `1` | Same as above. |

---

## 3. Per-App `light_os` AppFeatures Declared Without Indexed Consumers

All of the following are **verified declarations** in `coloros17.db` (mostly `my_product` or `my_stock` XML), but their consuming app APKs were not decompiled in Phase 03:

- `com.oplus.ai.magicstudio.light_os.level` (`int:2`)
- `com.oplus.oassist.light_os_level` (`int:2`; flagship `PMX110` = `0`)
- `com.oplus.weather.light_os` (`boolean:true`)
- `com.oplus.smartsidebar.light_os` (`int:2`)
- `oplus.ptc.light_os_level` (`int:2`)
- `os.graphic.gallery.light_os_level` (`int:2`)
- `com.oplus.permission.light_os_level` (`int:2`)
- `com.oplus.deepthinker.lightweight.flag` (`int:1`)
- `com.android.systemui.kg_light_os_level` (`int:2`)
- `com.oplus.sys_opt.light_os_level` (`int:2`)
- `com.oplus.location.light_os_level` (`int:2`)
- `athena.kill.light.os` (declared, row-existence)
- `com.oplus.ridermode.light_os` (`int:4`; flagship `PMX110` = `0`)
- `com.oplus.wallpapers.wallpaper_blur` (`int:0`)
- `com.oplus.wallpapers.os_version_type` (`LIGHT_WEIGHT`; flagship = `FULL_WEIGHT`)
- `os.tool.onetrace.liteos.*` (5 flags, all `boolean:false`)

---

## 4. Scope Limitation Note

Per Phase 05.1 spec §18 & §21: **zero hits in acquired artifacts does not prove global non-existence.** Raw RMX3943 APKs (`SystemUI.apk`, `OplusLauncher.apk`, `framework.jar`, `oplus-framework.jar`, `oplus-services.jar`, `BlurService.apk`), native libraries (`libgui.so`, `librenderengine`, `surfaceflinger`), and per-app APKs (Gallery, Weather, SmartSidebar, Athena, OAssist, MagicStudio) are not checked into this workspace.
