# Proposed Capability Classification Model for Blurnie

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification  
> **Basis:** Spec §16 (5 primary statuses + 9 orthogonal dimensions) and §18 (evidence levels).  
> **Status:** Conceptual taxonomy for a future rewrite — **no implementation in Phase 05.1**.

---

## 1. Primary Capability Statuses (Spec §16)

Every visual, motion, rendering, or subsystem capability evaluated by a future Blurnie engine must be assigned one of five statuses — computed from the **conjunction** of its verified dependencies, never from a single property or XML string:

| Status | Definition | Example on `RMX3943_17.0.0.110(EX01)` |
|---|---|---|
| **`SUPPORTED`** | Implementation exists, consumer exists, all runtime/security/hardware dependencies are satisfied, and output is confirmed functional. | `TileDeformOutlineProvider` QS deformation (unconditional geometry); `OplusViewCacheRusHelper` ViewCache at `anim_level ∈ {2,3,4}`; `NotificationManagerService` UX boost at `anim_level ∈ {3,4}`. |
| **`RESTRICTED`** | Implementation and consumer exist in firmware, **but** an active configuration policy (`app_v2.xml`, `AppFeature`, `ro.*`, `OplusFeatureConfigManager`, or `Settings`) prevents normal execution or installation. | `com.oplus.blur` (APK present on disk at `/system_ext/priv-app/BlurService/BlurService.apk`, excluded by `app_v2.xml` `memory="4,6,8"`); `OplusBlurStartable` / `Blur.initBlur()` (blocked by `gauss_blur_disabled`); `OplusBlurViewUtils.isSupportBlur()` (blocked by `ro.oplus.gaussianlevel=1`); `OplusWindowAnimationManager` corners (blocked by `oplus.software.windowanimaiton.light`). |
| **`PARTIAL`** | Some sub-capabilities or consumers activate while paired requirements remain blocked, missing, or contradicted — producing an incomplete or degraded result. | COUI material stack at `anim_level=1` (`MATERIAL_BLUR_ENABLE=true` while `MATERIAL_FEATURE_ENABLE=false` and `system_material_stroke_enable=0`); `MaterialColorManager` transparency at `anim_level=1` without `BlurService` backdrop; Launcher `ta.gdx` springs paired with `_low` window transitions. |
| **`UNSUPPORTED`** | Required code, service, resource, or hardware capability is absent from the firmware/device or fundamentally incompatible with its branch/API level. | `LauncherContentAnimManager` class by name (absent/R8-replaced in `OplusLauncher.apk`); `com.oplus.framework.rro.devicecase` overlay (not installed); `com.oplus.appcompat.texture_effect.Enable` declaration (absent from all `RMX3943` partitions — **note:** reader exists, so the *feature declaration* is absent while the *effect capability* is `RESTRICTED`/`UNSUPPORTED` pending runtime test). |
| **`UNKNOWN`** | Insufficient verified evidence across one or more mandatory dimensions (e.g., raw APK absent from repo or pending runtime validation). | Real GPU/RenderEngine blur rendering feasibility of `librenderkit.so` on `MT6835` Mali-G57 MC2 when `com.oplus.blur` is actually bound; exact consumer of `sys.oplus.blur_enable` / `sys.oplus.live_blur` / `sys.oplus.support_blur`; `ScrimBlurStateUtilsExImpl` front-scrim behavior when `Blur.initBlur()` was skipped. |

---

## 2. The Nine Orthogonal Dimensions (Never Collapse Together)

Spec §16 requires keeping nine dimensions strictly separate. Collapsing them into a single boolean (e.g., "blur is enabled") is the exact error that caused prior tools and mixed-mode experiments to misdiagnose `RMX3943`.

