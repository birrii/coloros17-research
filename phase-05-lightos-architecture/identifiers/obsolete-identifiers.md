# Suspected Obsolete & Ineffective Identifiers (Group F Verdicts)

**Target firmware:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.

Every Group F identifier from spec §6 is classified independently using the **exact 7 categories** mandated by spec §6 Group F:
1. `Active consumer identified.`
2. `Conditional consumer identified.`
3. `Historical implementation only.`
4. `Declaration without identified consumer.`
5. `Third-party invention or unsupported assumption.`
6. `Unresolved external dependency.`
7. `No occurrence in inspected scope.`

---

## 1. Group F Classification Table

| # | Identifier | Mechanism | RMX3943 Value / State | Producers / Readers in Acquired Set | Exact Spec §6 Group F Verdict | Evidence Level |
|---|---|---|---|---|---|---|
| 1 | `sys.oplus.anim_level` | System property | `1` (runtime `getprop`) | **0 consumers, 0 producers** across all decompiled trees (`property-consumers.md` line 45, `H7` REFUTED) | **Declaration without identified consumer.** *(Present in runtime `getprop` snapshot, likely set by an unindexed init/vendor/third-party source; zero consumers in inspected Java/DEX set.)* | `VERIFIED` (zero consumers in acquired set) |
| 2 | `sys.oplus.blur.level` | System property | `3` (runtime `getprop`) | **0 consumers, 0 producers** (`property-consumers.md` line 46) | **Declaration without identified consumer.** | `VERIFIED` (zero consumers in acquired set) |
| 3 | `sys.oplus.device_level` | System property | `3` (runtime `getprop`) | **0 consumers, 0 producers** (`property-consumers.md` line 47) | **Declaration without identified consumer.** | `VERIFIED` (zero consumers in acquired set) |
| 4 | `sys.oplus.high_end_device` | System property | `true` (runtime `getprop`) | **0 consumers, 0 producers** (`property-consumers.md` line 48) | **Declaration without identified consumer.** | `VERIFIED` (zero consumers in acquired set) |
| 5 | `debug.renderengine.graphite` | System property | `false` (runtime `getprop`; `vendor/build.prop` sets `true` at line 66 then `false` at line 262 — last-wins) | **0 consumers** (`property-consumers.md` line 10, `H6` REFUTED). SurfaceFlinger reads `vendor.debug.sf.renderengine.backend`, `persist.renderengine.graphite`, `debug.renderengine.graphite_{preview,preview2,desktop}_optin` instead. | **Declaration without identified consumer.** | `VERIFIED` (`F-3.5-05`, `H6`) |
| 6 | `ro.oplus.display.disable.volume_blur` | System property | `1` (runtime `getprop`; `MOD_ECOSYSTEM_REF=0`) | Exists only as a constant (`VolumeFeatureOption:22`) with **no read site** and no occurrence in the 37 inspected native binaries (`F-3.5-05`). | **Declaration without identified consumer.** *(Marked `UNVERIFIED` in `property-consumers.md` regarding unacquired native/APK code — cannot prove global absence.)* | `VERIFIED` (no reader in acquired set) / `UNKNOWN` (unacquired binaries) |
| 7 | `com.android.systemui.disable_volume_blur` | AppFeature | Declared (`""` / `true` in `my_product` XML; also in `OPLUS_OSSI_C15_LIGHT`) | Exists only as a constant (`FeatureOption:60`) with **no read site** in `SystemUI.apk` (`F-3.5-05`). Volume blur is gated instead by `VolumeMaterialCapability.resolve` (`F-3.5-04`). | **Declaration without identified consumer.** | `VERIFIED` (`F-3.5-05`) |
| 8 | `com.android.systemui.qs_deform_enable` | AppFeature | `boolean:true` (declared on `RMX3943_C17_EU`) | **0 read sites.** `TileDeformOutlineProvider` and `CornerOutlineProvider` never query it; QS tile deformation is unconditional geometry (`F-3.1-13`). | **Declaration without identified consumer.** | `VERIFIED` (`F-3.1-13`) |

---

## 2. Summary of Group F Verdicts

- **Declaration without identified consumer:** **8 / 8** (`sys.oplus.anim_level`, `sys.oplus.blur.level`, `sys.oplus.device_level`, `sys.oplus.high_end_device`, `debug.renderengine.graphite`, `ro.oplus.display.disable.volume_blur`, `com.android.systemui.disable_volume_blur`, `com.android.systemui.qs_deform_enable`).
- **Active / Conditional consumer identified:** **0 / 8**.
- **Historical implementation only:** **0 / 8**.
- **Third-party invention or unsupported assumption:** **0 / 8** *(all 8 physically exist in RMX3943 `getprop`, `build.prop`, or XML declarations — they are dead/dangling OEM flags or unconsumed runtime props, not invented names)*.
- **Unresolved external dependency / No occurrence in inspected scope:** **0 / 8** *(though `ro.oplus.display.disable.volume_blur` and the four `sys.oplus.*` props retain the standard caveat that unacquired vendor/native binaries could theoretically read them)*.

---

## 3. Why Earlier Assumptions Failed

- **Hypothesis H6 (`debug.renderengine.graphite=false` proves graphics backend):** **REFUTED** (`F-3.5-05`). The property is set twice in `vendor/build.prop` (`true:66`, `false:262`) and is not read by SurfaceFlinger.
- **Hypothesis H7 (`sys.oplus.anim_level=1` vs `persist.sys.oplus.anim_level=3` is intentional split):** **REFUTED** (`F-3.3-02/03`, `property-consumers.md`). `sys.oplus.anim_level` has zero consumers and zero producers; it must **not** be used to explain any visual or performance behavior.
- **Volume blur decoy pair:** Both `ro.oplus.display.disable.volume_blur` and `com.android.systemui.disable_volume_blur` are dangling declarations; actual volume panel blur capability is controlled by `VolumeMaterialCapability.resolve` (`persist.sys.oplus.anim_level`, `com.android.systemui.volume_dynamic_blur.enable`, and `superPowerSave`, `F-3.5-04`).
- **QS deformation decoy:** `com.android.systemui.qs_deform_enable` is declared `true` but dead (`F-3.1-13`); tile deformation is unconditional pure geometry.
