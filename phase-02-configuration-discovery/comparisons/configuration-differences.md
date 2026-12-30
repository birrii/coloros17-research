# Configuration Differences Matrix (`RMX3943` vs `PMX110` vs `CPH2767` vs `OPLUS_OSSI`)

Direct value-by-value differential extracted from [coloros17.db](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/database/coloros17.db).

## 1. Exact Build & Regional Configuration Diffs

| Parameter | `RMX3943` (`realme 14x 5G`) | `PMX110` (`OPPO Find X10 Pro Max`) | `CPH2767` (`OnePlus 15R`) | `OPLUS_OSSI` (`realme` C15 ref) |
| :--- | :--- | :--- | :--- | :--- |
| **`com.oplus.ota.brand`** | `realme` | `oppo` | `oneplus-exp` | `realme` |
| **`ro.oplus.image.my_region.type`** | `EUEX_all` | `CN_all` | `IN_all` | `LK_all` |
| **`com.oplus.uxdesign.icons.host`** | `https://gui-server-eu.allawnos.com` | `https://gui-server-cn.allawntech.com` | `https://gui-server-eu.allawnos.com` (`my_product`) / `-in` (`my_region`) | `https://gui-server-sg.allawnos.com` |
| **`com.oplus.romupdate.is_exp`** | `true` | `false` | `true` | `true` |
| **`com.oplusos.sau.forbidSilent`** | `true` (GDPR explicit consent) | `false` | `false` | `false` |
| **`oplus.memory.snapshot_scale`** | `4-0.51\|6-0.6\|8-0.7\|12-1` | `8-0.7\|12-0.7\|16-0.7` | Absent | Absent |
| **`com.oplus.battery.autostart_limit_num`** | Not in inspected XML | `8\|10-16\|15-24\|20` | `8\|10-16\|15-24\|20` | Absent |
| **`com.oplus.screenrecorder.frame_rate_limit`** | `30` (`dynamic_frame_rate_limit=30`) | Unlimited / higher tier (no 30 cap) | No 30 cap | Absent |

## 2. Regional EU / GDPR Enforcement (`RMX3943`) vs China (`PMX110`)

- **Strict EU/GDPR Telemetry & OTA Dialogs (`RMX3943`):**
  - `com.oplusos.sau.forbidSilent=true`, `downloadByDialog=true`, `popUpDialog=true`, `showToast=true`, whereas `PMX110` CN sets `forbidSilent=false`, `downloadByDialog=false`, `popUpDialog=false`, `showToast=false`.
  - GDPR hide-lists present in `RMX3943`: `appfeature.export_and_gdpr_application_manager_hide_list.xml`, `com.heytap.pictorial.oversea_bootreg_strengthen_service_disable`.
  - Dynamic Country Call Recording Rules (`trigger_manifest.xml` -> `<ISO>/appfeature.country.dynamic_features.xml`): `36` EU/Western countries (`DE, FR, GB, ES, IT, PL, US`, etc.) inject `com.android.incallui.not_support_record`, whereas `44` countries inject `support_record_prompt`.
  - Google Mobile Services & AI differences: `PMX110` enables CN Breeno (`speechassist.boot_super_breeno`, `deepthinker.cn.enable`, `cn.google.services`), whereas `RMX3943` ships `com.android.systemui.gemini_icon_gone_custom` only for `HK, RU`.

## 3. Memory, OSense & Performance Policy Diffs

| Config Artifact | `RMX3943` (`my_product`/`my_stock`) | `PMX110` (`my_product`/`my_stock`) | Notes |
| :--- | :--- | :--- | :--- |
| **`sys_osense_feature_common_config.xml`** | `POLICY_CLEAN=true`, `POLICY_OFREEZER=true`, `POLICY_PRELOAD=true`, `osenseRefreshConfig=true`, `bloConfig=true`, `osenseCompressConfig=true` | Same `my_stock` common structure + `ro.oplus.osense.omq_enable=true` | `RMX3943` still retains full OSense 3.00 Freezes & BLO (`blo.level` prop check needed) |
| **`sys_custom_osense_memory_config.xml`** | `10` config blocks (custom tuned for 4–8GB budget SKUs) | Absent in `my_product` (uses flagship `my_stock` tables) | Custom LMK/memory pressure thresholds |
| **`sys_hummingbird_scene_config.xml`** | Absent in `my_product/etc/extension/` | `791` lines (`hmbird state="true"`, `bpf="1"`, `scx` camera/multimedia boosts) | Explains why `sys.oplus.hmbird.manager.enable=0` on `RMX3943` despite `hmbird_bpf.version=2` |
| **`sys_graphic_enhancement_config.json`** | Absent in `RMX3943` | `1,044` lines (`colorx`, `vrs_white_list_v2`, `edr3_white_list_v2`, Vulkan lists) | Super-resolution/frame-interpolation/VRS whitelist missing on budget SoC (`MT6835`) |
| **`sys_athena_hybrid_swap_config.xml`** | `1` block + `nandswap.swapsize=10` (`prop.txt`) | Uses `my_stock/etc/extension/sys_mm_swap_config.xml` | Aggressive NAND swap enabled for `8GB` LightOS |

## 4. Internal Conflicting Declarations Discovered on `RMX3943`

1. **`persist.sys.oplus.anim_level=3` vs `sys.oplus.anim_level=1`:** Persistent property sits at tier `3` while volatile runtime prop reads `1`.
2. **`sys.oplus.high_end_device=true` vs `sys.oplus.device_level=3` / `ro.oplus.os_type=light_low` / `ro.vendor.oplus.config.go=true`:** Memory probe (>=8GB) classifies hardware high-end while SoC/product profile enforces `light_low` and `go=true`.
3. **`com.android.systemui.apply_light_os_qs_tile=false` + `qs_deform_enable=true` vs `com.android.systemui.light_os` + `gauss_blur_disabled`:** QS tile elastic deformation is active inside a LightOS profile whose Gaussian blur is simultaneously killed.
4. **`ro.oplus.fusionlight=true` / `enable_soa_vfx_in_light_os=true` vs `wallpaper_blur=0` / `ro.oplus.gaussianlevel=1`:** Selective visual hooks remain enabled while core blur pipelines remain suppressed.
