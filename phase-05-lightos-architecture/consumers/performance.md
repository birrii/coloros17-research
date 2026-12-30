# Consumers — Performance, Memory & Scheduling Subsystems

> **Scope & Provenance:** Read-only Phase 05.1 synthesis of Phase 01 (`performance/laminar-flow-engine.md`, `performance/optimization.md`), Phase 02 (`database/occurrences.jsonl`, `source-acquisition/external_dumps/{PMX110,CPH2767,oplus_ossi_dump}`), Phase 03 (`ws3.3-framework.md`), and Phase 04 (`findings.md`).
>
> **Strict Attribution Rule (Spec §5.4):** Do **NOT** attribute `OSense`, `Athena`, or `Hans`/`OFreezer` to the marketed **Laminar Flow Engine** (*Tidal Engine* / 潮汐引擎) without identifiable implementation evidence. Public marketing claims (+55.6% retention, SLC cache tuning) have **no** independent verification on `RMX3943` (Dimensity 6300 / MT6835).

## 1. Subsystem Summary & Section 14 Taxonomy

| # | Subsystem | Key Config / Class / Process | RMX3943 Observed State | Primary Impact Domain | Section 14 Taxonomy | Evidence Level |
|---|---|---|---|---|---|---|
| 1 | **OSense** (`persist.sys.oplus.osense.version=3.00`) | `sys_osense_feature_common_config.xml`, `sys_custom_osense_memory_decisionmaker_config.xml`, `sys_osense_scene_event_config.xml` | `POLICY_CLEAN`, `POLICY_OFREEZER`, `POLICY_PRELOAD` = `true`; `oplus.osense.appmng.clear_level = 4-105\|6-104\|8-105\|12-104`; `uaf_enable=true`, `uaf_key_thread_enable=true`, `uaf_multi_rtg_enable=false`, `uaf_vip_binder_enable=false`; `sys.oplus.hmbird.manager.enable=0` | Memory, CPU, scheduling, preload | `PERFORMANCE`, `POWER_THERMAL`, `HARDWARE_DEPENDENT` | `VERIFIED` (config/prop) |
| 2 | **Athena** (`com.oplus.athena`) | `sys_athena_config_list.xml`, `feature_com.oplus.athena.xml`, `athena.*` | `athena.kill.light.os` (declared), `athena.ams.max.cached.processes=12\|96-8\|48-6\|24-4\|8`, `athena.kill.proactive_clean=true`, `athena.fastclear.from.launcher`, `athena.kill.adjust.priority.accord.memory=true`, `athena.kill.support_tap_renew=true`, `com.oplus.athena.ai_engine_clear_enable` | Memory, process retention, startup | `PERFORMANCE`, `POWER_THERMAL` | `VERIFIED` (feature/prop) |
| 3 | **Hans / OFreezer** (`init.svc.hans`, `OplusHansManager`) | `cgroup.freeze`, `oplus.software.hans_ab_kill_policy` | `hans_ab_kill_policy=true` (`my_stock`), `persist.sys.hans.appcard.enable=true`, `skipframe.enable=false` | Memory, power/thermal, scheduling | `PERFORMANCE`, `POWER_THERMAL` | `VERIFIED` |
| 4 | **oiface / fpsgo / iopgp / NandSwap** | `init.svc.oiface`, `init.svc.fpsgo`, `init.svc.iopgp_v2`, `persist.sys.oplus.nandswap` | `oiface` running (`enable=2`), `fpsgo` running, `iopgp_v2` running (`iopgp_v1` stopped), `nandswap.cfg=4,6,10` (lvl 2) | CPU/GPU scheduling, I/O, swap memory | `PERFORMANCE`, `POWER_THERMAL`, `HARDWARE_DEPENDENT` | `VERIFIED` |
| 5 | **`OplusUIFirstManager` UX Boost** | `NotificationManagerService.IS_LOW_ANIM_LEVEL` (`services.jar`) | Boosts SystemUI binder thread (`setBinderThreadUxFlag(-1, 1)`) **only when `anim_level >= 3`** (`3`/`4`). **Dropped at `1`/`2`!** | Scheduling, notification latency | `PERFORMANCE` | `VERIFIED` |
| 6 | **`OplusViewCacheRusHelper`** | `com.android.server.wm.viewcache.OplusViewCacheRusHelper` (`oplus-services.jar`) | `isDeviceEnableViewCache()` = `sDebugViewCache && (2\|\|3\|\|4)`. **Disabled uniquely at `anim_level=1`!** | CPU inflation, memory churn, startup | `PERFORMANCE` | `VERIFIED` |
| 7 | **`DimmerExtImpl`** | `com.android.server.wm.*` (`oplus-services.jar`) | Skips dim over starting surface when `LIGHT_OS_ANIM_LEVEL=true` (`3`/`4`); enables dim at `1`/`2` | Rendering + startup visual | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |

---

## 2. Detailed Evidence & Historical OSense XMLs (Spec §5.4)

### `L-CON-PF-01` — OSense Configuration Lineage (RMX3943 vs Historical/External Dumps)
- **Evidence Level:** `VERIFIED` (`occurrences.jsonl` + `external_dumps/` XMLs)
- **Confirmed in `RMX3943_C17_EU` (`occurrences.jsonl`):**
  - `sys_osense_feature_common_config.xml:skipLimitRefreshList` = `com.android.launcher; com.android.systemui; com.qqgame.happymj; com.coloros.assistantscreen` (4 items; flagship `PMX110` lists 8 items adding `jkchess`, `Yuanshen`, `lolm`, `oplus.camera`).
  - `sys_custom_osense_memory_decisionmaker_config.xml`: defines scenes `lowmem`, `lowmem_force_zram`, `lowmem_zram`, `bigAppPSI`, `gameAppPSI`, `threadPSI`, `multiWindowPSI`, `kswapdHighLoad`, with `memExHugepool_config` / `filemem_config` (`500..1500`), `freemem_config` (`90|150..120|150`), `zramload_config` (`90%`), `bglimit_config` (`5..10`), `cpuload_config` (`low=30; mid=95; high=100`).
  - `sys_osense_scene_event_config.xml` (on device, Phase 04 `S1h`): references `com.oplus.blur` (exact rule not dumped in Phase 04).
- **Confirmed in `external_dumps/oplus_ossi_dump` (ColorOS 15 Light reference, `my_stock/etc/extension/`):**
  - `sys_osense_feature_common_config.xml`: `POLICY_CLEAN=true`, `POLICY_OFREEZER=true`, `POLICY_PRELOAD=true`, `DCSLog=true`, `psiConfig` (`memConfig`/`ioConfig`), `atomicCleanProcessWhiteList`.
  - Present XMLs matching spec §5.4: `sys_osense_appmng_decisionmaker_config.xml`, `sys_osense_memory_decisionmaker_config.xml`, `sys_osense_memory_config.xml`, `sys_osense_cpu_decisionmaker_config.xml`, `sys_osense_io_decisionmaker_config.xml`, `sys_preload_config.xml`, `sys_athena_lock_app_config.xml`, `raiseAdj_blacklist.xml`.
- **Taxonomy:** `PERFORMANCE`, `POWER_THERMAL`
- **Important Caveat:** No evidence in this repo connects `OSense` XML policies to `persist.sys.oplus.anim_level` or to the marketed Laminar Flow Engine. They are independent memory/process/refresh-limit policies.

### `L-CON-PF-02` — Athena (`com.oplus.athena`)
- **Evidence Level:** `VERIFIED` (Phase 01 `optimization.md`, Phase 02 `occurrences.jsonl`)
- **RMX3943 App Features (`my_product` + `my_stock`):**
  - `athena.kill.light.os` (declared)
  - `athena.ams.max.cached.processes = 12|96-8|48-6|24-4|8` (memory-tiered cap)
  - `athena.kill.proactive_clean = true`
  - `athena.kill.adjust.priority.accord.memory = true`
  - `athena.kill.support_tap_renew = true`
  - `athena.fastclear.from.launcher` (declared)
  - `athena.support.quick_boot_up = 1`
  - `athena.silence.reboot.support` (declared)
  - `com.oplus.athena.ai_engine_clear_enable` (declared)
