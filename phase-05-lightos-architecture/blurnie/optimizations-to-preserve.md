# LightOS Optimizations to Preserve

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification  
> **Guiding Principle (Spec §4.5, §14, §15):** *Do not treat every LightOS-specific optimization as an undesirable restriction.* Constrained hardware (`MT6835` Dimensity 6300, Mali-G57 MC2, LPDDR4X, UFS 2.2) depends on genuine memory, scheduling, caching, power, and thermal engineering that must be separated from cosmetic feature gating.

---

## 1. Classification of Non-Visual & Performance Mechanisms

Using the Spec §14 taxonomy (`COSMETIC`, `PERFORMANCE`, `HARDWARE_DEPENDENT`, `IMPLEMENTATION_DEPENDENT`, `POWER_THERMAL`, `REGIONAL`, `SECURITY_DEPENDENT`, `UNKNOWN`):

| Mechanism / Component | Spec §14 Category | Current `RMX3943` Role | Impact if Disabled / Changed by Visual Mods | Recommendation for Blurnie | Evidence Level |
|---|---|---|---|---|---|
| **`OplusViewCacheRusHelper` (ViewCache)** | `PERFORMANCE` | Enabled at `anim_level ∈ {2, 3, 4}`; **disabled uniquely at `anim_level=1`** (`isDeviceEnableViewCache == false`). | Higher view inflation CPU cost and GC churn during UI scrolling/transitions. | **PRESERVE** — either avoid `anim_level=1` globally or decouple ViewCache from visual tier in a future design. | **VERIFIED** (`F-3.3-07`, `ws3.6`) |
| **`NotificationManagerService.IS_LOW_ANIM_LEVEL` → `OplusUIFirstManager` UX boost** | `PERFORMANCE` | `IS_LOW_ANIM_LEVEL = (anim_level >= 3)`. At `3`/`4`, calls `OplusUIFirstManager.setBinderThreadUxFlag(-1, 1)` to boost notification binder-thread dispatch. **Dropped at `anim_level=1`/`2`.** | Potentially higher notification delivery/expansion latency under CPU contention. | **PRESERVE** — notification responsiveness is a UX win independent of visual blur/material. | **VERIFIED** (`F-3.3-04`, `root-cause-report.md` §1) |
| **`DimmerExtImpl` starting-surface dim skip** | `PERFORMANCE`, `COSMETIC` | Skips dimming animation over starting surfaces when `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL == true` (`anim_level ∈ {3, 4}`). Turns **off** (runs dim) at `1`/`2`. | Adds compositor dim work during app launch transitions on constrained GPU. | **EVALUATE / PRESERVE** during cold launch if frame-time regresses on `MT6835`. | **VERIFIED** (`root-cause-report.md` §1) |
| **Athena (`com.oplus.athena`) & `sys_athena_lock_app_config.xml`** | `PERFORMANCE`, `POWER_THERMAL` | Process retention, background cleanup, and boot optimization delay (`athena.boot.optimize.delay.ms = long:210000` in historical RMX3943 OS 15; verify exact OS 17 value). | Disabling Athena increases background RAM pressure and battery drain on 4–8 GB SKU devices. | **PRESERVE** — never bundle Athena disabling with visual/blur mods. (Keep user-visible lock-app rules respectful of system limits.) | **STRONG EVIDENCE** (Phase 01, Spec §5.1, §5.4) |
| **OSense (`persist.sys.oplus.osense.version=3.00`, `sys_osense_*_config.xml`)** | `PERFORMANCE`, `POWER_THERMAL` | CPU/IO/memory decision makers, app memory scenes, Launcher scenes, `skipLimitRefreshList` (protecting Launcher & SystemUI refresh), preloading policies. *(Note: do **not** attribute OSense to "Laminar Flow Engine" without implementation evidence — Spec §5.4.)* | Removing/weakening OSense degrades app-launch consistency, foreground responsiveness, and memory trimming on LPDDR4X. | **PRESERVE completely.** Orthogonal to LightOS visual gates. | **VERIFIED** (props/Phase 01–02) / **STRONG EVIDENCE** (historical XML role) |
| **`OplusUIFirstManager` (`uaf_enable=true`, `uaf_key_thread_enable=true`)** | `PERFORMANCE` | Key-thread scheduling boost for UI/animation paths. (`uaf_multi_rtg_enable=false`, `uaf_vip_binder_enable=false` on `RMX3943`.) | Weakening UIFirst increases jank during gestures and heavy blur compositing. | **PRESERVE** — critical for smooth frame pacing when adding any visual load. | **VERIFIED** (prop state, `findings-index.md` §1) |
| **Hans / OFreezer process freezing** | `PERFORMANCE`, `POWER_THERMAL` | Freezes idle background apps to preserve RAM and reduce wakeups/power draw. | Disabling harms standby battery and memory headroom needed by SystemUI/Launcher. | **PRESERVE completely.** | **STRONG EVIDENCE** (Phase 01 `performance/optimization.md`) |
| **`super_powersave_mode_state` & Power/Thermal Safeguards** | `POWER_THERMAL` | Throttles visual effects, background activity, and clocks during low battery or thermal elevation. | Spec §21 strictly prohibits disabling thermal or power safeguards; doing so risks overheating, rapid drain, and instability. | **PRESERVE strictly.** A future Blurnie engine should *respect* power-saver and thermal states by gracefully degrading blur/lighting. | **VERIFIED** (policy constraint, Spec §5.7, §21) |
| **Launcher `com.android.launcher.LAUNCH_APP_QUICK_SPEED`** | `PERFORMANCE` | Quick app-launch speed optimization declared in historical RMX3943 `my_stock`. | Stripping it could slow perceived app launches. | **PRESERVE** (verify ColorOS 17 consumer before altering). | **COMMUNITY REPORTED** / **INFERRED** (OS 15 ref, Spec §5.1) |
| **Shader / Graphics Precache (`/odm/etc/precache/`, `ro.oplus.iopgp.enable`)** | `PERFORMANCE` | Pre-caches Vulkan/shader pipelines and I/O prefetch patterns to avoid first-run jank. *(Note: `ro.oplus.iopgp.enable=true` verified on flagship `PMX110`; check `RMX3943` parity.)* | Deleting or disabling precache causes shader compilation stutter. | **PRESERVE completely.** | **VERIFIED** (path, `findings-index.md` §4; `PMX110` Spec §5.5) |

