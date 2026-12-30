# Cross-Device Comparison (5 Reference Profiles)

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification
> **Lineage Note (Spec §5.5):** `PMX110` (OPPO Find X10 Pro Max) and `PMW110` (OPPO Find X10) had byte-identical inspected `my_stock/etc` trees (`domestic_OPPO`) and are treated as **one configuration lineage**. `PMW110` was excluded from local checkout due to Windows NTFS-invalid filename `bootimg/01_dtbdump_!"~0+"l!.dtb` (`acquisition-log.md:32`).
> **Scope Note:** `RMX3951` (spec §5.6) is **not** checked into `external_dumps/` and is included strictly as comparative context from spec §5.6.

---

## 1. Device Identity & Classification Matrix

| Parameter | `RMX3943` (Target) | `PMX110` / `PMW110` (1 lineage) | `CPH2767` | `oplus_ossi_dump` | `RMX3951` (Spec §5.6 only) |
|---|---|---|---|---|---|
| **Commercial Name** | realme 14x 5G | OPPO Find X10 Pro Max / X10 | OnePlus 15R | realme LightOS ref | Unknown retail rev |
| **Codename** | `RE6092` | `OP659FL1` | `OP612DL1` | `RE607CL1` | Not in repo |
| **SoC** | `MT6835` (Dimensity 6300) | `MT6995` (Dimensity 9600 Pro) | `SM8845` (SD 8 Gen 5) | Generic OSSI | Not in repo |
| **OS / API** | ColorOS 17 / API 37 (`oplus.api=40`) | ColorOS 17 / API 37 (`oplus.api=40`) | OxygenOS 16 / API 36 (`oplus.api=38`) | ColorOS 15 / API 35 (`oplus.api=34`) | Unresolved |
| **Region / `my_region.type`** | `EUEX` / `EUEX_all` | `CN` / `CN_all` | `IN` / `IN_all` | `LK` / `LK_all` | Not in repo |
| **`ro.oplus.image.my_stock.type`** | `GDPR_realme-Light` | `domestic_OPPO` | `export_OnePlus` | `export_realme-Light` | `export_realme-Light` |
| **`ro.oplus.os_type`** | `light_low` | `full` | `full` | Absent in inspected props | `light_low` |
| **`ro.oplus.lightos`** | `true` | Absent | Absent | `true` | `true` |
| **`ro.oplus.lightos.ams`** | Not in repo | Not in repo | Not in repo | Not in repo | `true` (spec §5.6) |
| **`ro.oplus.product.series`** | `C_series` | `Find_series` | `OnePlus_Ace_Series` | `C_series` | Not in repo |
| **`persist.sys.oplus.anim_level`** | `4` (stock), `3` (live) | `1` (`my_product/build.prop`) | `1` (`my_product/build.prop`) | `4` (`my_product/build.prop`) | Not quoted |
| **`ro.oplus.ltw.ability_level`** | `light` | `full` | N/A | N/A | Not quoted |
| **`ro.oplus.blo.level`** | Absent | `1` (`my_stock:24`) | Absent | Absent | Not quoted |
| **`com.oplus.wallpapers.os_version_type`** | `LIGHT_WEIGHT` | `FULL_WEIGHT` | `FULL_WEIGHT` | Not in query | Not quoted |
| **`com.oplus.wallpapers.wallpaper_blur`** | `int:0` | Absent | Absent | `int:0` | `int:0` (spec §5.6) |
| **`com.android.launcher.light_weight_os`** | Declared | Absent | Absent | Declared | Declared (spec §5.6) |
| **`oplus.software.adaptive_smooth_animation`** | `true` | `true` | `true` | `true` | Declared (spec §5.6) |
| **In Repo `external_dumps/`?** | Extracted DB/reports | **Yes** (`PMX110/`) | **Yes** (`CPH2767/`) | **Yes** (`oplus_ossi_dump/`) | **No** |

---

## 2. `my_stock/etc/config/app_v2.xml` Cross-Device Comparison

Directly inspected from `phase-02-configuration-discovery/source-acquisition/external_dumps/*/my_stock/etc/config/app_v2.xml` and `phase-04-runtime/findings.md` (`F-4.01`):

| Device | Profile | Total Rule Count | `com.oplus.blur` Rule? | `com.oplus.beaconlink` Rule? | `<enable>` Tag Used? | `<del_disable>` Examples |
|---|---|---|---|---|---|---|
| **`RMX3943`** (C17) | `GDPR_realme-Light` | 31 lines (`1608` B) | **YES — `priority="10" memory="4,6,8"`** | YES — `priority="10" memory="4"` | Not shown in `F-4.01` excerpt | `com.heytap.wallet` (`GlobalWallet.apk`) |
| **`PMX110`** (C17) | `domestic_OPPO` | **8 rules** | **NO** | YES — `priority="10" memory="4"` | NO | None |
| **`CPH2767`** (OOS16) | `export_OnePlus` | **30 rules** | **NO** | NO | **YES** (`compass2` prio `10`, `euicc` prio `6` paired with `disable` prio `10`) | `com.oneplus.mall` (`INOnePlusStore.apk`) |
| **`oplus_ossi_dump`** (C15) | `export_realme-Light` | **30 rules** | **NO** | NO | NO | `com.fintech.life` (`Fineasy.apk`), `com.realmecomm.app` (`RMCommEXP.apk`), `com.realmestore.app` (`RMStoreExp.apk`) |

