# Hybrid LightOS Profile Feasibility Assessment

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification  
> **Target Environment:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), Dimensity 6300 (`MT6835` / Mali-G57 MC2, 8 GB RAM, 720×1604 LCD)  
> **Core Question (Spec §15, §22 Q21):** *Is a visually enhanced hybrid LightOS profile technically coherent and feasible while preserving LightOS performance, memory, power, and thermal safeguards?*

---

## 1. Executive Verdict: **YES — Architecturally Coherent, Conditionally Feasible (Tiered)**

Evidence from Phase 02, 03.2, and 04 establishes that **a hybrid profile is architecturally coherent** — ColorOS 17 itself already ships hybrid combinations in OEM builds (e.g., `RMX3951` pairs `ro.oplus.lightos=true` + `ro.oplus.os_type=light_low` + `light_weight_os` with `oplus.software.adaptive_smooth_animation`; `RMX3943` pairs `ro.oplus.lightos=true` with `coui_blur_enable=true`, `ro.surface_flinger.supports_background_blur=1`, `adaptive_smooth_animation`, and `qs_deform_enable=true`).

However, **feasibility depends strictly on which visual tier is targeted** and cannot be achieved by flipping `persist.sys.oplus.anim_level=1` alone:

| Hybrid Profile Tier | Goal | Feasibility on `RMX3943` | Main Blocker / Prerequisite |
|---|---|---|---|
| **Tier H0 — Stock Coherent Baseline (`anim_level=3/4`)** | Readable UI, zero mixed-mode glitches, all LightOS optimizations intact | **`SUPPORTED` today** | None (baseline) |
| **Tier H1 — Motion & Geometry Hybrid (No Live Blur)** | Better motion continuity, consistent corners, `ViewCache` + `NMS` UX boost + Athena/OSense + thermal safeguards preserved, opaque/static surfaces | **`FEASIBLE` (architecturally coherent)** | Harmonize `ta.gdc`/`ta.gdx` springs with `_low` durations (or verify `ro.oplus.animationlevel` effect in Phase 05.2); align `SMOOTH_ON` vs `oplus.software.windowanimaiton.light` (`0.0f` window corners); keep `MaterialColorManager` non-transparent. |
| **Tier H2 — Static/Selective Material Hybrid (`anim_level=2` or selective)** | HWUI backdrop + COUI base blur + smoother Launcher motion without Launcher SF blur mismatch or `ViewCache` loss | **`PARTIAL` / Conditional** | Requires verifying backend blur (`com.oplus.blur` priv-app + `gauss_blur_disabled` absent) **and** accepting/mitigating `NMS` UX boost loss & `DimmerExtImpl` dim skip. |
| **Tier H3 — Full Live Blur & Lighting Hybrid** | Live SystemUI shade/notification blur, Launcher SF depth blur, COUI spotlight/caustic shadows, full spring/transition vocabulary, **while** keeping OSense/Athena/power/thermal intact | **`UNKNOWN` (blocked pending Phase 04 Stage 1g–1i & `MT6835` benchmarks)** | Blocked by: (1) `app_v2.xml` excluding `com.oplus.blur`; (2) `ro.oplus.gaussianlevel=1`; (3) undeclared `com.oplus.appcompat.texture_effect.Enable`; (4) unproven `librenderkit.so` / Mali-G57 MC2 frame-time & thermal headroom. |

---

## 2. Evaluation of Every Spec §15 Hybrid Pillar