| # | Dimension | Question Answered | Possible Values | Why It Must Stay Separate |
|---|---|---|---|---|
| 1 | **Declaration Status** | Is the key/feature/property declared in XML, `build.prop`, `Settings`, or `app_v2.xml`? | `DECLARED_TRUE`, `DECLARED_FALSE`, `DECLARED_PRESENT_NULL`, `UNDECLARED`, `DUPLICATE_OVERRIDDEN`, `UNKNOWN` | Decoy flags (`qs_deform_enable`, `disable_volume_blur`) are `DECLARED_TRUE` with zero consumers (`F-3.1-13`, `F-3.5-05`). |
| 2 | **Implementation Availability** | Does the implementing APK, JAR, class, method, resource, or native library exist and is it registered/installed? | `INSTALLED_PRIV_APP`, `INSTALLED_SYSTEM`, `INSTALLED_DATA_APP`, `ON_DISK_NOT_INSTALLED`, `ABSENT_FROM_FIRMWARE`, `R8_RENAMED`, `UNKNOWN` | `BlurService.apk` is `ON_DISK_NOT_INSTALLED` (`F-4.01`): checking only the filesystem gives a false positive. |
| 3 | **Consumer Availability** | Does any acquired code path actually read the identifier and branch on it? | `ACTIVE_CONSUMER`, `CONDITIONAL_CONSUMER`, `DEAD_BRANCH`, `NO_CONSUMER_IN_SCOPE`, `UNKNOWN` | `sys.oplus.anim_level` is set at runtime (`=1`) yet has `NO_CONSUMER_IN_SCOPE` (`F-3.3`, `F-4.07`). |
| 4 | **Runtime Initialization** | Did the owning service, static `<clinit>`, provider row, or IPC bind actually execute and succeed? | `INITIALIZED`, `SKIPPED_BY_GATE`, `BIND_FAILED`, `CACHED_STALE`, `NOT_YET_RUN`, `UNKNOWN` | `OplusBlurStartable` can pass its gate and call `Blur.initBlur()`, yet `ServiceConnector.bindService()` still returns `BIND_FAILED` (`F-4.02`). |
| 5 | **Rendering Availability** | Can the graphics pipeline (HWUI, AGSL, SurfaceFlinger, `RenderEngine`, `librenderkit.so`) actually produce pixels for the effect? | `RENDERING_CONFIRMED`, `CLIENT_GATE_DENIED`, `ZERO_RADIUS_MEASURED`, `NO_BACKEND_ATTACHED`, `UNKNOWN` | As Spec §18 warns: successful initialization ≠ correct rendering. `backgroundBlurRadius` measured `0` on `160/160` layers (`F-4.02`). |
| 6 | **Hardware Feasibility** | Does the physical SoC/GPU/RAM/display (e.g., `MT6835` / Mali-G57 MC2 / 8 GB / 720×1604 LCD) support the capability? | `HARDWARE_CAPABLE`, `HARDWARE_CONSTRAINED`, `HARDWARE_MISSING`, `UNKNOWN` | `MT6835` is classified *middle* in `oplus-framework-res` (`root-cause-report.md` §10 item 7), yet software gates pin it to light tier. Hardware capability must not be conflated with SKU gating. |
| 7 | **Performance Feasibility** | Does enabling the capability stay within acceptable frame-time, memory, startup, thermal, and battery budgets on target hardware? | `ACCEPTABLE`, `COSTLY_TRADEOFF`, `REGRESSES_OPTIMIZATION`, `THERMAL_POWER_RISK`, `UNKNOWN` | Even if blur renders correctly, `anim_level=1` loses ViewCache and notification UX boost and increases GPU/memory load on `MT6835`. |
| 8 | **Effective State** | What is the actual observable behavior seen by the user right now? | `ACTIVE_COHERENT`, `ACTIVE_DEGRADED_MIXED`, `INACTIVE_FALLBACK`, `INACTIVE_HIDDEN`, `UNKNOWN` | Distinguishes coherent `anim_level=3/4` fallback from broken `anim_level=1` mixed mode. |
| 9 | **Research Confidence** | How strong is our evidence for dimensions 1–8? | `VERIFIED`, `STRONG EVIDENCE`, `COMMUNITY REPORTED`, `INFERRED`, `HYPOTHESIS`, `UNKNOWN` | Prevents designing irreversible changes around inferred or community-reported claims. |

---

## 3. Worked Classification Matrix — Key `RMX3943` Capabilities

