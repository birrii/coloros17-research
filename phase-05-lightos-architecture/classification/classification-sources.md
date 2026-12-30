# Classification Sources & Group A Identifier Dossier

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification
> **Scope:** Mandatory Group A core LightOS classification identifiers (spec §6), related device-class properties, and all discovered classification strings across `RMX3943`, `PMX110`, `CPH2767`, `oplus_ossi_dump`, and spec §5.6 (`RMX3951`).
> **Note:** Exact OEM spellings (`oplus.software.windowanimaiton.light`, `HIGN_END`) are preserved verbatim.

---

## 1. Group A — Core LightOS Classification Identifiers

| Identifier | `RMX3943` Declaration / Runtime Value | Verified Consumers & Behavior | Numeric Scale / Semantics | Evidence Level |
|---|---|---|---|---|
| `ro.oplus.lightos` | `my_product/build.prop:102,127` = `true`<br>`my_stock/build.prop:17` = `true`<br>`getprop.txt:2556` = `true` | `OplusPlatformLevelUtils.<clinit>` (`oplus-framework.jar`) caches `IS_LIGHT_OS = getBoolean("ro.oplus.lightos", false)`. When `ro.oplus.animationlevel` is unset (`0`), `getPlatformAnimationLevel()` returns `1` (`LEVEL_LOW`). Also read by `ActivityRecordExtImpl` (`oplus-services.jar`). | Boolean (`true` = LightOS platform fallback) | `VERIFIED` (`ws3.3-framework.md:82`, `config-symbols.json`) |
| `ro.oplus.lightos.ams` | **Not found** in `research.db`, `config-symbols.json`, or `external_dumps/` | **No occurrence in inspected scope.** Possibly used on another SKU (reported on `RMX3951` in spec §5.6). | `UNKNOWN` | `UNKNOWN` |
| `ro.oplus.os_type` | `my_stock/build.prop:22` = `light_low`<br>`getprop.txt:2573` = `light_low` | SystemUI `FeatureOption` (`isLightBase`), `com.oplus.keyguard.util.FeatureOption`, `oplus-framework` `ZygoteProcessExtImpl`, `services` `ComponentResolver`. **All compare `== "light_base"` (never `"light_low"`).** Override channel `debug.ro.oplus.os_type` is unset. | String enum (`full`, `light_base`, `light_low`). On `RMX3943`, every `== "light_base"` gate evaluates **`false`**. | `VERIFIED` (`F-3.3-12`, `ws3.3-framework.md:211-214`) |
| `ro.oplus.image.my_stock.type` | `GDPR_realme-Light` (`research.db:occurrences`, `prop.txt`) | Partition build/SKU variant identifier (no direct Java animation gate verified in repo). | String (`GDPR_realme-Light`, `export_realme-Light`, `domestic_OPPO`, `export_OnePlus`) | `VERIFIED` (declaration) / `UNKNOWN` (runtime consumers) |
| `ro.oplus.animationlevel` | **Unset** anywhere on `RMX3943` (default `0`). Reference mod `Blurnie:system.prop` sets `3`. | `OplusPlatformLevelUtils.<clinit>` reads `getInt("ro.oplus.animationlevel", 0)`. If in `[1..3]`, returns it directly; otherwise falls back to `IS_LIGHT_OS` → `1` (`LEVEL_LOW`), else `sGpuLevel`, else `3`. | **Inverted vs `persist.sys.oplus.anim_level`:** `1 = LEVEL_LOW`, `2 = LEVEL_MIDDLE`, `3 = LEVEL_HIGH`. | `VERIFIED` (`ws3.3-framework.md:83-88`, `property_consumers:133`) |
| `ro.oplus.gaussianlevel` | `my_product/build.prop:105,130` = `1`<br>`getprop.txt:2510` = `1` | `OplusPlatformLevelUtils.<clinit>` reads `getInt("ro.oplus.gaussianlevel", 0)` → `getPlatformGaussianLevel()` returns `1`. `OplusBlurViewUtils.getGaussianLevelSupport()` checks `getPlatformGaussianLevel() != 1` → **`false` at every tier** on `RMX3943`. | `1 = LEVEL_LOW` (blur unsupported in `OplusBlurViewUtils`), `2 = MID`, `3 = HIGH`. | `VERIFIED` (`F-3.3-07`, `ws3.3-framework.md:84,89-91`) |
| `ro.oplus.blo.level` | **Absent on `RMX3943`** (present on `PMX110` `my_stock/build.prop:24` = `1`) | No verified consumer in acquired `RMX3943` decompiled reports (`bloConfig=true` appears in `sys_osense_feature_common_config.xml`). | Int (`1` on `PMX110`); meaning `UNKNOWN` without consumer code. | `VERIFIED` (declaration on `PMX110`) / `UNKNOWN` (consumer) |
| `persist.sys.oplus.platformlevel` | `getprop.txt` = `c:2,g:2` | Observed at runtime in Phase 02 (`prop.txt`). No decompiled reader cited in Phase 03 `property_consumers` table (`research.db`). | String `c:<cpu>,g:<gpu>` (`c:2,g:2` = mid CPU, mid GPU on `MT6835`). | `VERIFIED` (runtime value) / `INFERRED` (consumer role) |

