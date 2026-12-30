# Phase 02 Sources Registry

All primary firmware dumps, modding repositories, and technical search references consulted in Phase 02 are catalogued below with provenance and evidence classification.

## 1. Local Target Evidence (`RMX3943_17.0.0.110(EX01)`)

| Source | Description | Scope | Evidence Level |
| :--- | :--- | :--- | :--- |
| [oplus_dump](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/oplus_dump) | User-provided static partition extract (`148` files in `my_product/etc/extension/`, `19` files in `my_stock/etc/extension/`) | Primary Target (`RMX3943`) | **VERIFIED** |
| [prop.txt](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/prop.txt) | User-provided `getprop` dump (`3,488` lines, `3,485` distinct keys parsed) | Primary Target (`RMX3943`) | **VERIFIED** |

## 2. Public Firmware & Partition Dumps

| ID | Repository URL | Device / OS | Branch / Date | Files Indexed | Evidence Level |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `PMX110` | https://gitlab.com/rama-firmware-dumps/oppo/PMX110 | OPPO Find X10 Pro Max (`OP659FL1`, `MT6995`), ColorOS 17 (`PMX110_17.0.0.109(CN01)`, `CP2A.260605.016`) | `sys_mssi_64_cn_armv82-user-17-CP2A.260605.016-1789749211753-release-keys` (`2026-09-19`) | `247` + `all_files.txt` (`21,085` paths) | **VERIFIED** |
| `CPH2767` | https://gitlab.com/noescape-firmware-dumps/ONEPLUS/CPH2767 | OnePlus 15R (`OP612DL1`, `SM8845`), OxygenOS 16 (`CPH2767_16.0.10.500(EX01)`, `BP2A.250605.015`) | `BP2A.250605.015` (`2026-08-10`) | `264` + `all_files.txt` (`20,598` paths) | **VERIFIED** |
| `oplus_ossi_dump` | https://github.com/DroidDumps/oplus_ossi_dump | OPlus `oplus_ossi` (`24700` realme LightOS reference), ColorOS 15 (`AP3A.240617.008`) | `sys_mssi_64_cn_armv82-user-15-AP3A.240617.008-1750412842106-release-keys` (`2025-03-25`) | `188` + `all_files.txt` (`15,762` paths) | **VERIFIED** |

## 3. Open-Source ColorOS / OPlus Customizations & Reverse-Engineering Repos

| Repository | URL | Focus | Key Technical Artifacts Observed | Evidence Level |
| :--- | :--- | :--- | :--- | :--- |
| `c17-statusbar` (`SANWU5`) | https://github.com/SANWU5/c17-statusbar | ColorOS 17 SystemUI LSPosed module (OnePlus 13 / ColorOS 17) | Live ColorOS 17 blur/shader/material class names (`com.oplus.posteffect.*`, `AutoBlurDrawable`, `PlatformBlurHelper`, `NotificationBlurMode`, `OplusMaterialUtil`) | **VERIFIED** (source & validation stubs) |
| `matte` (`nathanrodrigues2111`) | https://github.com/nathanrodrigues2111/matte | ColorOS 17 notification blur/scrim controller (`17.0.0.102`) | `ScrimUtil.DEBUG_LEVEL`, `debug.systemui.gaussblur_level` (`-1..6` mapping) | **VERIFIED** (source) / **STRONG EVIDENCE** (SystemUI behavior) |
| `TrueColorOS` (`thedeadunknown`) | https://github.com/thedeadunknown/TrueColorOS | ColorOS 17 unlock app (Shizuku / Wireless ADB / Root) | `debug.systemui.gaussblur_level`, `debug.systemui.anim_level`, `system_material_blur_enable`, `animationBlurrySwitch`, `system_material_stroke_enable`, 7 AOD keys, `persist.sys.oplus.anim_level` | **VERIFIED** (source) / **STRONG EVIDENCE** (runtime effects) |
| `Blurnie` (`Kartrexofficial`) | https://github.com/Kartrexofficial/Blurnie | Magisk/KSU `my_product` + `my_stock` blur & animation bind-mount module | Bind-mounted XML overrides (`DEVICE_LEVEL_HIGH`, `support_blockable_animation`, `wallpaper_animation`) and `system.prop` | **VERIFIED** (module files) |
| `cn2global` (`AndroPlus-org`) | https://github.com/AndroPlus-org/magisk-module-oplus-cn2global | CN-to-Global feature XMLs & overlay APKs | `GmsConfigOverlay*`, `oplus_google_cn_gms_features.xml`, permission overrides | **VERIFIED** (module files) |

## 4. External Web & Community References Checked

| Query Topic | Domains Observed | Usage |
| :--- | :--- | :--- |
| `RMX3943` / `RE6092` / `24723` firmware & SoC identification | `deviceinfo.app`, `deviceinfohw.ru`, `wikipedia.org`, `repairmymobile.co`, `github.com` | Hardware cross-check (`realme 14x 5G` / `realme C75 5G`, `MT6835`) and lack of public ColorOS 17 Git mirror |
| `persist.sys.oplus.anim_level`, `sys.oplus.anim_level`, `platformlevel` | `github.com`, `reddit.com`, `oneplus.com`, `4pda.to`, `xdaforums.com`, `nghenhinvietnam.vn` | Community tier interpretations (`1`–`4`) and `[c:X,g:Y]` CPU/GPU platform levels |
| `OplusFeatureConfigManager`, `OplusAppConfigManager`, `my_*` partitions | `github.com`, `stackoverflow.com`, `stackexchange.com`, `juejin.cn`, `xdaforums.com` | Dynamic partition architecture & OPlus framework feature loading model |
| `ScrimUtil`, `gauss_blur_disabled`, `system_material_blur_enable` | `github.com`, `oneplus.com`, `reddit.com` | Corroboration of SystemUI blur gating mechanisms across ColorOS 15–17 |