**Key Finding:** Across all 4 builds where `app_v2.xml` was inspected, **only `RMX3943` disables `com.oplus.blur`**. Even `oplus_ossi_dump` (`export_realme-Light`, ColorOS 15) lacks the `com.oplus.blur` rule, while still disabling `com.oplus.leftscreen`, `com.oplus.aiwidgets`, `com.oplus.dfs`, `com.oplus.rsmcsatellite`, `com.oplus.ttsatellite`, `com.taboola.scoop`, and `ru.yandex.androidkeyboard`.

---

## 3. Regional & Brand Divergence Highlights

- **GDPR / EU (`RMX3943`):** `com.oplusos.sau.forbidSilent=true`, `downloadByDialog=true`, `popUpDialog=true`, `appfeature.export_and_gdpr_application_manager_hide_list.xml`, dynamic `countrySwitch` call-recording rules (36 Western/EU countries disable recording vs 44 prompt).
- **CN (`PMX110`):** `forbidSilent=false`, Breeno (`speechassist.boot_super_breeno`, `INDICATOR_BREENO_ENTRY_ENABLE`), `deepthinker.cn.enable`, `cn.google.services`, `my_aimodel` ext partition, `sys_hummingbird_scene_config.xml` (791 lines), `sys_graphic_enhancement_config.json` (1,044 lines).
- **IN (`CPH2767`):** `export_OnePlus`, `forbidSilent=false`, `ro.oplus.os_type=full`, `persist.sys.oplus.anim_level=1`, `gui-server-eu.allawnos.com` (`my_product`) / `-in` (`my_region`).
- **Coexistence Evidence (`RMX3951`, spec §5.6):** Demonstrates that `ro.oplus.os_type=light_low`, `ro.oplus.lightos=true`, `ro.oplus.lightos.ams=true`, `light_weight_os`, `wallpaper_blur=int:0`, and `oplus.software.adaptive_smooth_animation` can all coexist in a single realme LightOS configuration — identical to the coexistence pattern observed on `RMX3943`.

---

## 4. Formal Evidence Record

### `L-CLS-10` — `com.oplus.blur` exclusion in `app_v2.xml` is unique to `RMX3943` among all 4 builds with inspected `app_v2.xml`
- **Evidence level:** `VERIFIED` (direct file inspection of `PMX110`, `CPH2767`, `oplus_ossi_dump` + Phase 04 `F-4.01` for `RMX3943`)
- **Firmware identity:** `RMX3943_17.0.0.110(EX01)`, `PMX110_17.0.0.109(CN01)`, `CPH2767_16.0.10.500(EX01)`, `OPLUS_OSSI_C15_LIGHT`
- **Device identity:** `RMX3943`, `PMX110`, `CPH2767`, `RE607CL1`
- **Package:** `com.oplus.blur`
- **Configuration mechanism:** `/my_stock/etc/config/app_v2.xml`
- **Original identifier:** `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>`
- **Source artifact:** `external_dumps/{PMX110,CPH2767,oplus_ossi_dump}/my_stock/etc/config/app_v2.xml`; `phase-04-runtime/findings.md:22`
- **Source class and method:** N/A (XML config)
- **Source line or bytecode offset:** `RMX3943` line 20 (`S1i`)
- **Minimal relevant excerpt:** `PMX110` has only `<disable pkg="com.oplus.beaconlink" priority="10" memory="4"/>` with `memory=`. `RMX3943` uniquely has `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>`.
- **Technical explanation:** `app_v2.xml` is a per-SKU package exclusion list. Its exact contents vary by brand, region, OS generation, and memory target; LightOS in ColorOS 15 (`oplus_ossi_dump`) did not disable `com.oplus.blur` in `app_v2.xml`.
- **Dependencies:** `my_stock` partition variant and RAM classification.
- **Known limitations:** Full 31-line `RMX3943` `app_v2.xml` is not checked into repo; `RMX3951` `app_v2.xml` is unavailable.
- **Contradictory evidence:** None.
- **Relevance to RMX3943:** Shows `com.oplus.blur` exclusion is a specific ColorOS 17 `RMX3943` SKU decision, not a universal LightOS rule.
- **Relevance to Blurnie:** Blurnie cannot generalize LightOS package availability from one realme model or OS version to another; it must probe `PackageManager` at runtime per device.