*(Stock / baseline `RMX3943_17.0.0.110(EX01)` state unless noted otherwise.)*

| Capability | Summary Status | 1. Declaration | 2. Implementation | 3. Consumer | 4. Runtime Init | 5. Rendering | 6. Hardware | 7. Performance | 8. Effective State | 9. Confidence |
|---|---|---|---|---|---|---|---|---|---|---|
| **`com.oplus.blur` (`BlurService` IPC)** | **`RESTRICTED`** | `app_v2.xml` `disable` (`memory="4,6,8"`) | `ON_DISK_NOT_INSTALLED` | `ACTIVE_CONSUMER` (`ServiceConnector`) | `BIND_FAILED` (absent from PMS) | `ZERO_RADIUS_MEASURED` | `UNKNOWN` (MT6835 not yet tested bound) | `UNKNOWN` | `INACTIVE_FALLBACK` | `VERIFIED` (1–5, 8) / `UNKNOWN` (6–7) |
| **SystemUI Gaussian Blur (`gauss_blur_disabled`)** | **`RESTRICTED`** | `DECLARED_PRESENT_NULL` (`_id=50`, `my_product`) | `INSTALLED_SYSTEM` | `ACTIVE_CONSUMER` (`OplusBlurStartable`, `NotificationMaterialColorExImpl`) | `SKIPPED_BY_GATE` | `NO_BACKEND_ATTACHED` (`BlurTypeNon`) | `UNKNOWN` | `UNKNOWN` | `INACTIVE_FALLBACK` | `VERIFIED` (1–5, 8) |
| **Framework Blur Gate (`OplusBlurViewUtils.isSupportBlur`)** | **`RESTRICTED`** | `ro.oplus.gaussianlevel=1` | `INSTALLED_SYSTEM` | `ACTIVE_CONSUMER` | `CACHED_STALE` / always `false` | `CLIENT_GATE_DENIED` | `UNKNOWN` | `UNKNOWN` | `INACTIVE_FALLBACK` | `VERIFIED` (1–5, 8) |
| **COUI Decorative Texture (Spotlight / Caustic)** | **`RESTRICTED`** (declaration absent) | `UNDECLARED` (`texture_effect.Enable`) | `INSTALLED_SYSTEM` (COUI reader present) | `ACTIVE_CONSUMER` (`COUIMaterialStateManager`, 5 APKs) | `SKIPPED_BY_GATE` (`default=false`) | `NO_BACKEND_ATTACHED` | `UNKNOWN` | `UNKNOWN` | `INACTIVE_FALLBACK` | `VERIFIED` (1–4, 8) |
| **COUI Base Material Blur (`anim_level=1` / `2`)** | **`PARTIAL`** | `system_material_blur_enable=1`, `coui_blur_enable=true` | `INSTALLED_SYSTEM` | `ACTIVE_CONSUMER` | `INITIALIZED` (`true` at ≤2) | `UNKNOWN` (lacks `BlurService` backdrop) | `UNKNOWN` | `REGRESSES_OPTIMIZATION` (loses ViewCache/UX boost at 1) | `ACTIVE_DEGRADED_MIXED` | `VERIFIED` (1–4) / `UNKNOWN` (5–7) |
| **Framework Activity/Window Transitions (`_low`)** | **`RESTRICTED`** | `ro.oplus.lightos=true`, `ro.oplus.animationlevel` unset | `INSTALLED_SYSTEM` (`_low` XMLs + full XMLs) | `ACTIVE_CONSUMER` (`OplusAnimationUtils`) | `INITIALIZED` (`platformLevel=1`) | `RENDERING_CONFIRMED` | `HARDWARE_CAPABLE` | `ACCEPTABLE` | `INACTIVE_FALLBACK` (uses `_low`) | `VERIFIED` |
| **Window Corner Radius (`0.0f`)** | **`RESTRICTED`** | `oplus.software.windowanimaiton.light` declared | `INSTALLED_SYSTEM` | `ACTIVE_CONSUMER` (`OplusWindowAnimationManager`) | `INITIALIZED` (`isLightOS=true`) | `RENDERING_CONFIRMED` (square `0.0f`) | `HARDWARE_CAPABLE` | `ACCEPTABLE` | `INACTIVE_FALLBACK` | `VERIFIED` |
| **Launcher `light_weight_os` Gates** | **`RESTRICTED`** | Declared in `my_stock` | `INSTALLED_SYSTEM` (`jj.gdd.gde`) | `ACTIVE_CONSUMER` | `INITIALIZED` (`true` all tiers) | `RENDERING_CONFIRMED` | `UNKNOWN` | `ACCEPTABLE` | `INACTIVE_FALLBACK` | `VERIFIED` |
| **Launcher Flagship Springs (`ta.gdx`) at `anim_level=1`** | **`PARTIAL`** | `persist.sys.oplus.anim_level=1` (override) | `INSTALLED_SYSTEM` | `ACTIVE_CONSUMER` (`CustomRectFSpringAnim`) | `INITIALIZED` (`ta.gdx`) | `RENDERING_CONFIRMED` | `HARDWARE_CAPABLE` | `COSTLY_TRADEOFF` | `ACTIVE_DEGRADED_MIXED` (with `_low` WM transitions) | `VERIFIED` (1–4) / `STRONG EVIDENCE` (8) |
| **QS Tile Deformation (`TileDeformOutlineProvider`)** | **`SUPPORTED`** | `qs_deform_enable` is a **dead decoy** | `INSTALLED_SYSTEM` | `ACTIVE_CONSUMER` (pure geometry) | `INITIALIZED` | `RENDERING_CONFIRMED` | `HARDWARE_CAPABLE` | `ACCEPTABLE` | `ACTIVE_COHERENT` | `VERIFIED` |
| **ComposeUni / Global UniRender** | **`RESTRICTED`** | `sys_global_uni_render_list.xml` absent | `INSTALLED_SYSTEM` (`GlobalUniRenderRUSHelper`) | `ACTIVE_CONSUMER` | `SKIPPED_BY_GATE` (`resetOldProp()`) | `NO_BACKEND_ATTACHED` | `UNKNOWN` | `UNKNOWN` | `INACTIVE_FALLBACK` | `VERIFIED` (1–4, 8) |
| **`sys.oplus.anim_level` / `blur.level` / `device_level`** | **`UNSUPPORTED`** (inert) | Present in `getprop` snapshot | N/A | `NO_CONSUMER_IN_SCOPE` | N/A | N/A | N/A | N/A | `INACTIVE_HIDDEN` | `VERIFIED` (within acquired scope) |

