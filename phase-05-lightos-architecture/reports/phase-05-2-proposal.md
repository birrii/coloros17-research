# Phase 05.2 Research Proposal

> **Phase:** 05.1 → 05.2 Transition Plan  
> **Goal:** Close the highest-leverage evidence gaps identified in Phase 05.1 **before** designing or implementing any ground-up Blurnie rewrite.  
> **Target Environment:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37).

---

## 1. Guiding Rule

Do **not** begin implementing Blurnie until Priorities P1 and P2 below are resolved. Otherwise, the rewrite would have to guess whether live blur even renders on `MT6835` and whether `app_v2.xml` RAM gating can be cleanly classified at runtime.

---

## 2. Prioritized Investigation Tracks

### Priority P1 — Close the Live Blur Backend Question (Phase 04 Stages 1g–1i)

**Goal:** Determine decisively whether `com.oplus.blur` + `librenderkit.so` produces working blur on `RMX3943` (`MT6835` / Mali-G57 MC2).

| Step | Action | Decision Gate / Output |
|---|---|---|
| **P1.1** | Complete Phase 04 Stage 1g (reboot with read-only bind-mount test removing `com.oplus.blur` from `app_v2.xml`). | Gate A: Does `pm path com.oplus.blur` resolve to `/system_ext/priv-app/BlurService/BlurService.apk` with `exported=true`? |
| **P1.2** | Stage 1h: Re-check `OplusBlurStartable` → `Blur.initBlur()` → `ServiceConnector.bindService()` with `gauss_blur_disabled` removed. | Gate B: `[bindService] success=true` and live `com.oplus.blur` process? |
| **P1.3** | Stage 1i: Measure `dumpsys SurfaceFlinger` `backgroundBlurRadius` while shade is open + record screen capture. | Gate C: Non-zero radius & real blur pixels? **If NO → Tier H3 is `UNSUPPORTED` on `MT6835`, focus Blurnie on Tier H1.** |
| **P1.4** | If P1.3 succeeds, measure frame times (jank %), RAM usage, battery drain, and thermal rise vs stock `anim_level=3`. | Quantifies `PERFORMANCE` and `POWER_THERMAL` feasibility (Spec §16 Dim 6–7). |

### Priority P2 — Decompile Raw `RMX3943` Classification Parsers & COUI Parity (Offline)

**Goal:** Resolve the remaining code-level `UNKNOWN` items (`UQ-09` through `UQ-16`) directly from raw `RMX3943` firmware artifacts.

1. **`app_v2.xml` parser in `oplus-services.jar` (`UQ-12`):** Establish exact `memory` calculation, whether RAM expansion affects it, `enable`/`disable`/`del_disable` precedence, priority tie-breaking, and boot-only vs post-boot re-evaluation.
2. **COUI library audit across APKs (`UQ-13`):** Extract and compare `AnimLevel`, `UIUtil`, `RoundCornerUtil`, and `COUIMaterialStateManager` across SystemUI, SystemUIPlugin, Launcher, UXDesign, ColorfulEngine, and SoundRecorder to verify whether thresholds differ per package.
3. **Full-partition scan for orphan props (`UQ-09`, `UQ-10`, `UQ-11`):** Scan all `/system_ext`, `/vendor`, `/odm`, and `init*.rc` files for producers/consumers of `sys.oplus.{anim_level,blur.level,device_level,high_end_device,blur_enable,live_blur,support_blur}` and `ro.oplus.display.disable.volume_blur`.
4. **OSense / Athena ColorOS 17 XML diff (`UQ-16`):** Compare `sys_osense_*`, `sys_athena_*`, and `sys_preload_config.xml` between historical `RMX3943` OS 15 and target OS 17 to confirm what remains active and what should be preserved.
5. **Android 17 QPR2 branch check (`UQ-14`):** Inspect build fingerprint and SurfaceFlinger binary strings to confirm exact AOSP blur branch parity.

### Priority P3 — Discriminating Mixed-Mode Runtime Validation (`anim_level=2` vs `1` vs `3`)

**Goal:** Validate the static prediction that `anim_level=2` is cleaner than `anim_level=1` (`UQ-07`), and capture `MATERIAL_*` logs (`UQ-08`) and boot-order cache observations (`UQ-06`).

- Single-variable test matrix (only after P1 settles `BlurService` status):
  - `anim_level=3` (stock baseline)
  - `anim_level=2` (ViewCache ON, `ui.gdg.gdi()` OFF, A seamless dim 0.5)
  - `anim_level=1` (ViewCache OFF, `ui.gdg.gdi()` ON, A+ seamless)
- Capture: `COUIMaterialStateManager` logs, `OplusBlurViewUtils` behavior (`UQ-05`), `ScrimBlurStateUtilsExImpl` front-scrim output (`UQ-04`), and `cmd overlay list --user all` (`UQ-18`).

### Priority P4 — Blurnie Architecture Design Spec (Pre-Implementation)

Once P1–P3 are complete, produce a concrete Blurnie v2 design specification covering:
- Runtime capability probe implementing the **9-dimension model** ([../blurnie/capability-model.md](../blurnie/capability-model.md)).
- Atomic coherence profiles (**Tier H0 / H1 / H2 / H3** per [../blurnie/hybrid-profile-feasibility.md](../blurnie/hybrid-profile-feasibility.md)).
- Graceful fallback engine respecting `super_powersave_mode_state`, thermal state, and `BlurService` health.
- Explicit preservation guarantees for `OSense`, `Athena`, `Hans`/`OFreezer`, `OplusUIFirstManager`, and `ViewCache`.

---

## 3. Exit Criteria for Phase 05.2

Phase 05.2 is complete when:
1. `com.oplus.blur` + `librenderkit.so` feasibility on `RMX3943` has a **`VERIFIED`** verdict (working + benchmarked, OR hard-blocked).
2. `app_v2.xml` parser logic and `memory` classification are **`VERIFIED`** in bytecode.
3. The optimal coherent hybrid tier (**H1**, **H2**, or **H3**) is selected with measured frame-time, memory, and thermal evidence.
