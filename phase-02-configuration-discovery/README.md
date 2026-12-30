# Phase 02 — ColorOS 17 Deep Configuration Discovery

## Overview

Phase 02 extends the Phase 01 knowledge base by autonomously discovering, retrieving, normalizing, and differentially analyzing `my_stock`, `my_product`, `my_region`, `my_manifest`, runtime `getprop` dumps, overlay manifests, and ColorOS 17 open-source SystemUI/property tooling.

> [!IMPORTANT]
> Strictly zero device modifications or local firmware binary executions were performed. All external files analyzed are static text, XML, JSON, `.prop`, manifest lists (`all_files.txt`), and public GitHub modding source code.

## Primary Findings Summary

1. **`my_extension` Architectural Finding:** Neither exact target (`RMX3943`, `ro.oplus.components.list=base,my_product,my_heytap,my_stock,my_region,my_carrier,my_bigball,my_manifest`) nor flagship ColorOS 17 CN (`PMX110`, `21,085` files) nor OxygenOS 16 (`CPH2767`, `20,598` files) mounts a standalone `/my_extension` root partition. Instead, OPlus's extension configuration layer lives under `/<partition>/etc/extension/` across `my_product`, `my_stock`, `my_region`, and `my_carrier` (plus `/my_product/etc/permissions/`, `/my_stock/etc/permissions/`, and `/<partition>/overlay/` RRO APKs).
2. **ColorOS 17 Flagship Reference Acquired:** Retrieved `247` static configuration files and `all_files.txt` (`21,085` paths) from public ColorOS 17 flagship dump `PMX110` (`OPPO Find X10 Pro Max`, `PMX110_17.0.0.109(CN01)`, `MT6995`), plus `264` files from `CPH2767` (OxygenOS 16 `SM8845`), `188` files from `oplus_ossi_dump` (ColorOS 15 realme LightOS), and `5` public ColorOS modding codebases (`c17-statusbar`, `TrueColorOS`, `matte`, `Blurnie`, `cn2global`).
3. **`RMX3943` Target Dump Fully Indexed:** Indexed all `167` static files in local `oplus_dump` (`148` in `my_product`, `19` in `my_stock`) and all `3,488` lines (`3,485` distinct property occurrences) of `prop.txt`.
4. **Root Cause of `persist.sys.oplus.anim_level=1` Visual Inconsistencies (§8):** Confirmed by cross-referencing `RMX3943` configs against `PMX110` (`ro.oplus.os_type=full`), `Matte.java` (`ScrimUtil.DEBUG_LEVEL`), and `TrueColorOS` (`debug.systemui.gaussblur_level`, `system_material_blur_enable`, `animationBlurrySwitch`): setting `anim_level=1` puts motion/tier branches in a split state against unflipped `LightOS` XML kill-switches (`gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `OVERLAY_DISABLED`, `LIGHT_WEIGHT`, `disable_volume_blur`) and `sys.oplus.blur.level=3` + `ro.oplus.gaussianlevel=1`.

## Directory Map

| Path | Purpose | Status |
| :--- | :--- | :--- |
| [research-log.md](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/research-log.md) | Chronological Phase 02 execution and query log | Complete |
| [sources.md](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/sources.md) | Verified source registry with URLs and dates | Complete |
| [source-acquisition/firmware-index.json](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/firmware-index.json) | Machine-readable build inventory (`5` build profiles) | Complete |
| [source-acquisition/acquisition-log.md](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/acquisition-log.md) | Partition retrieval, extraction, and fallback details | Complete |
| [source-acquisition/provenance.jsonl](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/provenance.jsonl) | Per-file SHA-256 provenance ledger (`867` source files) | Complete |
| [database/coloros17.db](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/database/coloros17.db) | Normalized SQLite configuration database (`10,935` occurrences) | Complete |
| `database/*.jsonl` | Exported `features`, `properties`, `configurations`, `packages`, `overlays`, `occurrences` | Complete |
| `catalogues/*.md` | Domain catalogues (`hidden-features`, `system-properties`, `oplus-software`, `launcher`, `systemui`, `resource-overlays`, `unknown-identifiers`) | Complete |
| `comparisons/*.md` | Cross-device, cross-version, and raw key-value diff analyses | Complete |
| `reports/*.md` | Executive summary (including `anim_level` deep dive), safe customizations, coverage, missing evidence | Complete |

## Database Coverage Snapshot (`coloros17.db`)

| Table | Unique Records |
| :--- | :---: |
| `firmware_builds` | `5` |
| `sources` | `867` |
| `features` | `1,503` |
| `properties` | `3,757` |
| `configurations` | `875` |
| `packages` | `344` |
| `overlays` | `290` |
| `occurrences` | `10,935` |
