# Phase 02 Research Log

## Objective

Autonomously discover, retrieve, normalize, and differentially analyze ColorOS 17 `my_stock`, `my_product`, `my_region`, and extension XML/property/overlay configurations around `RMX3943_17.0.0.110(EX01)`.

## Iteration Timeline

### 1. Local Baseline Verification (`RMX3943`)
- Audited all `167` files in local [oplus_dump](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/oplus_dump) (`148` under `my_product/`, `19` under `my_stock/`) and `3,488` lines in [prop.txt](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/prop.txt).
- Confirmed exact partition roster from runtime prop `ro.oplus.components.list=base,my_product,my_heytap,my_stock,my_region,my_carrier,my_bigball,my_manifest` and `ro.build.oplus_ext_partitions`.
- Observed contradictory animation/blur runtime props on `RMX3943`: `persist.sys.oplus.anim_level=3` vs `sys.oplus.anim_level=1`, `sys.oplus.blur.level=3`, `sys.oplus.device_level=3`, `ro.oplus.gaussianlevel=1`, `ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.vendor.oplus.config.go=true`, `ro.oplus.image.my_stock.type=GDPR_realme-Light`.

### 2. Autonomous Public Firmware Dump Discovery & Retrieval
- Discovered Android 17 / ColorOS 17 (`CP2A.260605.016`) public dumps `rama-firmware-dumps/oppo/PMX110` (OPPO Find X10 Pro Max, `MT6995`) and `PMW110` (OPPO Find X10) on GitLab.
- Discovered Android 16 / ColorOS 16 & OxygenOS 16 public dumps `rama-firmware-dumps/oppo/PJV110` and `noescape-firmware-dumps/ONEPLUS/CPH2767` (OnePlus 15R, `SM8845`), plus Android 15 / ColorOS 15 `DroidDumps/oplus_ossi_dump` (which matches a realme `LightOS` profile `24700`).
- **Acquisition Bottlenecks Encountered & Resolved:**
  - GitLab REST API tree traversal triggered `HTTP 429 Too Many Requests` after `PMX110`; resolved for `PMX110`, `CPH2767`, and `oplus_ossi_dump` via shallow `--depth=1 --filter=blob:none` sparse-checkout Git transport (`249`, `266`, and `190` files respectively, including complete `all_files.txt`).
  - Secondary GitLab dumps `PMW110`, `PJV110`, and `RMX3870` failed Windows checkout due to upstream `bootimg/01_dtbdump_!"~0+"l!.dtb` NTFS-invalid filenames and GitLab rate-limited partial pack blob fetches; clean exclusion was logged in [acquisition-log.md](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/acquisition-log.md) rather than risking incomplete/corrupted extractions.
  - Searched multilingual sources for exact `RMX3943` / `RE6092` / `24723` ColorOS 17 firmware dumps; confirmed `RMX3943` / `RE6092` hardware identity (`realme 14x 5G` / `realme C75 5G`, `MT6835`), while full public ColorOS 17 OTA dumps are not mirrored in public Git repositories.

### 3. Open-Source ColorOS 17 & OPlus Mod Codebase Retrieval
- Cloned and audited 5 public GitHub repositories relevant to ColorOS 17 blur, animations, AOD, and partition modding:
  1. `thedeadunknown/TrueColorOS` (`61` files): Kotlin app targeting ColorOS 17 (`compileSdk 37`) documenting `debug.systemui.gaussblur_level=1`, `debug.systemui.anim_level=1`, `persist.sys.oplus.anim_level`, `system_material_blur_enable`, `animationBlurrySwitch`, `system_material_stroke_enable`, and 7 `Settings.Secure` AOD keys.
  2. `nathanrodrigues2111/matte` (`66` files): Documents decompilation of ColorOS 17 `SystemUI` `ScrimUtil.DEBUG_LEVEL` on OnePlus 15 (`17.0.0.102`), mapping `debug.systemui.gaussblur_level` values (`-1..2` = glass/blur; `3..5` = solid dark/grey/light skipping card blur; `6` = breaks notification shade).
  3. `SANWU5/c17-statusbar` (`1,888` files): ColorOS 17 LSPosed SystemUI module (`Status C17 2.1.0`) revealing live ColorOS 17 rendering classes (`com.oplus.posteffect.BlurDrawable`, `com.oplus.posteffect.agsl.DrawableShader`, `BlurDrawableShaderBaseStringKt`, `BlurDrawableManager.sBlendTypeValue`, `PlatformBlurHelper`, `AutoBlurDrawable`, `NotificationBlurMode`, `MaterialColorMode`, `OplusMaterialUtil`, `OplusNotificationTiltShiftBlurContainer`).
  4. `Kartrexofficial/Blurnie` (`22` files): Magisk/KSU bind-mount module modifying `my_product/etc/extension/` and `my_stock/etc/extension/` (`DEVICE_LEVEL_HIGH`, `support_blockable_animation`, `wallpaper_animation`, `ro.surface_flinger.*`, `ro.oplus.gaussianlevel`).
  5. `AndroPlus-org/magisk-module-oplus-cn2global` (`32` files): Reference implementation of CN-to-Global feature XMLs and overlay APKs (`GmsConfigOverlay*`, `oplus.feature.control_cn_gms.xml`).

### 4. SQLite & JSONL Knowledge Base Construction
- Built and ran Python parser indexing `867` hashed source files, `1,503` unique features, `3,757` properties, `875` configuration keys, `344` packages, `290` overlay APKs, and `10,935` cross-build occurrences into [coloros17.db](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/database/coloros17.db) and six `.jsonl` catalogues.

### 5. Cross-Device Differential & `anim_level` Investigation
- Executed SQL differential queries comparing `RMX3943_C17_EU` vs `PMX110_C17_CN` vs `CPH2767_OOS16_IN` vs `OPLUS_OSSI_C15_LIGHT`.
- Resolved the primary Phase 02 investigation question on `anim_level=1` vs `3–4` instability via multi-layer split-state verification (`prop.txt` + `LightOS` XML flags + `ScrimUtil` tier branches).
