# Hardware Classification & Hardware vs. Policy Analysis (`RMX3943`)

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification
> **Objective:** Separate genuine hardware capabilities/constraints of `MT6835` / IPS LCD from software/SKU configuration policies, using the Section 14 taxonomy.

---

## 1. Verified Hardware Baseline

| Subsystem | Specification | Property / Source Evidence | Evidence Level |
|---|---|---|---|
| **SoC** | MediaTek Dimensity 6300 (`MT6835`, 6nm): 2× Cortex-A76 @ 2.4 GHz + 6× Cortex-A55 @ 2.0 GHz | `ro.soc.model=MT6835` (`research.db:occurrences`), `device-restrictions.md:11` | `VERIFIED` |
| **GPU** | Arm Mali-G57 MC2 (2 Valhall cores) | `device-restrictions.md:12` | `STRONG EVIDENCE` |
| **RAM** | `ro.oplus.memory.size=8` (8 GB LPDDR4X), `ro.oplus.4gb_device=false` *(Note: Phase 04 `F-4.01` prose says "6 GB class" — discrepancy flagged in `device-profile.md` §1)* | `research.db:occurrences`, `device-restrictions.md:13` | `VERIFIED` (prop) / Discrepancy logged |
| **Storage / Swap** | UFS 2.2 + `persist.sys.oplus.nandswap=true` (`cfg=4,6,10`, `swapsize=10`) | `device-restrictions.md:13`, `system-properties.md:55` | `VERIFIED` (props) |
| **Display** | `6.67"` **IPS LCD**, `720×1604` (HD+), 120 Hz capable (`persist.oplus.display.vrr=1`, `ro.vendor.oplus.display.forbid.refresh.change=1`) | `ro.oplus.display.screenSizeInches.primary=6.67`, `device-restrictions.md:14` | `VERIFIED` |
| **Kernel** | Linux 5.15 GKI baseline | `device-restrictions.md:15` | `STRONG EVIDENCE` |

---

## 2. The `MT6835` Classification Paradox

A central finding of Phase 03.2 (`root-cause-report.md:182`) and Phase 02 (`configuration-differences.md:39`) is that `RMX3943`'s **hardware classification and software profile contradict each other**:

| Signal | Classification | Origin |
|---|---|---|
| `MT6835` in `oplus-framework-res` / `persist.sys.oplus.platformlevel=c:2,g:2` | **Middle** CPU (`c:2`) / **Middle** GPU (`g:2`) | SoC/hardware classification (`root-cause-report.md:182`) |
| `ro.oplus.4gb_device=false` / `ro.oplus.memory.size=8` | **Not** a 4 GB low-RAM device | Memory configuration |
| `sys.oplus.high_end_device=true` | High-end *(inert — zero consumers in firmware)* | `getprop.txt` only (`F-3.5-05` / WS 3.3 §2.1) |
| `ro.oplus.lightos=true` | **LightOS** (overrides `sGpuLevel` in `getPlatformAnimationLevel()`) | `my_product/build.prop` + `my_stock/build.prop` |
| `ro.oplus.gaussianlevel=1` | **Low Gaussian** (overrides `sGpuLevel` in `getPlatformGaussianLevel()`) | `my_product/build.prop` |
| `ro.oplus.os_type=light_low` | **Light Low** (product SKU string) | `my_stock/build.prop:22` |
| `ro.vendor.oplus.config.go=true` | **Go / low-tier** product flag | `prop.txt` |
| `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` | **BlurService excluded** | `/my_stock/etc/config/app_v2.xml:20` |

**Architectural implication:** `RMX3943` does **not** fall into LightOS because `OplusPlatformLevelUtils`'s hardware `sGpuLevel` fallback returned `1`. It is pinned to LightOS *before* hardware fallback is ever evaluated.

---

## 3. Section 14 Taxonomy: Hardware Limitations vs. Software Policies