---

## 2. Adjacent Device-Classification Properties (Audited in Phase 03.2)

These properties frequently appear alongside Group A in `build.prop` or community discussions and were explicitly checked in Phase 03.2:

| Property | `RMX3943` Value | Verified Consumer(s) | Participates in Animation/Blur Gating? | Evidence |
|---|---|---|---|---|
| `ro.oplus.ltw.ability_level` | `light` (`my_product/build.prop:251`, `getprop.txt:2557`) | `oplus-services` `CrossDeviceService` (`FEATURE_LTW_ABILITY_LEVEL`) | **No** (cross-device continuity only) | `VERIFIED` (`F-3.3-13`) |
| `ro.oplus.fusionlight` | `true` (`my_product/build.prop:95=false, 120=false, 143=true`, last wins) | `OplusEventTracker`, `SensorServiceExtImpl.isUsingOplusFusionLightExtImpl()` | **No** (dual light-sensor CT fusion) | `VERIFIED` (`F-3.3-11`) |
| `ro.oplus.4gb_device` | `false` (`getprop.txt:2461`) | `ScrimUtil.<clinit>` (`IS_4GB_DEVICE`), `OplusTheiaScreenMonitor` / `TheiaManagerService` | Minor (`false` on `RMX3943`, so low-RAM branch off) | `VERIFIED` (`ws3.3-framework.md:219-221`) |
| `ro.vendor.oplus.config.go` | `true` (`prop.txt`) | No consumer recorded in Phase 03 `property_consumers` | `UNKNOWN` | `VERIFIED` (declaration) / `UNKNOWN` (consumer) |
| `ro.oplus.product.series` | `C_series` (`prop.txt`) | Build/product identity (`Find_series` on `PMX110`, `OnePlus_Ace_Series` on `CPH2767`) | `UNKNOWN` | `VERIFIED` (declaration) |

---

## 3. Classification Strings Discovered Across Repo & External Dumps

### 3.1 `ro.oplus.os_type` Values
| String | Observed Builds | Observed Code Checks |
|---|---|---|
| `light_base` | None of the 4 repo builds (spec §6 target string) | **All** inspected `os_type` checks in SystemUI, Keyguard, `oplus-framework`, and `services` test `== "light_base"` (`F-3.3-12`). |
| `light_low` | `RMX3943_C17_EU` (and `RMX3951` per spec §5.6) | Never matched by `== "light_base"` gates! |
| `full` | `PMX110_C17_CN`, `CPH2767_OOS16_IN` | Standard flagship / non-LightOS OS type. |

### 3.2 `ro.oplus.image.my_stock.type` Values
| String | Observed Builds | Lineage Notes |
|---|---|---|
| `GDPR_realme-Light` | `RMX3943_C17_EU` (ColorOS 17) and historical `RMX3943_15.0.0.1011(EX01)` (spec §5.1) | EU/EEA GDPR LightOS realme build |
| `export_realme-Light` | `OPLUS_OSSI_C15_LIGHT` (`RE607CL1`, ColorOS 15) and `RMX3951` (spec §5.6) | Non-GDPR global/export LightOS realme build |
| `domestic_OPPO` | `PMX110_C17_CN` (and `PMW110` per spec §5.5) | China flagship OPPO build |
| `export_OnePlus` | `CPH2767_OOS16_IN` (OxygenOS 16) | Global/India OnePlus build |

