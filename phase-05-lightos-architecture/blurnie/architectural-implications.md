# Architectural Implications for a Future Blurnie Rewrite

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification  
> **Target Environment:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), Firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), Profile `GDPR_realme-Light`, SoC `MT6835` (Dimensity 6300, Mali-G57 MC2)  
> **Status:** Design foundation only — **no Blurnie implementation is performed in Phase 05.1** (Spec §1, §15, §21).

---

## 1. Critical Evaluation of the Hypothesized Layer 0–5 Architecture (Spec §15)

Spec §15 proposed a six-layer conceptual architecture as a hypothesis to test against actual LightOS implementation evidence:

- **Layer 0** — Device classification and capability discovery.
- **Layer 1** — Package and implementation availability.
- **Layer 2** — Framework capabilities and configuration dependencies.
- **Layer 3** — Rendering, blur, materials and lighting.
- **Layer 4** — Animation, spring physics and geometry.
- **Layer 5** — Launcher, SystemUI and application-level presentation.

### Verdict: **Partially accurate, but too linear — revision required**

Evidence from Phase 02, Phase 03.2 (`research.db`, `workstream-reports/ws3.1..ws3.6`), and Phase 04 (`phase-04-runtime/findings.md`) shows that ColorOS 17 LightOS is **not** a clean vertical stack where Layer 0 drives Layer 1 → Layer 2 → Layer 3 → Layer 4 → Layer 5. Instead, it exhibits **three structural properties that break strict layering**:

1. **Cross-cutting side-effects and shared control keys (`persist.sys.oplus.anim_level`):** A single writable property simultaneously gates **Layer 3** (`RenderNode.setBackgroundRenderEffect`, `COUIMaterialStateManager`, `MaterialColorManager`, `VolumeMaterialCapability`), **Layer 4** (`OplusSmoothRoundedManager`, `RoundCornerUtil`, `CustomRectFSpringAnim`, `SpringScrollHelper`, `AdaptiveSmoothAnimUtils`), and **non-visual performance/scheduling policy** (`OplusViewCacheRusHelper`, `NotificationManagerService.IS_LOW_ANIM_LEVEL` → `OplusUIFirstManager` binder-thread UX boost, `DimmerExtImpl`).
2. **Parallel, orthogonal authorities inside the same layer:**
   - Inside **Layer 3**, there are **four separate rendering/blur paths** (HWUI backdrop `RenderEffect`, offscreen `BlurService` IPC + AGSL `RuntimeShader`, SurfaceFlinger `setBackgroundBlurRadius`, and OPlus hardware material nodes `OplusMaterialUtil`), governed by independent gates (`com.oplus.blur` package presence, `com.android.systemui.gauss_blur_disabled`, `ro.oplus.gaussianlevel`, `ui.gdg.gdi()`, and undeclared `com.oplus.appcompat.texture_effect.Enable`).
   - Inside **Layer 4**, corner geometry has **two contradicting authorities** (`OplusSmoothRoundedManager.SMOOTH_ON` / `RoundCornerUtil.isSmoothRoundRectOn()` reading `anim_level < 3` vs `OplusWindowAnimationManager.getWindowCornerRadius() = 0.0f` reading `oplus.software.windowanimaiton.light`), and motion has **two inverted numeric scales** (`persist.sys.oplus.anim_level` where `1 = A+ flagship` vs `OplusPlatformLevelUtils.getPlatformAnimationLevel()` where `1 = low`).
3. **Missing explicit Performance & Lifecycle Planes:** The hypothesized Layer 0–5 model omits two realities discovered in Phases 03–04:
   - **Performance / Scheduling / Thermal Plane** (`OSense`, `Athena`, `OplusUIFirstManager`, `OplusViewCacheRusHelper`, `NotificationManagerService.IS_LOW_ANIM_LEVEL`), which must be treated as a first-class orthogonal plane so visual upgrades do not silently strip memory/scheduling safeguards.
   - **Binding-Time & Cache Plane** (build-time `ro.*`/XML vs boot-time `app_v2.xml` & `ConfigManager.execAppFeatureInit()` vs `<clinit>` static caches vs dynamic readers vs per-frame rendering), which determines whether any change takes effect immediately, after process restart, or only after reboot.

### Revised Architectural Model for Future Blurnie Design

