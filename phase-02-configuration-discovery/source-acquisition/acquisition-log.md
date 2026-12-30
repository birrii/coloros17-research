# Phase 02 Source Acquisition Log

## Acquisition Strategy Execution

Per Section 2 prioritization:
1. **Tier 1 (Exact Target):** Inspected complete user-supplied [oplus_dump](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/oplus_dump) (`167` files) and [prop.txt](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/prop.txt) (`3,488` lines).
2. **Tier 1 Public Mirror Search:** Searched GitHub, GitLab, XDA, 4PDA, and firmware indexes for public `RMX3943` / `RE6092` / `24723` ColorOS 17 firmware dumps or extracted partitions. Confirmed `RMX3943` maps to `realme 14x 5G` / `realme C75 5G` (`MT6835`), and confirmed **no public extracted ColorOS 17 partition tree for `RMX3943` exists** on GitHub/GitLab at the time of research (`2026-12-30`).
3. **Tier 4/5 Public ColorOS 17 Firmware Acquired (`PMX110`):** Retrieved extracted `my_stock`, `my_product`, `my_region`, `my_manifest`, `my_heytap`, `my_bigball`, `my_carrier`, `product`, `system_ext`, `build.prop`, and `all_files.txt` (`21,085` paths) from `https://gitlab.com/rama-firmware-dumps/oppo/PMX110` (OPPO Find X10 Pro Max, `MT6995`, ColorOS 17 `CP2A.260605.016`).
4. **Tier 6 Cross-Version & Cross-Tier References Acquired:**
   - `noescape-firmware-dumps/ONEPLUS/CPH2767`: OnePlus 15R (`SM8845`, OxygenOS 16 `BP2A.250605.015`, `264` config files + `20,598` path index).
   - `DroidDumps/oplus_ossi_dump`: OPlus ColorOS 15 `LightOS` realme dump (`24700` / `AP3A.240617.008`, `188` config files + `15,762` path index).
5. **Public Mod & Decompilation Codebases Cloned (`external_mods/`):**
   - `thedeadunknown/TrueColorOS`, `nathanrodrigues2111/matte`, `SANWU5/c17-statusbar`, `Kartrexofficial/Blurnie`, `AndroPlus-org/magisk-module-oplus-cn2global`.

## Partition Verification: Status of `my_extension` vs `etc/extension/`

Across every inspected ColorOS 15, OxygenOS 16, and ColorOS 17 firmware dump, `ro.oplus.components.list` and `ro.build.oplus_ext_partitions` were verified:

| Build | `ro.build.oplus_ext_partitions` | `my_extension` Paths in `all_files.txt` | Actual Extension Config Directories |
| :--- | :--- | :---: | :--- |
| `RMX3943` (C17 EU) | `my_engineering my_product my_heytap my_stock my_region my_carrier my_preload my_bigball my_company` | N/A (not in list) | `/my_product/etc/extension/`, `/my_stock/etc/extension/` (observed) |
| `PMX110` (C17 CN) | `... my_company my_aimodel` (no `my_extension`) | `0 / 21,085` | `/my_product/etc/extension/`, `/my_stock/etc/extension/`, `/my_region/etc/extension/`, `/my_carrier/...` |
| `CPH2767` (OOS16 IN) | `my_engineering my_product ... my_company` (no `my_extension`) | `0 / 20,598` | `/my_product/etc/extension/`, `/my_stock/etc/extension/`, `/my_region/etc/extension/` |
| `oplus_ossi_dump` (C15) | `my_engineering my_product ... my_company` (no `my_extension`) | `0 / 15,762` | `/my_product/etc/extension/`, `/my_stock/etc/extension/`, `/my_region/etc/extension/` |

**Conclusion (VERIFIED):** Modern OPlus ColorOS 15–17 builds do **not** ship a standalone `my_extension` partition image; extension feature XMLs live in `/<partition>/etc/extension/` across `my_product`, `my_stock`, `my_region`, and `my_carrier`. Note that `PMX110` introduces a new extension partition, **`my_aimodel`** (`ro.oplus.image.my_aimodel.type=domestic_MTK_MT6995`).

## Unacquired / Excluded Public Candidates

| Repo | Reason Excluded | Impact |
| :--- | :--- | :--- |
| `rama-firmware-dumps/oppo/PMW110` | Partial git checkout hit upstream Windows NTFS invalid filename `bootimg/01_dtbdump_!"~0+"l!.dtb`, and raw GitLab web endpoints returned `HTTP 429` | Low — identical `CP2A.260605.016` Find X10 sibling already represented by full `PMX110` extraction |
| `rama-firmware-dumps/oppo/PJV110` | Same `bootimg/` NTFS invalid path + GitLab raw `429` rate limit during partial blob fetch | Medium — ColorOS 16 CN mid-tier comparison deferred to `CPH2767` (OOS 16) + `oplus_ossi_dump` (C15) |
| `noescape-firmware-dumps/REALME/RMX3870` | Same partial clone tree-fetch stall under rate limiting | Medium — realme ColorOS 15 LightOS comparison covered by `oplus_ossi_dump` (`realme` `24700` LightOS) |

All raw provenance hashes (`SHA-256` per file) are logged in [provenance.jsonl](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/provenance.jsonl) and structured metadata in [firmware-index.json](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/firmware-index.json).
