# Performance Tiers & Non-Visual Side Effects

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification
> **Objective:** Reconcile all coexisting OPlus tier scales and separate visual/cosmetic effects from CPU, GPU, memory, scheduling, startup, and power/thermal consequences (spec §4.5, §14).

---

## 1. Coexisting Tier Scales (Do NOT Assume Universal Ordering)

| Identifier / Mechanism | Scale Values | Meaning of `1` | `RMX3943` Stock / Live Value | Active Consumer(s) | Evidence |
|---|---|---|---|---|---|
| `persist.sys.oplus.anim_level` | `1, 2, 3, 4` | **Highest** (`1 = A+`, `2 = A`, `3 = B+`, `4 = B`) | Stock `build.prop:250` = `4`; Live `getprop` = `3` | 16 recorded consumer rows across SystemUI, Launcher, framework, services, COUI | `VERIFIED` |
| `OplusPlatformLevelUtils.getPlatformAnimationLevel()` (`ro.oplus.animationlevel` / `ro.oplus.lightos`) | `1, 2, 3` | **Lowest** (`1 = LEVEL_LOW`, `2 = MID`, `3 = HIGH`) | Always **`1`** (`ro.oplus.animationlevel` unset → `IS_LIGHT_OS` fallback) | `OplusAnimationUtils.getPlatformAnimation()` (`*_low` anims) | `VERIFIED` |
| `OplusPlatformLevelUtils.getPlatformGaussianLevel()` (`ro.oplus.gaussianlevel`) | `1, 2, 3` | **Lowest** (`1 = LOW` / unsupported) | Always **`1`** | `OplusBlurViewUtils.getGaussianLevelSupport()` (`!= 1` → `false`) | `VERIFIED` |
| `com.coui.appcompat.uiutil.AnimLevel` (historical C15 `NewSoundRecorder.apk`, spec §5.2) | `1..4` | **Highest** (`HIGN_END=1`, `MID_END=2`, `LOW_END=3`, `ULTRA_LOW_END=4`) | N/A (C15 reference; exact spelling `HIGN_END` preserved) | `UIUtil.confirmLevelAnim()`, `RoundCornerUtil.isSmoothRoundRectOn()` | `VERIFIED` (spec §5.2) |
| `persist.sys.oplus.platformlevel` | `c:X,g:Y` | `UNKNOWN` exact endpoint | `c:2,g:2` | Observed in `prop.txt`; no consumer in Phase 03 DB | `VERIFIED` (value) |
| `app_feature` `*.light_os_level` / `*.light_os` (int) | `0, 2, 4` | `0` = full (`PMX110`); `2` = light (`RMX3943`); `4` = heavier cap (`ridermode`) | `2` (most subsystems), `4` (`ridermode`) | Subsystem APKs (OAssist, SmartSidebar, MagicStudio, Gallery, Keyguard, Permission, sys_opt) | `VERIFIED` (`research.db`) |
| `ro.oplus.blo.level` | `1` on `PMX110` | `UNKNOWN` | Absent on `RMX3943` | `UNKNOWN` (no consumer in repo) | `UNKNOWN` |
| `sys.oplus.device_level`, `sys.oplus.anim_level`, `sys.oplus.blur.level`, `sys.oplus.high_end_device` | Various | **None — inert** | `3`, `1`, `3`, `true` (`getprop.txt`) | **Zero** consumers, **zero** producers in acquired firmware | `VERIFIED` (Phase 03.2) |

---

## 2. Performance-Related Side Effects of LightOS & Tier Changes

Separating **visual quality** from **CPU / memory / rendering / scheduling / startup / power** consequences (spec §4.5):

