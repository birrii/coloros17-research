# Unknown & Unresolved Identifiers Catalogue

Per Section 4 & Section 9, all ambiguous, poorly documented, or vendor-quirk identifiers discovered in Phase 02 are preserved verbatim here with exact provenance and current hypothesis status (`UNKNOWN` / `INFERRED`).

## 1. Contradictory / Dual-State Flags on `RMX3943`

| Identifier | Observed Value / Location | Contradiction / Mystery | Status |
| :--- | :--- | :--- | :--- |
| `sys.oplus.anim_level` vs `persist.sys.oplus.anim_level` | `sys.oplus.anim_level=1` alongside `persist.sys.oplus.anim_level=3` (`prop.txt`) | Both live in `RMX3943`'s `prop.txt` simultaneously with opposite tier semantics (`1` vs `3`); unclear whether init rc initializes `sys.oplus.anim_level=1` by default, whether a prior runtime `setprop` occurred, or whether ColorOS 17 decoupled `sys.oplus.anim_level` from `persist.sys.oplus.anim_level`. | **UNKNOWN** |
| `sys.oplus.high_end_device` | `true` (`prop.txt`) | Coexists with `sys.oplus.device_level=3`, `ro.oplus.os_type=light_low`, `ro.vendor.oplus.config.go=true`, `persist.sys.oplus.platformlevel=c:2,g:2`. Likely checks RAM (`ro.oplus.memory.size=8` GB >= 8GB threshold) independently of SoC/product tier. | **INFERRED** |
| `ro.oplus.fusionlight` / `persist.sys.oplus.fusionlight` | `true` (`prop.txt`) | Enabled on `RMX3943` (`MT6835` LightOS) and flagship `PMX110`, yet `false` on `OPLUS_OSSI` (ColorOS 15 LightOS) and absent on `CPH2767`. Exact consumer class unknown. | **UNKNOWN** |
| `com.android.systemui.apply_light_os_qs_tile` | `boolean:false` (`RMX3943` `my_product/etc/extension/com.oplus.app-features.xml`) vs no-value `declared` on `OPLUS_OSSI` | Explicitly `false` on `RMX3943` alongside `com.android.systemui.light_os` and `qs_deform_enable=true`. Likely decouples ColorOS 17 QS tile deformation/render path from legacy LightOS QS tile fallback. | **INFERRED** |
| `com.android.systemui.enable_soa_vfx_in_light_os` | `boolean:true` (`RMX3943` `my_product`) | Absent from `PMX110`, `CPH2767`, and `OPLUS_OSSI`; what "SOA VFX" (`Shader/Spring/...` or `SystemUI ...` VFX) specifically toggles inside LightOS requires SystemUI bytecode inspection. | **UNKNOWN** |
| `ro.oplus.gaussianlevel` | `1` (`RMX3943` `prop.txt`) | Absent from `PMX110` and `CPH2767` `my_product/build.prop`; `Blurnie` writes `3`. Probably injected by `vendor`/`system_ext` build.prop or LightOS init. | **INFERRED** |

## 2. Typo & Legacy Vendor Identifiers Preserved Verbatim

- `oplus.software.windowanimaiton.light` — Misspelled `"animaiton"` present verbatim in both `RMX3943` (`my_product/etc/extension/com.oplus.oplus-feature.xml`) and `OPLUS_OSSI` (ColorOS 15). Must retain exact typo if overridden or referenced. (**VERIFIED**)
- `com.opus.systemui.disable_qs_list` (`weixinpay,osie,lris`) — Uses `com.opus.` instead of `com.oplus.` across `RMX3943`, `PMX110`, `CPH2767`, and `OPLUS_OSSI`. (**VERIFIED**)
- `com.oplus.ai.magicstuido.enable_h5_account` (`RMX3943` `my_stock`) — Typo `"magicstuido"` in `app_feature` name. (**VERIFIED**)
- `oplus.software.pms_oplus_otadexopt_disabled` (`RMX3943` `my_stock`) — Active `<oplus-feature>` disabling OTA dexopt path; exact difference from `persist.oplus.odrefresh.full_fallback=true` unclear. (**UNKNOWN**)

## 3. Performance, Scheduling & Debug Identifiers Needing Code Inspection

| Identifier | Location / Observed Value | Question Requiring Phase 3 Analysis |
| :--- | :--- | :--- |
| `andes.oplus.documentsreader.high_level_light_os` | `boolean:true` (`RMX3943` `my_stock`) | Specific AI/Document Reader feature restriction in LightOS |
| `oplus.ptc.light_os_level` | `int:2` (`RMX3943` `my_stock`, `OPLUS_OSSI` `my_stock`) | Consumer service (`ptc` = background task/policy controller or predictive task controller?) |
| `ro.oplus.pkat.args` | `2` (`RMX3943` `prop.txt`) | Meaning of argument `2` in ColorOS 17 `pkat` subsystem |
| `sys.oplus.cvt.enable` / `sys.oplus.cvt.manager` | `3` / `1` (`RMX3943` `prop.txt`) | Consumer (`ColorOS Vision/VRR/Conversion Tuning?`) |
| `debug.sf.OplusDumpState` | `3836` (`RMX3943` `prop.txt`) | Dynamic SurfaceFlinger dump state bitmask/PID updated at runtime |
| `ro.oplus.bufferqueue.count_minus1` | `1` (`RMX3943` `prop.txt`) | BufferQueue depth reduction on budget GPU (`Mali-G57 MC2`) to save RAM; possible frame-pacing impact |
| `persist.sys.oplus.unirender.upgrade_migrate_ver` | `V.R4T2.5173371-2a1e6b0-2a30d7c` (`RMX3943` `prop.txt`) vs `ro.oplus.sys.unirender.composeuni.enable=1` (`PMX110`) | Whether ColorOS 17 UniRender Compose pipeline partially runs on `RMX3943` or only flagships |
| `com.oplus.os.feature_disabled` / `21` numeric IDs in `com.oplus.deepthinker.component.force_disable` | `501..523;402..406` (`RMX3943` `my_stock`) | Exact DeepThinker engine component ID mapping inside `com.oplus.deepthinker` APK |
| `appfeature.appfunction_schema_comparison.xml` | Present in `RMX3943` `my_product/etc/extension/` | Schema/permission mapping for Android 16/17 AppFunctions (`com.oplus.appfunction`) |
