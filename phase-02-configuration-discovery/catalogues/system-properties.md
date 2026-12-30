# System Properties Catalogue

Database indexes `3,757` unique property names across `RMX3943` (`prop.txt`), `PMX110`, `CPH2767`, `OPLUS_OSSI`, and mod modules (`Blurnie`, `TrueColorOS`, `Matte`, `cn2global`). Below are the high-value properties sorted by subsystem, keeping runtime vs build-time origins distinct.

## 1. Animation, Blur, & Tier Classification Properties

| Property | `RMX3943` (`prop.txt` runtime) | `PMX110` (`my_product`/`my_stock`) | `CPH2767` (OOS16) | `OPLUS_OSSI` (C15) | Mod Reference (`TrueColorOS` / `Matte` / `Blurnie`) | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `persist.sys.oplus.anim_level` | `3` | `1` | `1` | `4` | `TrueColorOS`: `1` Flagship / `2` Midrange / `3` Low end; `Blurnie`: sets `1` then `2` | **VERIFIED** |
| `sys.oplus.anim_level` | `1` (anomalous mismatch vs `persist`=`3`) | Not in static build.prop (runtime set) | N/A | N/A | Ephemeral runtime animation tier read alongside `persist.sys.oplus.anim_level` | **VERIFIED** |
| `sys.oplus.blur.level` | `3` | Runtime | Runtime | Runtime | Blur tier (`3` = degraded/non-card blur) | **VERIFIED** |
| `sys.oplus.blur_enable` | `1` | Runtime | Runtime | Runtime | Enables OS-level blur subsystem (`1`) | **VERIFIED** |
| `sys.oplus.live_blur` | `1` | Runtime | Runtime | Runtime | Live blur flag (`1`) | **VERIFIED** |
| `sys.oplus.support_blur` | `1` | Runtime | Runtime | Runtime | Hardware/framework blur support flag (`1`) | **VERIFIED** |
| `sys.oplus.device_level` | `3` | Runtime | Runtime | Runtime | Device capability tier (`3` = low/budget tier) | **VERIFIED** |
| `sys.oplus.high_end_device` | `true` | Runtime | Runtime | Runtime | Reported `true` at runtime on `RMX3943` despite `device_level=3` | **VERIFIED** |
| `persist.sys.oplus.platformlevel` | `c:2,g:2` | Runtime | Runtime | Runtime | CPU (`c:2`) & GPU (`g:2`) capability tier for OPlus scheduler/effects | **VERIFIED** / **STRONG EVIDENCE** |
| `ro.oplus.gaussianlevel` | `1` | Absent | Absent | Absent | Static Gaussian blur quality cap (`1`); `Blurnie` attempts override `3` | **VERIFIED** |
| `ro.oplus.display.disable.volume_blur` | `1` | Absent | Absent | Absent | Hard-disables volume slider blur (`1`); `Blurnie` resets `0` | **VERIFIED** |
| `ro.oplus.lightos` | `true` | Absent | Absent | `true` | Master read-only LightOS build flag | **VERIFIED** |
| `ro.oplus.os_type` | `light_low` | `full` | `full` | Runtime | Selects `full` vs `light_low` framework asset/feature bundle | **VERIFIED** |
| `ro.oplus.product.series` | `C_series` | `Find_series` | `OnePlus_Ace_Series` | `C_series` | Product tier identifier | **VERIFIED** |
| `ro.vendor.oplus.config.go` | `true` | Absent | Absent | Absent | Low-RAM/Go optimization flag (`true` despite `8` GB RAM) | **VERIFIED** |
| `ro.oplus.ltw.ability_level` | `light` | `full` | N/A | N/A | Cross-device / Phone Link capability level | **VERIFIED** |
| `ro.oplus.image.my_stock.type` | `GDPR_realme-Light` | `domestic_OPPO` | `export_OnePlus` | `export_realme-Light` | `my_stock` variant (`-Light` vs full) | **VERIFIED** |
| `debug.systemui.gaussblur_level` | Unset (not in `prop.txt`) | Runtime | Runtime | N/A (C17+) | **ColorOS 17 SystemUI `ScrimUtil.DEBUG_LEVEL`**: `1` forces CC glass blur (`TrueColorOS`); `3`/`4`/`5` force solid dark/grey/light notification cards (`Matte`); `-1` resets; `6` breaks shade | **VERIFIED** (code) / **STRONG EVIDENCE** |
| `debug.systemui.anim_level` | Unset | Runtime | Runtime | N/A | Live alert blur/animation debug override (`1` in `TrueColorOS`) | **VERIFIED** (code) |