### 3.3 Additional Discovered Classification Strings (`research.db:occurrences`)
| Mechanism / Key | Values Discovered | Observed Builds |
|---|---|---|
| `com.oplus.wallpapers.os_version_type` | `LIGHT_WEIGHT` vs `FULL_WEIGHT` | `LIGHT_WEIGHT`: `RMX3943_C17_EU`; `FULL_WEIGHT`: `PMX110_C17_CN`, `CPH2767_OOS16_IN` |
| `oplus.software.support_gp.product_*` | `product_light` vs `product_full` | `product_light`: `OPLUS_OSSI_C15_LIGHT`; `product_full`: `PMX110_C17_CN`, `CPH2767_OOS16_IN` |
| `ro.oplus.product.series` | `C_series`, `Find_series`, `OnePlus_Ace_Series` | `RMX3943`/`OPLUS_OSSI` vs `PMX110` vs `CPH2767` |
| `ro.oplus.ltw.ability_level` | `light` vs `full` | `RMX3943` vs `PMX110` |
| `app_feature` `light_os` / `light_weight_os` flags | `andes.oplus.documentsreader.high_level_light_os=true`, `com.oplus.calculator.light_weight_low=true`, `com.android.settings.light_func`, `oplus.software.light.preload=true`, `oplus.software.pms_light_dexopt=true`, `com.oplus.sys_opt.light_os_level=2`, `com.android.systemui.kg_light_os_level=2`, `athena.kill.light.os` | `RMX3943_C17_EU` (see `research.db:occurrences`) |

---

## 4. Formal Evidence Record

### `L-CLS-05` — `ro.oplus.os_type` checks only match `"light_base"`, leaving `RMX3943` (`"light_low"`) false at every `os_type` gate
- **Evidence level:** `VERIFIED` (Phase 03.2 `F-3.3-12`)
- **Firmware identity:** `RMX3943_17.0.0.110(EX01)`
- **Device identity:** `RMX3943` / `RE6092`
- **Package:** `com.android.systemui`, `oplus-framework.jar`, `services.jar`
- **Configuration mechanism:** Read-only system property + debug override (`debug.ro.oplus.os_type`)
- **Original identifier:** `ro.oplus.os_type`
- **Source artifact:** `phase-03-static-reverse-engineering/research.db:static_findings` (`F-3.3-12`), `workstream-reports/ws3.3-framework.md:211-214`
- **Source class and method:** `com.oplusos.systemui.common.feature.FeatureOption` (`isLightBase`), `com.oplus.keyguard.util.FeatureOption`, `ZygoteProcessExtImpl`, `ComponentResolver`
- **Source line or bytecode offset:** `my_stock/build.prop:22` (`ro.oplus.os_type=light_low`), `getprop.txt:2573`
- **Minimal relevant excerpt:** `if (!Intrinsics.areEqual(SystemProperties.get("ro.oplus.os_type", ""), "light_base") && !Intrinsics.areEqual(SystemProperties.get("debug.ro.oplus.os_type", ""), "light_base")) z = false;`
- **Technical explanation:** Because all inspected Java gates test literal equality against `"light_base"`, `RMX3943`'s `"light_low"` does **not** activate them. Light-tier behavior is instead enforced by `ro.oplus.lightos=true`, `ro.oplus.gaussianlevel=1`, and XML feature flags.
- **Dependencies:** None (`debug.ro.oplus.os_type` is unset).
- **Known limitations:** Unacquired packages (e.g., OEM apps outside Phase 03.1 `dump/`) could still compare against `"light_low"`.
- **Contradictory evidence:** Earlier Phase 02 notes assumed `ro.oplus.os_type=light_low` directly selected `light_low` framework asset bundles; Phase 03.2 disproved that for SystemUI/framework/services.
- **Relevance to RMX3943:** Prevents false assumptions about what changing `ro.oplus.os_type` would do.
- **Relevance to Blurnie:** Do not use `ro.oplus.os_type == "light_low"` as a proxy for LightOS behavior without checking which subsystem actually reads it.