---

## 2. The Unavoidable `anim_level` Coupling Problem

On shipped `RMX3943_17.0.0.110(EX01)`, `persist.sys.oplus.anim_level` **entangles cosmetic upgrades with performance regressions**:

| `persist.sys.oplus.anim_level` | Visual / Material Tier | `OplusViewCacheRusHelper` (ViewCache) | `NotificationManagerService` UX Boost | `DimmerExtImpl` Starting-Surface Dim Skip |
|---|---|---|---|---|
| **`1` (A+ flagship)** | HWUI backdrop + COUI base blur + `ta.gdx` springs + A+ seamless + SF blur request | **OFF (regression)** | **OFF (regression)** | **OFF (runs dim)** |
| **`2` (A)** | HWUI backdrop + COUI base blur + `ta.gdx` springs + A seamless (no SF blur request) | **ON (preserved)** | **OFF (regression)** | **OFF (runs dim)** |
| **`3` (B+ LightOS high)** | LightOS baseline + `WallpaperBlurDrawable` (where applicable) + `ta.gdc` springs | **ON (preserved)** | **ON (preserved)** | **ON (skips dim)** |
| **`4` (B LightOS low)** | LightOS baseline + opaque fills + `ta.gdc` springs | **ON (preserved)** | **ON (preserved)** | **ON (skips dim)** |

### Architectural Takeaway

- **`anim_level = 2`** strictly dominates `anim_level = 1` on one key optimization (`ViewCache` stays **ON**) while avoiding Launcher's mismatched `OplusDepthController` SF blur request (`ui.gdg.gdi() == false` at level 2). It still drops `NMS` UX boost and starting-surface dim skip.
- A future Blurnie design should **not** sacrifice `ViewCache`, `NMS` UX boost, `OSense`, `Athena`, or thermal/power safeguards merely to unlock higher-quality motion or materials.
- If Blurnie ever targets an `anim_level ≤ 2` visual state, it must treat **preserving memory/scheduling optimizations** as an explicit design requirement (and test frame-time, memory, and thermal impact on `MT6835`).

---

## 3. Separating Cosmetic vs. Functional Costs (Spec §4.5)

| Dimension | Effect of Moving Stock `RMX3943` (`3`/`4`) → Visual-Heavy (`1`/`2`) | Category |
|---|---|---|
| Material transparency, spotlight, caustic, stroke | Changes visual appearance only when backdrop exists | `COSMETIC` |
| Spring curves, corner radii, transition duration | Changes motion feel & perceived fluidity | `COSMETIC` |
| Loss of ViewCache (`anim_level=1` only) | Extra view inflation & GC allocation | `PERFORMANCE` |
| Loss of `NMS` binder-thread UX boost (`anim_level=1,2`) | Higher notification dispatch latency under load | `PERFORMANCE` |
| Running starting-surface dim (`anim_level=1,2`) | Extra compositor pass on app start | `PERFORMANCE` |
| Live Gaussian / AGSL / SF blur shaders (if enabled) | Higher Mali-G57 MC2 fragment/bandwidth load, RAM buffers, sustained power/heat | `HARDWARE_DEPENDENT`, `PERFORMANCE`, `POWER_THERMAL` |
| Disabling Athena/OSense/Hans (never recommended) | Background RAM pressure, worse app survival, higher standby drain | `PERFORMANCE`, `POWER_THERMAL` |