| Mechanism | Effect at LightOS (`3`/`4`) | Effect at Flagship (`1`/`2`) | Dimension Affected | Section 14 Taxonomy | Evidence |
|---|---|---|---|---|---|
| **`NotificationManagerService.IS_LOW_ANIM_LEVEL`** (`services.jar`) | `true` (`>= 3`) → calls `OplusUIFirstManager.setBinderThreadUxFlag(-1, 1)` on notification post | `false` (`1`/`2`) → **UX binder thread priority boost dropped** | Scheduling / IPC latency | `PERFORMANCE` | `VERIFIED` (`ws3.3-framework.md:111-124`) |
| **`OplusViewCacheRusHelper.isDeviceEnableViewCache()`** (`oplus-services.jar`) | `true` (`2, 3, 4`) → ViewCache enabled | **`false` at `1` only** → ViewCache disabled | Memory / CPU inflation overhead | `PERFORMANCE`, `UNKNOWN` | `VERIFIED` (`ws3.3-framework.md:181`) |
| **`DimmerExtImpl.shouldSkipDimAnimation()`** (`oplus-services.jar`) | `true` (`LIGHT_OS_ANIM_LEVEL`) → skips dim animation over starting surfaces | `false` (`1`/`2`) → runs dim animation over starting surfaces | App startup / GPU overdraw | `PERFORMANCE`, `COSMETIC` | `VERIFIED` (`ws3.3-framework.md:108`) |
| **`LiteOSAnimController.getLowResScaleFactor()`** (`oplus-services.jar`) | `0.8` at tier `3`; `0.9` at tier `4` | Not used (`DEFAULT`) | Rendering resolution / GPU fill-rate | `PERFORMANCE` | `VERIFIED` (`ws3.3-framework.md:37`, `ws3.6:53`) |
| **`RenderNode.setBackgroundRenderEffect()`** (`framework.jar`) | Short-circuited (`return false`) | Enabled (`anim_level <= 2`) → HWUI backdrop `RenderEffect` shaders | GPU workload / power / memory | `PERFORMANCE`, `COSMETIC` | `VERIFIED` (`ws3.3-framework.md:55-76`) |
| **`SpringScrollHelper` stiffness** (`oplus-framework.jar`) | `2300.0` (tighter/shorter scroll) | `1500.0` (softer/longer scroll) | Visual motion (negligible CPU) | `COSMETIC` | `VERIFIED` (`ws3.3-framework.md:179`) |
| **`OSense 3.00` & `sys_custom_osense_memory_config.xml`** | Active (`POLICY_CLEAN=true`, `POLICY_OFREEZER=true`, `POLICY_PRELOAD=true`, 10 custom blocks on `RMX3943`) | Active on `PMX110` (`omq_enable=true`, `osense_app_memcg=true`) | Memory / process freezing / preload | `PERFORMANCE`, `POWER_THERMAL` | `VERIFIED` (`configuration-differences.md:30-31`) |
| **`sys_athena_hybrid_swap_config.xml` + `nandswap`** | `persist.sys.oplus.nandswap=true`, `swapsize=10`, `cfg=4,6,10` | Uses `sys_mm_swap_config.xml` on `PMX110` | Memory / flash I/O / swap | `PERFORMANCE`, `POWER_THERMAL` | `VERIFIED` (`configuration-differences.md:34`) |
| **Hummingbird (`sched_ext` / BPF)** | `sys.oplus.hmbird.manager.enable=0` (`sys_hummingbird_scene_config.xml` absent despite `hmbird_bpf.version=2`) | Enabled via 791-line XML on `PMX110` | Kernel CPU scheduling | `IMPLEMENTATION_DEPENDENT`, `PERFORMANCE` | `VERIFIED` (`configuration-differences.md:32`) |
| **MediaTek `FPSGO` + `oiface`** | Both running (`init.svc.fpsgo=running`, `persist.sys.oiface.enable=2`) | `oiface=2` | Frame pacing / thermal throttling | `PERFORMANCE`, `POWER_THERMAL` | `VERIFIED` (`system-properties.md:53-54`) |
| **`ro.oplus.display.forbid.refresh.change=1`** | Restricts refresh-rate switching | Absent on `PMX110` / `CPH2767` | Display power / smoothness | `POWER_THERMAL`, `IMPLEMENTATION_DEPENDENT` | `VERIFIED` (`system-properties.md:42`) |

> **Important Note (Spec §5.4):** None of the OSense, Athena, OFreezer, or `nandswap` configurations in this repository are attributed to "Laminar Flow Engine" — no verified implementation evidence links them to that marketing name.

---

## 3. Formal Evidence Record

### `L-CLS-07` — Setting `persist.sys.oplus.anim_level=1` disables two LightOS optimizations (`NotificationManagerService` UX boost and `ViewCache`)
- **Evidence level:** `VERIFIED` (Phase 03.2 `ws3.3-framework.md:111-124, 181`)
- **Firmware identity:** `RMX3943_17.0.0.110(EX01)`
- **Device identity:** `RMX3943` / `RE6092`
- **Package:** `services.jar`, `oplus-services.jar`
- **Configuration mechanism:** Static `<clinit>` caching of `persist.sys.oplus.anim_level`
- **Original identifier:** `persist.sys.oplus.anim_level`
- **Source artifact:** `phase-03-static-reverse-engineering/workstream-reports/ws3.3-framework.md` (§3.4, §3.7)
- **Source class and method:** `NotificationManagerService.<clinit>` / `prepareNotifyPostedLocked`; `OplusViewCacheRusHelper.isDeviceEnableViewCache()`
- **Source line or bytecode offset:** `NotificationManagerService.smali:1995-2045`; `OplusViewCacheRusHelper.java:280`
- **Minimal relevant excerpt:** `IS_LOW_ANIM_LEVEL = getInt("persist.sys.oplus.anim_level", -1) >= 3` → boosts binder thread UX flag only when `true`. `isDeviceEnableViewCache() = sDebugViewCache && (sAnimationLevel == 2 || 3 || 4)`.
- **Technical explanation:** Not every LightOS branch is an undesirable restriction. Tiers 3/4 activate notification binder UX boosting, and tiers 2/3/4 keep ViewCache enabled. Forcing `anim_level=1` globally forfeits both optimizations.
- **Dependencies:** `OplusUIFirstManager` (`services.jar`), `sDebugViewCache` (`oplus-services.jar`).
- **Known limitations:** Runtime frame-time / latency impact of losing these two optimizations has **not** been benchmarked on `RMX3943` (`UNKNOWN`).
- **Contradictory evidence:** None.
- **Relevance to RMX3943:** Supports preserving LightOS performance optimizations when pursuing higher visual fluidity.
- **Relevance to Blurnie:** A future Blurnie hybrid profile should avoid blindly setting `persist.sys.oplus.anim_level=1` globally when targeted hooks or tier `2` can preserve `ViewCache` and UX scheduling.
