# Hardware Limitations vs. Software Restrictions (`RMX3943` EU)

Distinguishing genuine **Dimensity 6300 / IPS LCD hardware constraints** from **artificial OPlus software tier locks** is critical before enabling hidden ColorOS 17 features on `RMX3943_17.0.0.110(EX01)`.

---

## 1. Verified Hardware Baseline (`RMX3943`)

| Component | Specification | Source & Evidence |
|---|---|---|
| **SoC** | MediaTek Dimensity 6300 (`MT6835`, 6nm): 2x Cortex-A76 @ 2.4GHz + 6x Cortex-A55 @ 2.0GHz | **Verified** ([deviceinfohw.ru](https://www.deviceinfohw.ru/), [notebookcheck.net](https://www.notebookcheck.net/)) |
| **GPU** | Arm Mali-G57 MC2 (2 Valhall cores) | **Verified** ([notebookcheck.net](https://www.notebookcheck.net/), [devicespecifications.com](https://www.devicespecifications.com/)) |
| **Memory / Storage** | 8GB physical RAM (`ro.oplus.memory.size=8`, `ro.oplus.4gb_device=false`), LPDDR4X + UFS 2.2 + `nandswap=10` | **Verified** (`prop.txt`, [notebookcheck.net](https://www.notebookcheck.net/)) |
| **Display** | 6.67" (`6.67` in `prop.txt`) **IPS LCD**, **720×1604** (`widthgroup=720`, `heightgroup=1604`), 120Hz (`game_default_frame_rate_override=120`, `vrr=1`, `forbid.refresh.change=1`) | **Verified** (`prop.txt`, [androidpctv.com](https://www.androidpctv.com/)) |
| **Kernel** | Linux 5.15 GKI baseline (`5.15.x`) | **Strong evidence** ([deviceinfohw.ru](https://www.deviceinfohw.ru/)) |

---

## 2. Hardware Limitations vs. Software Restrictions Matrix

| Feature | Classification | Technical Explanation & Risk on `RMX3943` |
|---|---|---|
| **Panoramic / Full-Screen Always-On Display (AOD)** | **Genuine Hardware Limitation (LCD)** | `RMX3943` uses an **IPS LCD**, not AMOLED. Forcing `Setting_AodState=2` / `panoramic_aod_enable=1` keeps the entire LCD backlight illuminated continuously, causing severe battery drain and heat (unlike OLED pixel-level emission). **Avoid forcing.** |
| **DC Dimming (`DcDimming` in Realme Lab)** | **Hardware / Panel Dependent** | IPS LCDs already use DC-like backlight control or high-frequency PWM natively; OLED-oriented DC dimming toggles may have no effect or break panel calibration. |
| **Full-Screen Live Capture Liquid Glass (7-tap chromatic dispersion + continuous `HardwareBackdrop`)** | **Hardware Bottleneck (Mali-G57 MC2 + LPDDR4X)** | Running continuous offscreen `ImageReader` + `RenderEffect.createBlurEffect` + 7-channel AGSL refraction (`BannerLiquidRim` / `What-Color-OS` capture) competes for LPDDR4X bandwidth and 2 GPU cores, risking 120Hz frame drops and battery drain. |
| **Native Panel Gaussian Blur (`system_material_blur_enable=1`, `debug.systemui.gaussblur_level=1`)** | **Software Restriction (Conservative)** | SurfaceFlinger (`KawaseBlurDualFilter`) and AGSL `DrawableShader` work on Mali-G57 MC2, and `RMX3943`'s **HD+ resolution** reduces pixel fill load by >2x vs FHD+. While slightly heavier on battery/GPU, static/panel blurs are generally viable; Phase 2 should benchmark frame times at 120Hz. |
| **Flagship Spring Physics, Interruptible Transitions & `anim_level=1` Motion** | **Software Restriction (Artificial)** | `CustomRectFSpringAnim` and `MultiDynamicAnimation` compute lightweight 1D spring ODEs on CPU and animate `SurfaceControl` matrices/crops in HWC/SF. The GPU cost of spring math itself is negligible; OPlus bundles it with `anim_level=1` blur. Decoupling spring motion from heavy blur gives flagship fluidity with minimal GPU cost! |
| **Stacked Recents (`RecentsStackHook`) & Parallel App Launch (`MultiOpenPreStartHelper`)** | **Software Restriction** | Gated by static capability checks (`ot7.c`) and arbitrary 2-app concurrency caps in `OplusLauncher`. With 6–8GB RAM, lifting parallel launch gating and stacked recents is largely software-bound (though RAM limits apply to keeping many heavy apps alive). |
| **App Launch/Swipe Telemetry Removal (`OplusLauncherPerfHooks`)** | **Software Overhead** | `OplusUIFirstManager` procfs exception storms (`ErrnoException` + `WalkStack`), `ChoreographerExtImpl` statsd/Binder IPC, and `OplusFileLog` disk I/O waste precious Cortex-A76/A55 cycles on budget SoCs; removing them *improves* smoothness. |
| **Aggressive `Athena` Background Killing (`com.oplus.athena`)** | **Software Policy (Tuned for Low RAM)** | Tuned aggressively on budget SKUs; selectively protecting VPN/foreground services (`AthenaPolicyHooker`) or tuning `sys_athena_config_list.xml` recovers multitasking without disabling memory management entirely. |
| **3D Mesh Wallpapers (`Wallpaper3DForceHooker`)** | **Mixed (Software Gate + GPU Load)** | Gated by `com.oplus.wallpapers.3d_wallpaper`; runs on `NativeEngine` VFX SDK, which is runnable on Mali-G57 MC2 at HD+ resolution with moderate idle/wake GPU cost. |
| **EU Regional Restrictions (`EX01`: App Archiving UI, Call Recording, Breeno)** | **Pure Software / Regulatory Restriction** | Controlled by `CustomizeFeatureUtils.isExpVersion()` and `/my_region/etc/extension/`. Fully moddable (where legal/desired). |

---

## 3. Effect Dependencies to Watch

- Enabling `persist.sys.oplus.anim_level=1` flips *both* animation physics and blur assumptions globally, whereas `debug.systemui.gaussblur_level` + `system_material_blur_enable` + `debug.systemui.anim_level` govern SystemUI independently.
- On Android 17 QPR2+, thermal throttling in `system_server` can dynamically suppress window blurs even when enabled if SoC temperature rises (**Verified** — [developer.android.com](https://developer.android.com/)).
- `ONextBox` (`SoftLightGlassHooker.kt`) warns that Android 15/17 SystemUI Vulkan shader precache (`/odm/etc/precache/com.android.systemui/oplus_precache_configs.json`) can cache stale shaders if AGSL programs are modified without invalidating the pipeline cache.