## 2. Graphics Pipeline & Rendering Properties

| Property | `RMX3943` | `PMX110` | `CPH2767` | Technical Purpose | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `ro.surface_flinger.supports_background_blur` | `1` | N/A | N/A | Enables RenderEngine/SurfaceFlinger background blur API (`Blurnie` sets `1` + `media_panel_bg_blur=1`) | **VERIFIED** |
| `debug.renderengine.graphite` | `false` | N/A | N/A | Disables Skia Graphite backend (`RMX3943` uses legacy GL RenderEngine) | **VERIFIED** |
| `ro.oplus.fusionlight` | `true` | `true` | Absent | ColorOS FusionLight illumination/effect flag (surprisingly `true` on `RMX3943`, `false` on `OPLUS_OSSI`) | **VERIFIED** |
| `persist.sys.oplus.fusionlight` | `true` | N/A | N/A | Runtime FusionLight enablement | **VERIFIED** |
| `ro.oplus.sys.unirender.composeuni.enable` | N/A (absent in `prop.txt`) | `1` | Absent | ColorOS 17 UniRender Compose unified renderer flag | **VERIFIED** |
| `persist.sys.oplus.unirender.upgrade_migrate_ver` | `V.R4T2.5173371-2a1e6b0-2a30d7c` | N/A | N/A | UniRender version marker present on `RMX3943` | **VERIFIED** |
| `debug.sf.disable_backpressure` | `1` | `0` | N/A | SurfaceFlinger backpressure tuning | **VERIFIED** |
| `persist.oplus.display.vrr` | `1` | `1` | `1` | Variable refresh rate enabled | **VERIFIED** |
| `persist.oplus.display.vrr.adfr` | Absent | `2` | Absent | Adaptive Dual-Frame-Rate (LTPO/ADFR v2 on flagship) | **VERIFIED** |
| `ro.vendor.oplus.display.forbid.refresh.change` | `1` | Absent | Absent | Restricts user/app refresh-rate switching on `RMX3943` | **VERIFIED** |

## 3. Performance, OSense, Hummingbird & Scheduling Properties

| Property | `RMX3943` | `PMX110` | `CPH2767` | Technical Purpose | Evidence |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `persist.sys.oplus.osense.version` | `3.00` | N/A | N/A | OSense resource scheduler generation (`3.00`) | **VERIFIED** |
| `ro.oplus.osense_app_memcg` | Absent | `true` | `true` | Per-app memcg cgroup control | **VERIFIED** |
| `ro.oplus.osense.omq_enable` | Absent | `true` | Absent | OMQ prioritized message queue engine | **VERIFIED** |
| `ro.oplus.osense.uaf_enable` | `true` | N/A | N/A | Unified Acceleration Framework (`uaf_key_thread_enable=true`, `uaf_multi_rtg_enable=false`, `uaf_vip_binder_enable=false`) | **VERIFIED** |
| `sys.oplus.hmbird.manager.enable` | `0` | N/A (enabled via XML scenes) | N/A | Hummingbird sched_ext / BPF manager disabled (`0`) at runtime on `RMX3943` despite `hmbird_bpf.version=2` | **VERIFIED** |
| `persist.sys.oiface.enable` | `2` (`init.svc.oiface=running`) | `2` | `2` | Oiface framework performance/game daemon | **VERIFIED** |
| `init.svc.fpsgo` | `running` | N/A | N/A | MediaTek FPSGO frame-pacing service active on `MT6835` | **VERIFIED** |
| `persist.sys.oplus.nandswap` | `true` (`cfg=4,6,10`, `swapsize=10`) | N/A | N/A | 10GB NAND swap (`lvl=2`) active on `8GB` RAM device | **VERIFIED** |
| `persist.sys.oplus.dex2oat_level` | `5` (`ocompiler.version=17.00.0001`) | N/A | N/A | Background ART dexopt optimization level | **VERIFIED** |