- **Historical `athena.boot.optimize.delay.ms = long:210000` (spec §5.1):** Not present in the `RMX3943_C17_EU` `occurrences.jsonl` slice queried above (`UNKNOWN` if moved/removed in ColorOS 17).
- **Community Context (`COMMUNITY REPORTED` / `VERIFIED` hook):** `ONextBox` (`AthenaPolicyHooker.kt`) hooks `com.oplus.athena.common.parser.a` (`getXmlString` for `sys_athena_config_list.xml`) to protect VPN (`KEEP_REASON_VPN = 36`) and FGS (`41`) apps; full package removal risks breaking Recents "Close All".
- **Taxonomy:** `PERFORMANCE`, `POWER_THERMAL`

### `L-CON-PF-03` — `OplusUIFirstManager` UX Boost & `OplusLauncher` Sandbox Overhead
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-05`, Phase 01 `optimization.md` §2.2)
- **Framework Side:** `NotificationManagerService.<clinit>` (`IS_LOW_ANIM_LEVEL = anim_level >= 3`) enables `OplusUIFirstManager.getInstance().setBinderThreadUxFlag(-1, 1)` on notification posts at levels `3`/`4` and **drops it at levels `1`/`2`**.
- **Launcher Side (Phase 01 `ColorOS-FoldMotion` report):** Inside sandboxed `com.android.launcher`, `setBinderThreadUxFlag` fails `/proc/...` access checks, throwing `ErrnoException` + stack walks (alongside `ChoreographerExtImpl.recordSkippedFrames`, `Debug.getCallers`, `DebugLogPUtils.debugLogP`, `TransitionJankTracker`, `OplusFileLog`).
- **Taxonomy:** `PERFORMANCE`, `SECURITY_DEPENDENT` (sandbox `/proc` denial)

### `L-CON-PF-04` — Separating Visual vs Non-Visual Consequences of LightOS Tiers

| Mechanism | Visual Quality | CPU Workload | Memory Pressure | Rendering Workload | Scheduling / Power | Should Blurnie Preserve? |
|---|---|---|---|---|---|---|
| `OplusViewCacheRusHelper` (`anim_level != 1`) | None | **Lower** (reuses inflated views) | Slightly higher cache, lower GC churn | Lower | Better startup | **YES** (avoid `anim_level=1` regression) |
| `NotificationManagerService.IS_LOW_ANIM_LEVEL` (`>= 3`) | None | Neutral | Neutral | Neutral | **Boosts SystemUI binder thread UX** | **YES** |
| `DimmerExtImpl.shouldSkipDimAnimation` (`3`/`4`) | Skips starting-surface dim | Slightly lower | Neutral | Lower overdraw during launch | Slightly faster perceived launch | Optional (`COSMETIC`) |
| `OSense` / `Athena` / `Hans` / `NandSwap` | None | Controls bg CPU | Essential on 6 GB RAM | None | Essential battery/thermal | **YES** (surgical allowlists only) |
| `BlurUtils::setPersistentEarlyWakeup` (with no blur) | None (dead) | Extra wakeup work | Neutral | Wasted SF hint | **Negative power/sched** | **Fix / suppress** if blur absent |
| `OplusDepthController` / `RenderNode` blur gates | High (blur/material) | Moderate | Higher (buffers) | **High GPU fill/bandwidth** | Higher thermal/power | Gate on real capability |

## Unresolved Gaps
- `sys_osense_scene_event_config.xml` reference to `com.oplus.blur` (seen by `grep -rl` in Phase 04 `S1h`) was not printed/inspected in repo logs (`UNKNOWN` exact rule).
- `athena.boot.optimize.delay.ms` (`long:210000` in ColorOS 15 spec §5.1) was not matched in `RMX3943_C17_EU` `occurrences.jsonl` (`UNKNOWN`).
- No controlled A/B frame-time, thermal, or Dimensity 6300 SLC trace exists in this repo to verify OPPO's official Laminar Flow / Tidal Engine claims (`UNKNOWN`).
- `OplusViewCacheRusHelper` runtime `sDebugViewCache` value was not dumped in Phase 04.