```mermaid
flowchart TB
    subgraph P0["Layer 0 — Device Identity & Static Classification"]
        L0A["Build/Partition Identity\n(ro.oplus.lightos, ro.oplus.os_type,\nro.oplus.image.my_stock.type,\nro.oplus.gaussianlevel, ro.oplus.animationlevel)"]
        L0B["SKU & Hardware Profile\n(ro.oplus.memory.size, MT6835/RE6092,\nEUEX, GDPR_realme-Light)"]
    end

    subgraph P1["Layer 1 — Package & Implementation Presence"]
        L1A["SKU Package Policy\n(/my_stock/etc/config/app_v2.xml)"]
        L1B["Filesystem vs PMS Registration\nvs Priv-App Exposure (e.g. com.oplus.blur)"]
        L1C["Bundled Code / Library Check\n(OplusLauncher R8, COUI, librenderkit.so)"]
    end

    subgraph P2["Layer 2 — Configuration & Lifecycle Bus"]
        L2A["AppFeature SQLite Provider\n(/data/system/config_feature.db)"]
        L2B["OplusFeatureConfigManager\n(oplus.software.* XML)"]
        L2C["Properties & Settings\n(persist.sys.oplus.anim_level,\nsystem_material_*, animationBlurrySwitch)"]
        L2D["Cache & Refresh Model\n(build / boot / clinit / dynamic)"]
    end

    subgraph P3["Layer 3 — Parallel Rendering & Material Capability"]
        L3A["Path A: HWUI Backdrop\n(RenderNode)"]
        L3B["Path B: BlurService IPC\n+ AGSL RuntimeShader"]
        L3C["Path C: SurfaceFlinger\nsetBackgroundBlurRadius"]
        L3D["Path D: COUI Material / Texture\n(texture_effect.Enable, stroke)"]
    end

    subgraph P4["Layer 4 — Motion, Transitions & Geometry"]
        L4A["Launcher Springs & Recents\n(ta.gdx/ta.gdc, light_weight_os)"]
        L4B["Framework/WM Transitions\n(OplusAnimationUtils _low,\nAdaptiveSmoothAnimUtils)"]
        L4C["Corner Geometry Authorities\n(SMOOTH_ON vs windowanimaiton.light)"]
    end

    subgraph P5["Layer 5 — Subsystem Presentation Policies"]
        L5A["SystemUI / Notification / QS / Volume"]
        L5B["OplusLauncher / Depth / Recents"]
        L5C["Apps & COUI Widgets"]
    end

    subgraph PO["Orthogonal Plane — Performance, Memory & Thermal Guardrails"]
        OA["OSense / Athena / Hans / OFreezer"]
        OB["ViewCache & NMS UX Boost"]
        OC["Power / Thermal Safeguards"]
    end

    P0 --> P1 --> P2
    P2 --> P3
    P2 --> P4
    P2 -. "side-effect coupling\n(anim_level <= 2)" .-> OB
    P3 --> P5
    P4 --> P5
    PO -. "must be preserved\nindependently" .-> P5
```

---

## 2. Structural Answers to Spec §15 Design Questions

