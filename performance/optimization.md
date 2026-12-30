# Performance, Memory & Background Optimization Architecture

## 1. OPlus Background & Power Subsystems

| Subsystem | Layer | Verified / Documented Behavior | Evidence |
|---|---|---|---|
| **Athena (`com.oplus.athena`)** | User-space system app (`versionCode 700` on ColorOS 17) | Parses `sys_athena_config_list.xml` & `/my_product/etc/extension/sys_athena_custom_config_list.xml`; on `RMX3943`, `athena.kill.light.os`, `athena.ams.max.cached.processes=12|96-8|48-6|24-4|8` (48 for 8GB), `athena.kill.proactive_clean=true`, `sys.oplus.athena.direct_clear_request_support=true` | **Verified** (`ONextBox`, `oplus_dump`, `prop.txt`) |
| **OSense (`persist.sys.oplus.osense.version=3.00`) & Hmbird** | Framework + HAL (`ormsHalService`) + BPF (`oplusHmbirdBpfManager`) | `my_stock` + `my_product` host `sys_osense_*_config.xml` (`POLICY_CLEAN=true`, `POLICY_OFREEZER=true`, `POLICY_PRELOAD=true`); on `RMX3943`, `uaf_enable=true`, `uaf_key_thread_enable=true`, while **`uaf_multi_rtg_enable=false`**, **`uaf_vip_binder_enable=false`**, and **`sys.oplus.hmbird.manager.enable=0`** | **Verified** (`prop.txt`, `oplus_dump`) |
| **Hans / OFreezer (`init.svc.hans`, `OplusHansManager`)** | `system_server` + cgroups | Transitions background UIDs via `cgroup.freeze`; on `RMX3943`, `oplus.software.hans_ab_kill_policy` is enabled and `persist.sys.hans.appcard.enable=true` | **Verified** (`prop.txt`, `oplus_dump`) |
| **UIFirst (`OplusUIFirstManager`)** | Framework (`com.oplus.uifirst`) | Boosts UI/render/binder UX threads; known to trigger `ErrnoException` + stack walks when calling `/proc` from sandboxed `com.android.launcher` | **Verified** (`ColorOS-FoldMotion`) |
| **oiface / fpsgo (`init.svc.oiface`, `init.svc.fpsgo`)** | Native daemons | Both running on `RMX3943` (`persist.sys.hardcoder.name=oiface`, `init.svc.fps_hal=running`, `oplus.performance.hal.service-1-0=running`) | **Verified** (`prop.txt`) |
| **NandSwap & Memory Compression** | `init.oplus.nandswap` | Active on `RMX3943`: `persist.sys.oplus.nandswap=true`, `swapsize=10` GB, `oplus.memory.snapshot_scale=8-0.7` (for 8GB RAM), `sys_memory_nirvana_config.xml` | **Verified** (`prop.txt`, `oplus_dump`) |
| **OPlus Telemetry (`onetrace`, `dcs`, `olm`)** | System / Trace | On `RMX3943`: `onetrace` thermal/perf trace flags set `false`, `debug.onetrace.tag=0`, `debug.sf.oplus_display_trace.enable=1`, `osense` `DCSLog=true` | **Verified** (`prop.txt`, `oplus_dump`) |

---

## 2. Verified Optimization & De-Overhead Techniques

### 2.1 Surgical Athena Protection vs. Full Package Removal
- **Naive ADB Removal (High Side-Effect Risk):**
  - `adb shell pm disable-user --user 0 com.oplus.athena` keeps apps in RAM longer, but breaks the "Close All" button in Recents on some ColorOS builds and eliminates protective RAM trimming on 6–8GB devices (**Community reported** — Reddit/XDA).
- **Surgical Hook (`ONextBox/AthenaPolicyHooker.kt` — Verified on ColorOS 17):**
  - Hooks `com.oplus.athena.common.parser.a` (`getXmlString` for `sys_athena_config_list.xml`), `com.oplus.athena.systemservice.action.prockill.clear.*`, and `ProcDetailInfo` to protect VPN (`KEEP_REASON_VPN = 36`) and foreground-service (`KEEP_REASON_FOREGROUND_SERVICE = 41`) apps from `swipeup_forcestop_clear` while keeping normal RAM management intact (**Verified**).

### 2.2 Eliminating UI-Thread Telemetry & Log Overhead (`OplusLauncherPerfHooks.java`)
`ColorOS-FoldMotion` verified several hot-path CPU/I/O bottlenecks inside `com.android.launcher` (ColorOS 16.1+) that waste cycles on every tap, swipe, and frame (**Verified**):
1. `OplusUIFirstManager.setBinderThreadUxFlag` — fails `/proc` access check inside sandbox, throwing & walking stack.
2. `ChoreographerExtImpl.recordSkippedFrames` & `traceFrameInfo` — statsd socket writes + synchronous Binder IPC on UI thread.
3. `Debug.getCallers` — stack-walking called by animation and blur callbacks (`ANIM_EXECUTOR`).
4. `DebugLogPUtils.debugLogP` — uncached `Class.forName("android.util.Log").getMethod("p").invoke(...)` on every app open/close/folder/swipe.
5. `TransitionJankTracker` & `AppLaunchRespondTracker` — per-frame `nanoTime`/Trace/StatsLog overhead during spring animations.
6. `OplusFileLog` — `/data/persist_log` disk writes & `DateTimeFormatter` allocations.

### 2.3 Touch & Refresh Rate Controls
- `ONextBox` (`SettingsRefreshRateHooker.kt`) hooks `com.oplus.settings.feature.display.ScreenRefreshUtils` (`getExtremeRefreshLevelRate`, `getGameExceedRefreshRate`) and `SettingsFixedRefreshRateHooker` / `DisplayEnhancementThermalHooker` to unlock native refresh rate options and override thermal display throttling (**Verified**).
- On `RMX3943` (120Hz LCD), forcing fixed 120Hz or preventing thermal refresh-rate drops to 60Hz is directly relevant—subject to thermal monitoring.

### 2.4 Parallel Launch & Hardware Layer Caching (`ParallelLaunchUnlocker.java`)
- Ref-counting `View.setLayerType(LAYER_TYPE_HARDWARE)` on `OplusWorkspace` & `OplusDragLayer` prevents redundant layer rebuilds during overlapping transitions.
- Skipping `IconSurfaceProvider.clearSurfaceWhenHidden` EGL swaps via a 16-slot `IconSurfacePool` eliminates frame stalls during rapid app launching (**Verified**).
- **Important Caution:** Never disable `com.oplus.exsystemservice` (causes screenshot failure / bootloop) or `com.android.launcher` (breaks Quickstep/gestures) (**Strong evidence**).