| Feature / Behavior on `RMX3943` | Section 14 Category | Technical Evidence / Basis |
|---|---|---|
| **Panoramic / Full-Screen Always-On Display (AOD)** absent (`aod_support`, `panoramic_aod`, `inspiration_aod.disable=true`) | `HARDWARE_DEPENDENT`, `POWER_THERMAL` | IPS LCD backlight cannot illuminate individual pixels; forcing AOD drains battery and generates heat (`device-restrictions.md:23`). |
| **OLED DC Dimming / high-frequency PWM / LTPO ADFR v2** absent | `HARDWARE_DEPENDENT` | Panel lacks OLED/LTPO hardware (`device-tiers.md:24`). |
| **Linear X-axis motor, IR blaster, AON camera/NPU, wireless reverse charging** absent | `HARDWARE_DEPENDENT` | Physical actuators/sensors absent compared to `PMX110` / `CPH2767` (`device-tiers.md:28`). |
| **Full-screen multi-pass live capture Liquid Glass (AGSL dispersion + continuous `ImageReader`)** | `HARDWARE_DEPENDENT`, `PERFORMANCE`, `POWER_THERMAL` | Mali-G57 MC2 (2 cores) + LPDDR4X bandwidth risk frame drops at 120 Hz (`device-restrictions.md:25`). |
| **Static / panel Gaussian blur & compositor blur** | `PERFORMANCE`, `IMPLEMENTATION_DEPENDENT` | `RMX3943`'s HD+ (`720×1604`) pixel count is <0.5× FHD+, reducing fill-rate cost, **but** `BlurService` is excluded by `app_v2.xml` and `gauss_blur_disabled` is set. Real frame-time cost at 120 Hz has **not** yet been benchmarked on-device (`UNKNOWN`). |
| **Flagship spring physics (`ta.gdx`) & interruptible motion** | `COSMETIC`, `PERFORMANCE` | Lightweight 1D CPU ODE math driving HWC/SF transforms; gated purely by `persist.sys.oplus.anim_level` (`device-restrictions.md:27`). |
| **`oplus.software.windowanimaiton.light` (`windowCornerRadius=0.0f`, light rotation)** | `COSMETIC`, `PERFORMANCE` | Build-time feature flag in `my_product/etc/extension/com.oplus.oplus-feature.xml:39`. |
| **`com.oplus.appcompat.texture_effect.Enable` absent (no spotlight/caustic)** | `IMPLEMENTATION_DEPENDENT`, `COSMETIC` | Feature undeclared on `RMX3943`; reader default is `false` across 5 packages (`F-3.5-01`). |
| **`com.oplus.blur` disabled (`app_v2.xml` `memory="4,6,8"`) & `exported=false` on `/data/app`** | `IMPLEMENTATION_DEPENDENT`, `SECURITY_DEPENDENT`, `PERFORMANCE` | Requires priv-app placement and `OPLUS_COMPONENT_SAFE`; excluded for 4/6/8 GB RAM tiers (`F-4.01`, `F-4.04`). |
| **`sys_graphic_enhancement_config.json` absent (no VRS/colorx/super-res lists)** | `HARDWARE_DEPENDENT`, `IMPLEMENTATION_DEPENDENT` | Present on `PMX110` (`MT6995`); omitted on `MT6835` (`configuration-differences.md:33`). |
| **`sys_hummingbird_scene_config.xml` absent (`hmbird.manager.enable=0`)** | `IMPLEMENTATION_DEPENDENT`, `PERFORMANCE` | `ro.sys.oplus.hmbird_bpf.version=2` exists, but scene config XML is omitted on `RMX3943` (`configuration-differences.md:32`). |
| **`com.oplusos.sau.forbidSilent=true`, country call-recording rules** | `REGIONAL` | EU/GDPR compliance in `EUEX_all` (`configuration-differences.md:20-23`). |
| **`OplusViewCacheRusHelper` disabling ViewCache at `anim_level=1`** | `PERFORMANCE`, `UNKNOWN` | Verified branch in `oplus-services.jar`; exact OEM motivation not documented (`ws3.3-framework.md:181`). |

---

## 4. Formal Evidence Record

### `L-CLS-06` — `MT6835` is classified as middle-tier hardware yet overridden to `LEVEL_LOW` by `ro.oplus.lightos` and `ro.oplus.gaussianlevel`
- **Evidence level:** `VERIFIED` (`ws3.3-framework.md:81-92`, `root-cause-report.md:182`)
- **Firmware identity:** `RMX3943_17.0.0.110(EX01)`
- **Device identity:** `RMX3943` / `RE6092` (`MT6835`)
- **Package:** `oplus-framework.jar`
- **Configuration mechanism:** Read-only property override in `<clinit>` before hardware fallback
- **Original identifier:** `ro.oplus.lightos`, `ro.oplus.animationlevel`, `ro.oplus.gaussianlevel`
- **Source artifact:** `phase-03-static-reverse-engineering/workstream-reports/ws3.3-framework.md:78-93`
- **Source class and method:** `com.oplus.util.OplusPlatformLevelUtils` (`getPlatformAnimationLevel()`, `getPlatformGaussianLevel()`)
- **Source line or bytecode offset:** `OplusPlatformLevelUtils.java:28-32, 187-208`; `OplusPlatformLevelUtils.smali:896-984`
- **Minimal relevant excerpt:** `If ANIMATION_LEVEL in [1..3], return it. Else if IS_LIGHT_OS, return 1. Else check sGpuLevel.`
- **Technical explanation:** Product-level `ro.*` properties preempt `sGpuLevel`, pinning both platform animation level and platform Gaussian level to `1` regardless of `MT6835`'s middle-tier classification (`c:2,g:2`).
- **Dependencies:** `my_product/build.prop` (`ro.oplus.lightos=true`, `ro.oplus.gaussianlevel=1`).
- **Known limitations:** Product/business rationale behind configuring `MT6835` as LightOS is out of scope (`UNKNOWN`).
- **Contradictory evidence:** None.
- **Relevance to RMX3943:** Explains why `RMX3943` cannot reach `sGpuLevel` dynamically without altering read-only properties.
- **Relevance to Blurnie:** Hardware capability (HD+ LCD, Mali-G57 MC2, 6–8 GB RAM) must be modeled separately from OEM software tier flags.