| Question (Spec §15) | Evidence-Backed Answer | Evidence Level | Primary Reference |
|---|---|---|---|
| **Which layers are genuinely independent?** | (1) `OSense`/`Athena` memory/process policies are independent of `anim_level`. (2) `TileDeformOutlineProvider` (QS deformation) is independent of `qs_deform_enable` and `anim_level`. (3) `BlurService` native/APK logic contains no `anim_level` checks. (4) `com.android.launcher.light_weight_os` is independent of `anim_level`. (5) `oplus.software.windowanimaiton.light` is independent of `anim_level` and `OplusSmoothRoundedManager`. | **VERIFIED** | `F-3.1-13`, `F-3.3-07`, `F-3.3-08`, `F-4.01`, `ws3.4`, `ws3.6` |
| **Which layers must remain synchronized?** | (1) **Transparency ↔ Backdrop:** `MaterialColorManager` zeroed fills (`anim_level ≤ 2`) require an active blur engine (`com.oplus.blur` installed & bound, `gauss_blur_disabled` absent). (2) **Launcher Blur Request ↔ Framework Support:** `OplusDepthController` calling `OplusBlurManager.setBackgroundBlurRadius` (`ui.gdg.gdi() == true`) must match `OplusBlurViewUtils.isSupportBlur()` and static blur fallback (`OplusStaticBlurView`). (3) **Spring Table ↔ Transition Vocabulary:** `ta.gdx` underdamped Launcher springs (designed for ~350 ms) must align with framework transition durations (`OplusAnimationUtils` vs `_low` 283/162/183 ms). (4) **App Smooth Corners ↔ WM Window Corners:** `SMOOTH_ON` / `RoundCornerUtil` must stay coherent with `OplusWindowAnimationManager.getWindowCornerRadius()`. | **VERIFIED** (individual gates) / **STRONG EVIDENCE** (combined defect) | `root-cause-report.md` §1, `ws3.6-reconciliation.md` §3, `F-4.02` |
| **Which capabilities require multiple dependencies?** | (1) **Live SystemUI shade blur:** requires `com.oplus.blur` registered as priv-app + `exported=true` + `READ_FRAME_BUFFER` / `OPLUS_COMPONENT_SAFE` + `gauss_blur_disabled` absent + `OplusBlurStartable` executing `Blur.initBlur()` + `ScrimUtil` tier ≤ 2 (or valid blur drawable). (2) **COUI decorative spotlight/caustic:** requires `anim_level ∈ {1, 2}` + `coui_blur_enable=true` + `!is_immersive_theme` + `system_material_blur_enable=1` + `com.oplus.appcompat.texture_effect.Enable = true` (currently **undeclared**) + `system_material_stroke_enable=1` (for stroke). (3) **Smooth corners in COUI apps:** requires `SDK_INT > 31` + COUI OS version ≥ 34 + `(animLevel < 3 || upgradeAnimLevel < 3)` + `(defaultSmoothWeight / 100.0 != 2.0)`. | **VERIFIED** | `F-3.5-01`, `F-4.01`–`F-4.05`, Spec §5.2 |
| **Which decisions are centralized?** | (1) **SKU package exclusion:** `/my_stock/etc/config/app_v2.xml` parsed during PMS scanning. (2) **AppFeature storage:** `AppFeatureProvider` backed by `/data/system/config_feature.db` (`system_server`), re-imported at boot. (3) **Read-only platform classification:** `OplusPlatformLevelUtils` (`ro.oplus.lightos`, `ro.oplus.animationlevel`, `ro.oplus.gaussianlevel`). | **VERIFIED** | `F-4.01`, `F-4.03`, `F-3.3-01`, `F-3.3-07` |
| **Which decisions are package-specific?** | (1) `OplusLauncher` reads `com.android.launcher.light_weight_os`, `OVERLAY_DISABLED`, `device_rm`, and uses R8-obfuscated `ui.gdg`/`ui.gdc`. (2) `SystemUI` / `SystemUIPlugin` maintain separate `ScrimUtil` vs capsule `debug.systemui.anim_level` priority orders. (3) Each APK bundles its own copy of `COUIMaterialStateManager` / COUI library (e.g., SystemUI, SystemUIPlugin, UXDesign, ColorfulEngine, OplusLauncher). (4) `NotificationManagerService` computes `IS_LOW_ANIM_LEVEL` for binder-thread UX boost. | **VERIFIED** | `ws3.1`–`ws3.5`, `feature-gate-precedence.md` |
| **Which decisions are cached?** | Static `<clinit>` caches dominate: `ScrimUtil`, `FeatureOption`, `NotificationFeatureOption`, `COUIMaterialStateManager`, `OplusSmoothRoundedManager`, `RoundCornerUtil`, `AdaptiveSmoothAnimUtils`, `NotificationManagerService.IS_LOW_ANIM_LEVEL`, `QSPanelAnimatorManager`, `ui.gdg.gda()`. Dynamic/non-cached exceptions: `OplusViewSeamlessTransition.isFeatureEnable(ActivityRecord)` reads `persist.sys.oplus.anim_level` dynamically; `VolumeFeatureOption.isVolumeDynamicBlurEnable` is lazy. | **VERIFIED** | `feature-gate-precedence.md`, `root-cause-report.md` §5–§6 |
| **Which capabilities cannot be inferred from configuration alone?** | (1) **Actual `com.oplus.blur` availability:** APK exists at `/system_ext/priv-app/BlurService/BlurService.apk` yet is absent from PMS due to `app_v2.xml` (`F-4.01`). (2) **Live rendering success after bind:** even if `BlurService` binds and `ro.surface_flinger.supports_background_blur=1`, MT6835 / `librenderkit.so` actual blur output requires runtime measurement (`experiment-plan.md` Gate C). (3) **Effective `OplusFeatureConfigManager` vs dead XML decoys:** `qs_deform_enable` and `disable_volume_blur` are declared `true` in XML yet never queried (`F-3.1-13`, `F-3.5-05`). (4) **Cross-process cache skew:** whether SystemUI and Launcher read identical `animationBlurrySwitch` values at boot (`ws3.6` gap 5). | **VERIFIED** (1–3) / **UNKNOWN** (4) | `F-4.01`, `F-4.02`, `F-3.1-13`, `F-3.5-05`, `ws3.6` |
| **Which existing LightOS optimizations should be preserved?** | See [optimizations-to-preserve.md](optimizations-to-preserve.md): Athena/OSense memory scenes, `OplusUIFirstManager` binder-thread UX boost, `OplusViewCacheRusHelper` ViewCache (disabled uniquely at `anim_level=1`), `Hans`/`OFreezer` process freezing, thermal/power safeguards, and `skipLimitRefreshList` protections. | **VERIFIED** (presence/coupling) / **INFERRED** (net benefit on MT6835) | `F-3.3-04`, `F-3.3-07`, Spec §4.5, §5.4 |