| Hybrid Pillar (Spec §15) | Required Mechanisms | Status on `RMX3943` | Feasibility & Risk |
|---|---|---|---|
| **1. Higher-quality motion** | Launcher springs (`ta.gdx` vs `ta.gdc`), `SpringScrollHelper` (1500 vs 2300), `AdaptiveSmoothAnimUtils` (`ENABLE_SPRING_SLIDE_ANIM`), `OplusViewSeamlessTransition` | **Code exists (`SUPPORTED` in firmware)**; `ro.oplus.lightos=true` pins WM transitions to `_low` | **High (if harmonized)** — avoid raw `ta.gdx` + `_low` mismatch; prefer `anim_level=2` or targeted synchronization after Phase 05.2 validation. |
| **2. Consistent corner geometry** | Reconcile `OplusSmoothRoundedManager.SMOOTH_ON` / `RoundCornerUtil` with `OplusWindowAnimationManager.getWindowCornerRadius()` (`0.0f`) | **Contradicted** by `oplus.software.windowanimaiton.light` | **Moderate** — requires removing/reconciling the window-corner authority mismatch; safe if both stay consistent (either both rounded or both square). |
| **3. Improved animation continuity** | `ShellContinuousTransitionUtils.ENABLE_FULL_SCENE_CONTINUOUS` (false only at `4`), `ActivityOptionsExtImpl.ENABLE_SHORTCUT_CONTINUOUS` (`1`/`2`), `light_weight_os` recents/folder | **Partial** — continuous transitions on at `3`, shortcut continuous on at `1`/`2`, recents/folder stay light via `light_weight_os` | **High** — `anim_level=3` already enables `ENABLE_FULL_SCENE_CONTINUOUS`; deeper continuity requires verifying `light_weight_os` consumers in Phase 05.2. |
| **4. Appropriate visual materials** | `MaterialColorManager`, `COUIMaterialStateManager`, `ScrimControllerExImp`, `texture_effect.Enable`, `system_material_blur_enable` / `stroke_enable` | **Blocked/Partial** — no `BlurService` registered, `gauss_blur_disabled=true`, `texture_effect.Enable` undeclared | **Conditional** — **do not** enable transparent materials unless a verified backdrop (live blur or `WallpaperBlurDrawable`) is confirmed active. |
| **5. Adaptive rendering quality** | Fall back cleanly to static blur (`OplusStaticBlurView`) or solid scrims (`SOLID`) when backend unavailable, under low battery (`super_powersave_mode_state`), or thermal load | **Design requirement** (currently ColorOS gates are static `<clinit>`, not runtime-adaptive) | **High (architectural value)** — a future Blurnie engine can implement pre-flight capability detection and safe static fallbacks. |
| **6. Existing memory optimizations** | `OSense` memory decision maker, `Athena`, `Hans`/`OFreezer`, `OplusViewCacheRusHelper` | **Independent** except `ViewCache` (`anim_level=1` turns it off) | **High** — trivially preserved by avoiding raw `anim_level=1` (use `2`+ or decouple ViewCache). |
| **7. Existing application startup optimizations** | `OplusUIFirstManager`, `LAUNCH_APP_QUICK_SPEED`, precache, `DimmerExtImpl` dim skip, `NMS` UX boost | **Partially coupled** (`anim_level <= 2` drops `NMS` UX boost and dim skip) | **High–Moderate** — `UIFirst`/precache stay intact; monitor `NMS` dispatch latency and launch dim if moving below `3`. |
| **8. Existing power management** | Doze, `super_powersave_mode_state`, `Hans`, `Athena` | **Independent** | **High** — zero reason to alter. |
| **9. Existing thermal safeguards** | Platform thermal daemon / throttling | **Independent** | **High** — strictly preserved (Spec §21). |

---

## 3. Why `anim_level = 2` Is Architecturally Cleaner Than `anim_level = 1` (Key Insight)

Before concluding any runtime test, static analysis shows that on `RMX3943`:

- `anim_level = 2` unlocks the **same** HWUI backdrop, COUI base material blur, `ta.gdx` spring table, G2 smooth corners, `ENABLE_SPRING_SLIDE_ANIM`, and `VolumeMaterialCapability.PLATFORM` backend as `anim_level = 1`.
- Unlike `anim_level = 1`, `anim_level = 2` **keeps `OplusViewCacheRusHelper` (ViewCache) enabled** and **keeps `ui.gdg.gdi()` = `false`** (avoiding Launcher's mismatched `setBackgroundBlurRadius` request that drops `OplusStaticBlurView`).
- It also uses `OplusViewSeamlessTransition` A config (`dim 0.5`) instead of A+ blur+corners over an unverified blur backend.
- Remaining unresolved cost at `anim_level = 2`: `MaterialColorManager` transparency still requires a valid backdrop, `NotificationManagerService` UX boost is still off, `DimmerExtImpl` still runs dim, and `_low` WM transitions + `0.0f` window corners still persist.

This makes **`anim_level = 2` (with verified backdrop)** — not `anim_level = 1` — the most coherent reference point for evaluating a future hybrid profile.

---

## 4. What Must Be Proven Before Committing to Tier H2/H3

1. **Phase 04 Stage 1g–1i (pending reboot):** Confirm whether `com.oplus.blur` registers as priv-app, binds cleanly, and outputs **non-zero** `backgroundBlurRadius` / real blurred frames on `RMX3943`.
2. **MT6835 GPU / Power / Thermal Budget:** Measure frame times, Jank %, memory delta, battery draw, and thermal rise with live blur enabled vs stock `anim_level=3`.
3. **Phase 05.2 Runtime Truth Validation:** Compare `anim_level=2` vs `anim_level=1` vs `anim_level=3` on `RMX3943` once `BlurService` status is settled (see [../reports/phase-05-2-proposal.md](../reports/phase-05-2-proposal.md)).
4. **Raw APK Verification:** Verify exact R8-obfuscated consumers and historical ColorOS 15 vs 17 COUI differences that are outside the currently checked-in repo snapshots (see [../reports/unresolved-questions.md](../reports/unresolved-questions.md)).

> **Bottom line:** A hybrid LightOS profile is **coherent by design** because LightOS is a distributed collection of largely independent policies rather than a single monolithic switch. The optimal future Blurnie target is **Tier H1** (guaranteed safe without blur backend) scaling gracefully to **Tier H2** *only* on devices where `BlurService` rendering and `MT6835` performance budgets are verified at runtime.
