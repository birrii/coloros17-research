# Phase 02 Research Coverage Report

## 1. Summary Metrics (`coloros17.db`)

- **Firmware Profiles Indexed:** `5` (`RMX3943_C17_EU`, `PMX110_C17_CN`, `CPH2767_OOS16_IN`, `OPLUS_OSSI_C15_LIGHT`, `MOD_ECOSYSTEM_REF`)
- **Total Static Source Files Parsed & SHA-256 Hashed:** `867`
  - `RMX3943_C17_EU`: `168` (`my_product`: `148`, `my_stock`: `19`, `runtime_getprop`: `1`)
  - `PMX110_C17_CN`: `247` + `all_files.txt` (`21,085` ROM paths)
  - `CPH2767_OOS16_IN`: `264` + `all_files.txt` (`20,598` ROM paths)
  - `OPLUS_OSSI_C15_LIGHT`: `188` + `all_files.txt` (`15,762` ROM paths)
- **Catalogued Identifiers:**
  - `1,503` unique feature flags (`app_feature`, `oplus-feature`, `unavailable-*`, `android-feature`)
  - `3,757` unique system properties (`3,485` verified on `RMX3943` runtime)
  - `875` configuration keys (`settings_*`, `osense`, `athena`, `nirvana`, `gamespace`, `graphic_enhancement`, `hummingbird`, `processor`, `privapp`)
  - `344` package names/prefixes
  - `290` overlay APKs (`PMX110`, `CPH2767`, `OPLUS_OSSI`, `cn2global`)
  - `10,935` individual build-path-value occurrences

## 2. Partition Coverage Breakdown (`RMX3943` Target vs Flagship `PMX110`)

| Partition / Artifact Class | `RMX3943` Local Dump Coverage | `PMX110` External Dump Coverage | Notes |
| :--- | :--- | :--- | :--- |
| `my_product/etc/extension/` | **100% (`148/148` files)** | Full (`186` files incl. permissions) | All XMLs, JSONs, country subdirs, OSense/Athena configs parsed |
| `my_stock/etc/extension/` | **100% (`19/19` files)** | Full (`39` files incl. permissions & configs) | All app/oplus features, settings migration maps, OSense decisionmakers parsed |
| Runtime `getprop` | **100% (`3,488` lines)** | Derived from `build.prop`s (`my_product`, `my_stock`, `my_region`, `my_manifest`, etc.) | Runtime props on `RMX3943` include `init.svc.*`, `sys.oplus.*`, `debug.*` |
| `my_region` / `my_carrier` / `my_heytap` | **Missing in `oplus_dump`** (partially visible via `prop.txt`) | Full (`13` `my_region`, `3` `my_carrier`, `1` `my_heytap`) | Needed from `RMX3943` for exact EU region overrides |
| `my_product/etc/permissions/` & `my_stock/etc/permissions/` | **Missing in `oplus_dump`** | Full | Required to confirm `oplus.software.*` hardware/display permissions on `RMX3943` |
| `/overlay/` RRO APKs (`all_files.txt` / APKs) | **Missing in `oplus_dump`** | Full file path index (`66` APKs mapped) | Required to identify `RMX3943` `.24723` overlay targets & `res/` values |
| SystemUI / Launcher / Framework DEX | Out of Phase 02 scope | Class contracts observed via `c17-statusbar` & `matte` | Static bytecode/decompilation deferred to Phase 03 |

## 3. Coverage Limitations

1. **No Public `RMX3943` ColorOS 17 Mirror:** Full `RMX3943` ColorOS 17 (`17.0.0.110`) partition images are not mirrored in public Git repos; Phase 02 relies on user-supplied `oplus_dump` (`etc/extension`) + `prop.txt` paired with flagship `PMX110` ColorOS 17 and realme LightOS `OPLUS_OSSI`.
2. **ColorOS 16 Midrange (`PJV110`) & `RMX3870` GitLab Rate Limits:** Partial clones hit `HTTP 429` and upstream `bootimg/` invalid Windows NTFS filenames; excluded cleanly so only verified intact files entered `coloros17.db`.
3. **Binary APK `resources.arsc` Extraction:** RRO APKs (`com.android.SystemUIResOverlay.*.apk`, `OplusSystemuiResOverlay.apk`) were catalogued by path and partition rather than decoded with `aapt2`/`apktool` in Phase 02.