---

## 3. Core Design Imperatives for a Future Blurnie Rewrite

1. **Discover before mutating — never assume a flag implies a capability.** Blurnie must query **actual** availability across all 9 dimensions defined in [capability-model.md](capability-model.md) (starting from PMS registration & priv-app state, not just `getprop` or XML declarations).
2. **Enforce coherence invariants as atomic capability bundles.** Never enable a visual consumer (e.g., transparent `MaterialColorManager` fills or `OplusDepthController` SF blur requests) unless its corresponding backend dependency is verified `SUPPORTED` (see [dependency-requirements.md](dependency-requirements.md)).
3. **Never treat `persist.sys.oplus.anim_level` as a clean visual slider.** Changing it globally from `3`/`4` to `1` triggers side-effect regressions (`ViewCache=false`, `NMS UX boost=false`, `DimmerExtImpl` dim skip off) and mixes A+ consumers with locked `ro.*`/feature light-tier authorities.
4. **Decouple visual profile from performance/memory policy.** Any future rewrite must explicitly preserve OSense/Athena, thermal/power limits, and—if possible without destabilizing the UI—avoid losing ViewCache and notification UX boost.
5. **Respect binding-time boundaries.** Properties/features read in `<clinit>` or during PMS scan cannot be safely hot-toggled inside a running session; Blurnie must classify every target capability by its refresh boundary (`build`, `boot`, `package_scan`, `process_start`, `clinit`, `dynamic`, `per_frame`).
6. **Respect security boundaries as hard architectural constraints.** Non-privileged installs of `com.oplus.blur` are downgraded to `exported=false` (`F-4.04`) and lack `READ_FRAME_BUFFER` / `OPLUS_COMPONENT_SAFE` trust (`F-4.05`). Blurnie must never attempt to bypass permission or security enforcement (Spec §14, §21).
7. **Design for graceful, readable degradation.** On `RMX3943`-class hardware where `texture_effect.Enable` is absent, `ro.oplus.gaussianlevel=1`, or `BlurService` is unserviceable, the safe fallback must always be legible opaque/solid or verified static-blur surfaces — never zero-alpha transparent fills over empty backdrops.

---

## 4. What Blurnie Must *Not* Do

- Do **not** blindly set `persist.sys.oplus.anim_level=1` on stock `RMX3943` without verified backend prerequisites.
- Do **not** touch inert/dead properties (`sys.oplus.anim_level`, `sys.oplus.blur.level`, `sys.oplus.device_level`, `sys.oplus.high_end_device`, `debug.renderengine.graphite`, `ro.oplus.display.disable.volume_blur`).
- Do **not** equate `ro.oplus.lightos=true` or `GDPR_realme-Light` with a single global switch.
- Do **not** disable `com.oplus.athena`, `OSense`, `OplusUIFirstManager`, `Hans`/`OFreezer`, or thermal/power throttling as part of visual enhancement.