---

## 4. Safe Request & Graceful Degradation Policy

A future Blurnie engine should evaluate every requested capability through a **pre-flight gate**:

1. **Resolve dependencies bottom-up** (Dimensions 1 → 2 → 3 → 4 → 5 → 6 → 7).
2. **Never emit an upgrade request** whose mandatory dependency is `RESTRICTED`, `UNSUPPORTED`, or unverified `UNKNOWN` when failure produces a broken UI state (e.g., zero-alpha transparent surfaces without a live blur backdrop).
3. **Select the highest *coherent* fallback tier:**
   - **If `BlurService` is absent or fails to render (`ZERO_RADIUS_MEASURED`):** keep `MaterialColorManager` non-transparent or backed by `WallpaperBlurDrawable` (`anim_level=3/4` coherent baseline), and keep Launcher `OplusStaticBlurView` active.
   - **If `BlurService` is confirmed working (`RENDERING_CONFIRMED`) but `texture_effect.Enable` is absent:** allow base blur only; keep spotlight/caustic/stroke requests off.
   - **If `oplus.software.windowanimaiton.light` forces `0.0f` window corners:** suppress smooth-corner mismatches where window/app boundaries abut directly.
   - **If `ro.oplus.lightos=true` forces `_low` WM transitions:** avoid coupling ultra-underdamped Launcher close springs (`ta.gdx`, damping `0.84`) with 162–183 ms linear exits unless transition durations are harmonized first.
4. **Surface exact blockers to users** using the 9 dimensions — never report a generic "enabled/disabled" toggle when an underlying layer is `RESTRICTED` or `UNKNOWN`.
