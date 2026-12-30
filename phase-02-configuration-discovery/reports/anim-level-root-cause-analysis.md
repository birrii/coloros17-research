# Phase 02.1 — Root Cause Analysis of `persist.sys.oplus.anim_level=1` on `RMX3943` (ColorOS 17)

**Target Device:** `realme 14x 5G` (`RMX3943` / `RE6092` / `RMX3943EEA` / `GDPR_realme-Light`)  
**Firmware:** `RMX3943_17.0.0.110(EX01)` — ColorOS 17 (`V17.0.0`, Android 17 / API 37)  
**SoC / Display / RAM:** MediaTek Dimensity 6300 (`MT6835`), Mali-G57 MC2, `8GB` RAM (`nandswap=10`), `720×1604` IPS LCD  
**Comparison Baselines:** `PMX110` (`OPPO Find X10 Pro Max`, ColorOS 17 `17.0.0.109(CN01)`, full flagship), `CPH2767` (OxygenOS 16 `16.0.10.500`, full), `OPLUS_OSSI` (`RMX3941` `24700`, ColorOS 15 `V15.0.0`, LightOS)  
**Primary Sources:** Local `oplus_dump` (`167` files), runtime `prop.txt` (`3,485` lines), Phase 02 SQLite database (`coloros17.db`), external firmware dumps, and ColorOS 17 modding source code (`c17-statusbar`, `matte`, `TrueColorOS`, `NukeColoros`, `AnimLevel`, `What-Color-OS`).

---

## Executive Answer

**Why does `anim_level=1` feel broken on `RMX3943`, while `anim_level=3` and `anim_level=4` feel normal?**

Setting `persist.sys.oplus.anim_level=1` on `RMX3943` forces a **partial, uncoordinated tier promotion**: it flips only the subset of framework, SystemUI, and Launcher animation gates that poll `anim_level`, while **five independent LightOS kill-switch layers—and ColorOS 17's disabled `UniRender`/`ComposeUni` compositor pipeline—remain locked to a budget non-blur profile**.

Challenging Phase 02's initial hypothesis shows that the `LightOS XML + ScrimUtil` conflict is **necessary but not sufficient** to explain why `anim_level=1` feels broken across both visual surfaces and motion pacing. Three converging mechanisms create the broken state:

1. **Multi-Layer Blur & Asset Desync (`LightOS` XMLs + `ScrimUtil`):** `anim_level=1` requests flagship translucent glass layers, scrim alpha blending, and card/launcher transitions, while static read-only XMLs (`gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `disable_volume_blur`, `wallpaper_blur=0`, `com.android.launcher.OVERLAY_DISABLED`, `home_gesture_light_animation`, `oplus.software.windowanimaiton.light`), `sys.oplus.blur.level=3`, `ro.oplus.gaussianlevel=1`, and unset ColorOS 17 `Settings.System` keys suppress the underlying blur buffers and shader overlays.
2. **Missing Flagship Unified Compositor (`ComposeUni` OFF + Graphite OFF + Reduced BufferQueue):** ColorOS 17 flagship `PMX110` pairs `persist.sys.oplus.anim_level=1` with **`ro.oplus.sys.unirender.composeuni.enable=1`** and `debug.sf.disable_backpressure=0`. On `RMX3943`, **`persist.sys.unirender.composeuni.enable=false`**, `sys.unirender.composeuni.boot=0`, `sys.unirender.com.android.launcher.enable=0`, `debug.renderengine.graphite=false`, `ro.oplus.bufferqueue.count_minus1=1`, and `debug.sf.disable_backpressure=1`. Forcing Tier-1 spring choreography (`CustomRectFSpringAnim`) and live shader expectations onto the legacy GL `RenderEngine` without `ComposeUni` surface unification starves the frame pipeline on Mali-G57 MC2.
3. **ColorOS 17 Hybrid Half-Enabled Flags (`qs_deform_enable=true`, `G2` corners, `sys.oplus.anim_level=1` vs `persist=3`):** `RMX3943` already ships select ColorOS 17 UI deformation hooks (`com.android.systemui.qs_deform_enable=true`, `enable_soa_vfx_in_light_os=true`, `apply_light_os_qs_tile=false`, `ro.oplus.fusionlight=true`, `G2` conic icon curvature) balanced against `persist.sys.oplus.anim_level=3`. At `anim_level=3` (and conservatively at `anim_level=4`), every tier-thresholded subsystem converges onto the cohesive LightOS fallback path (`>= 3`). At `anim_level=1`, those subsystems split across incompatible assumptions.

---

## 1. Exact Semantic Meaning and Intended Behavior of `anim_level` (`1`–`4`)

OPlus uses an **inverted ordinal tier scale** where lower integers represent higher visual/animation capability. Evidence from three firmware baselines and three ColorOS modding codebases establishes the four tiers:

| Value | Tier Designation | Verified Firmware / Tooling Evidence | Intended Runtime Behavior |
| :---: | :--- | :--- | :--- |
| **`1`** | **Flagship / Full Tier** | • `PMX110` (C17 flagship): `persist.sys.oplus.anim_level=1` in [PMX110 build.prop](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/external_dumps/PMX110/my_product/build.prop)<br>• `CPH2767` (OOS 16 flagship): `persist.sys.oplus.anim_level=1`<br>• `AnimLevelManager.kt` (`1` = Flagship), `AodSettings.kt` (`1` = Flagship), `NukeColoros/Tweaks.kt` (`-1`/flagship preset) | Full interruptible spring physics (`CustomRectFSpringAnim`), multi-pass Gaussian/AGSL live blur (`BlurDrawable`), flagship app-open wallpaper/launcher scaling, glass scrims, and full transition choreography. |
| **`2`** | **Midrange / Balanced Tier** | • `AnimLevelManager.kt` (`2` = Balanced/Midrange)<br>• `AodSettings.kt` (`2` = Midrange)<br>• `NukeColoros/Tweaks.kt` (`offValueFor()` writes `2` as safe midrange reset because `setprop ''` is ignored by ColorOS SystemUI) | Intermediate transition curves and selective/reduced blur complexity; avoids flagship-only heavy multi-layer optical passes while keeping richer motion than LightOS. |
| **`3`** | **Low-End / Budget LightOS Tier** | • **`RMX3943` stock `prop.txt`:** `[persist.sys.oplus.anim_level]: [3]`<br>• Paired on `RMX3943` with `[sys.oplus.device_level]: [3]` and `[sys.oplus.blur.level]: [3]`<br>• `AnimLevelManager.kt` (`3` = Low-end), `NukeColoros/Tweaks.kt` fallback (`3`) | Designed LightOS budget profile: simplified window/launcher gesture curves (`home_gesture_light_animation`, `oplus.software.windowanimaiton.light`), solid/non-blur scrims (`NO_BLUR_*`), and suppressed high-cost overlay shaders. |
| **`4`** | **Ultra-Low / Strict LightOS Tier** | • **`OPLUS_OSSI` (`RMX3941` `24700`, ColorOS 15 LightOS):** `persist.sys.oplus.anim_level=4` explicitly defined in [oplus_ossi_dump my_product/build.prop](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/external_dumps/oplus_ossi_dump/my_product/build.prop#L176) (`ro.oplus.lightos=true`, `ro.oplus.fusionlight=false`) | Minimum / ultra-stripped animation tier for entry-level SoCs (e.g., Helio G85/MT6769I). In components that branch on `anim_level <= 1`, `== 2`, or `>= 3` (`isLowAnimLevel()`), `4` takes the same conservative LightOS non-blur/opaque branch as `3` (or strips even further), explaining why **`3` and `4` look similarly stable on `RMX3943`**. |

> [!NOTE]
> `persist.sys.oplus.anim_level` is **no longer the sole animation/material switch in ColorOS 17**. Verified ColorOS 17 SystemUI mods (`TrueColorOS`, `Matte`, `NukeColoros`) show ColorOS 17 reads `debug.systemui.gaussblur_level`, `debug.systemui.anim_level`, and `Settings.System` keys (`system_material_blur_enable`, `animationBlurrySwitch`, `system_material_stroke_enable`) alongside `app_feature` XMLs. Notice also in `NukeColoros/Tweaks.kt` that deleting or blanking `persist.sys.oplus.anim_level` is ignored by ColorOS SystemUI, requiring an explicit numeric write (`2` or `3`).

---

## 2. Components Reading or Reacting to `anim_level` and Companion Gates

| Component / Layer | Observed Consumers, Classes & Feature Keys | Provenance / Source |
| :--- | :--- | :--- |
| **`com.android.systemui` (`OplusSystemUI`)** | • Reads `persist.sys.oplus.anim_level` & `sys.oplus.anim_level` (`AnimLevelManager.kt`, `NukeColoros/Tweaks.kt`)<br>• `ScrimUtil.DEBUG_LEVEL` reads `debug.systemui.gaussblur_level` once at startup (`Matte.java`, `TrueColorOS`)<br>• Live Alert reads `debug.systemui.anim_level` (`TrueColorOS`)<br>• Material controller reads `Settings.System`: `system_material_blur_enable`, `animationBlurrySwitch`, `system_material_stroke_enable` (`TrueColorOS`)<br>• ColorOS 17 render stack: `ViewBlurProxy`, `PlatformBlurHelper` (`ensureBlurDrawable`), `NotificationPlatFormBlurParamsManager` (`updateMirrorScale`), `NotificationBlurMode`, `BlurDrawable`, `DrawableShader`, `OpticsEffect`, `GradientStrokeEffect`, `InnerShadowEffect`, `TileDeformOutlineProvider`, `QSPanelAnimatorManager`, `OplusNotificationTiltShiftBlurContainer` | [systemui.md](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/catalogues/systemui.md), [Matte.java](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/external_mods/matte/app/src/main/java/com/lazyneil/matte/Matte.java), [Tweaks.kt](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/external_mods/NukeColoros/app/src/main/java/com/aashu731/nukecoloros/Tweaks.kt) |
| **`com.android.launcher` / Quickstep** | • Reads `persist.sys.oplus.anim_level` (`AnimLevelManager.kt`, `Tweaks.kt`)<br>• Launcher spring & Quickstep pipeline (`What-Color-OS`): `CustomRectFSpringAnim#setAnimParamByType(AnimType, boolean)`, `initAllAnimations()`, `AbsAnimation.getScaledStiffness`, `LauncherContentAnimManager#getLauncherViewAnimParam(AnimType)`<br>• ColorOS 17 Launcher `17.3.12` post-effect drawable: `com.oplus.posteffect.drawable.b` (`RenderNode h`, `Path i`, `Paint M`/`f`, `CornerType.c` conic corners)<br>• XML overrides: `com.android.launcher.light_weight_os`, `com.android.launcher.OVERLAY_DISABLED`, `com.android.launcher.home_gesture_light_animation` | [launcher.md](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/catalogues/launcher.md), [AnimLevelManager.kt](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/source-acquisition/external_mods/AnimLevel/app/src/main/java/com/shaml/animlevel/AnimLevelManager.kt) |
| **WindowManager / Framework** | • `oplus.software.windowanimaiton.light` (exact XML spelling on `RMX3943`)<br>• `oplus.software.adaptive_smooth_animation`, `oplus.software.view.spring_over_scroller`, `oplus.software.support_blockable_animation`<br>• `persist.wm.debug.shell_transit=true`, `persist.wm.extensions.enabled=true` | `oplus_dump/my_product/etc/extension/com.oplus.oplus-feature.xml`, `prop.txt` |
| **SurfaceFlinger / RenderEngine / UniRender** | • `persist.sys.unirender.composeuni.enable=false`, `sys.unirender.composeuni.boot=0`, `sys.unirender.com.android.launcher.enable=0`, `persist.sys.oplus.unirender.upgrade_migrate_ver=V.R4T2.5173371-2a1e6b0-2a30d7c`<br>• `debug.renderengine.graphite=false`, `ro.surface_flinger.supports_background_blur=1`<br>• `ro.oplus.bufferqueue.count_minus1=1`, `debug.sf.disable_backpressure=1`, `debug.sf.latch_unsignaled=1`, `ro.oplus.gaussianlevel=1` | `prop.txt`, [system-properties.md](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/catalogues/system-properties.md) |
| **Wallpapers / Icons / Subsystems** | • `com.oplus.wallpapers.os_version_type=LIGHT_WEIGHT`, `wallpaper_blur=0`, `LIGHT_WEIGHT_OS_FUNC`<br>• `com.oplus.icons.icon_config` (`smooth_corner: 30`, `smooth_corner_g2: 53.57143`, `smooth_weight_g2: 3.0`)<br>• `ro.oplus.fusionlight=true`, `persist.sys.oplus.fusionlight=true` | [launcher.md](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/catalogues/launcher.md), [system-properties.md](file:///c:/Users/birrisme/Downloads/Compressed/magiskboot/coloros17-research/phase-02-configuration-discovery/catalogues/system-properties.md) |

---

## 3. The Five LightOS Kill-Switch Layers on `RMX3943`

Phase 02 initially framed five feature-gating layers focused on properties, XMLs, `ScrimUtil`, and graphics backend. Re-auditing `prop.txt` against `PMX110` refines the five-layer model to explicitly elevate **UniRender / `ComposeUni`** alongside the read-only LightOS switches:

### Layer 1: Immutable Build & Product Profile Props (`ro.*`)
* **Observed on `RMX3943`:** `ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.vendor.oplus.config.go=true`, `ro.oplus.image.my_stock.type=GDPR_realme-Light`, `ro.oplus.product.series=C_series`, `ro.oplus.ltw.ability_level=light`, `ro.oplus.gaussianlevel=1`, `ro.oplus.display.disable.volume_blur=1`.
* **Activation & Dependency:** Baked into read-only `build.prop` across partitions (`my_product` / `my_stock` / `vendor`). Cannot be toggled by `setprop` (`persist.sys.oplus.anim_level=1` leaves every `ro.*` gate active). Note `PMX110` has `ro.oplus.os_type=full`, `ro.oplus.ltw.ability_level=full`, and omits `ro.oplus.lightos`, `ro.vendor.oplus.config.go`, `ro.oplus.gaussianlevel`, and `disable.volume_blur`.
* **Effect:** Places framework policy helpers (`OplusLightOS` checks) permanently in low-tier mode regardless of runtime `anim_level`, and caps static Gaussian radius/stage count via `ro.oplus.gaussianlevel=1`.

### Layer 2: `my_product` Feature & Blur Kill-Switch XMLs
* **Observed on `RMX3943` (`oplus_dump/my_product/etc/extension/`):**
  * `com.oplus.app-features.xml`: `com.android.systemui.gauss_blur_disabled`, `com.android.systemui.pan_view_gauss_blur_disabled`, `com.android.systemui.light_os`, `com.android.systemui.kg_light_os_level` (`int:2`), `com.android.systemui.disable_clock_crop_mix_color` (`boolean:true`), `com.oplus.wallpapers.wallpaper_blur` (`int:0`), `com.oplus.wallpapers.LIGHT_WEIGHT_OS_FUNC`, `com.oplus.sys_opt.light_os_level` (`int:2`), `athena.kill.light.os`.
  * `feature_com.android.launcher.xml`: `com.android.launcher.home_gesture_light_animation`.
  * `feature_com.android.systemui.xml`: `com.android.systemui.disable_volume_blur`.
  * `com.oplus.oplus-feature.xml`: `oplus.software.windowanimaiton.light`.
* **Activation & Dependency:** Parsed at boot by `OplusFeatureConfigManager` / `AppFeature` providers. Completely independent of `persist.sys.oplus.anim_level` (none of these flags exist on `PMX110`).
* **Effect:** Explicitly strips blur from SystemUI, notification/QS panels, volume dialog, and wallpaper scaling; pins WindowManager to light window transitions and Launcher to simplified home gesture curves.

### Layer 3: `my_stock` Launcher, Wallpaper & Subsystem LightOS XMLs
* **Observed on `RMX3943` (`oplus_dump/my_stock/etc/extension/com.oplus.app-features.xml`):**
  * `com.android.launcher.light_weight_os`
  * `com.android.launcher.OVERLAY_DISABLED`
  * `com.oplus.wallpapers.os_version_type` (`String:LIGHT_WEIGHT` vs `FULL_WEIGHT` on `PMX110`)
  * `com.oplus.wallpapers.wallpaper_blur` (`int:0`)
  * `com.oplus.smartsidebar.light_os` (`int:2`), `com.oplus.floatassistant.light_weight_os`, `com.oplus.ridermode.light_os` (`int:4`).
* **Activation & Dependency:** Overrides or complements `my_product` extension XMLs inside `GDPR_realme-Light`.
* **Effect:** `com.android.launcher.OVERLAY_DISABLED` disables Launcher icon/widget/glass overlay shaders; `light_weight_os` strips Launcher's flagship card & folder blur hooks (`DEVICE_LEVEL_HIGH` and `support_spring_animation_app_start` are absent).

### Layer 4: Runtime Tier Props, `ScrimUtil`, & ColorOS 17 Material Settings
* **Observed on `RMX3943`:**
  * `persist.sys.oplus.anim_level=3` (yet **`sys.oplus.anim_level=1`** in `prop.txt` — see §6 Alternative Cause B!)
  * `sys.oplus.blur.level=3`, `sys.oplus.device_level=3`, `persist.sys.oplus.platformlevel=c:2,g:2`
  * `debug.systemui.gaussblur_level` unset, `debug.systemui.anim_level` unset
  * `Settings.System` keys (`system_material_blur_enable`, `animationBlurrySwitch`, `system_material_stroke_enable`) absent/unwritten in `prop` layer.
* **Activation & Dependency:** Read at SystemUI / Launcher startup or settings observer updates (`ScrimUtil.DEBUG_LEVEL` is cached **once at SystemUI process boot** per `Matte.java`).
* **Effect:** `sys.oplus.blur.level=3` instructs blur/scrim paths to take non-card-blur solid fills (`NO_BLUR_*`), matching `anim_level=3`. Writing `persist.sys.oplus.anim_level=1` alone leaves `sys.oplus.blur.level=3`, `device_level=3`, and `gaussblur_level` untouched.

### Layer 5: Graphics Pipeline & `UniRender` / `ComposeUni` Gating *(Critical Phase 02.1 Finding)*
* **Observed on `RMX3943` (`prop.txt`):**
  * `persist.sys.unirender.composeuni.enable=false`
  * `sys.unirender.composeuni.boot=0`
  * `sys.unirender.com.android.launcher.enable=0`
  * `debug.renderengine.graphite=false`
  * `ro.oplus.bufferqueue.count_minus1=1`
  * `debug.sf.disable_backpressure=1`
* **Contrast with Flagship `PMX110`:**
  * `PMX110` sets **`ro.oplus.sys.unirender.composeuni.enable=1`** and **`debug.sf.disable_backpressure=0`**.
* **Effect:** Flagship ColorOS 17 motion (`anim_level=1`) relies on OPlus's `ComposeUni` (`UniRender`) pipeline to unify app/launcher RenderNode composition, offscreen backdrop capture, and Skia/Vulkan rendering without BufferQueue stalls. Keeping `ComposeUni=false` and `Graphite=false` while enabling `anim_level=1` forces heavyweight animations over the legacy GL RenderEngine with tightened buffer depth (`count_minus1=1`) and `disable_backpressure=1`.

---

## 4. `ScrimUtil` & ColorOS 17 Material Pipeline Interaction

Verified source contracts across `matte/Matte.java`, `TrueColorOS/AodSettings.kt`, `NukeColoros/Tweaks.kt`, and `c17-statusbar` clarify how ColorOS 17 builds Control Center, Notification Shade, and QS visual surfaces:

1. **`ScrimUtil` (`debug.systemui.gaussblur_level` & Blur Level Matrix):**
   * Documented directly from `Matte.java` (tested on ColorOS `17.0.0.102`): `ScrimUtil.DEBUG_LEVEL` reads `debug.systemui.gaussblur_level` **once at SystemUI startup**.
   * Levels `-1`..`2` execute ColorOS 17's **stock glass / blur** rendering path (`-1` = default unforced, `1` = Control Center live glass blur per `TrueColorOS` & `NukeColoros`).
   * Levels `3`, `4`, and `5` explicitly **skip notification/QS card blur** and fall back to solid fills (`3` = Dark solid, `4` = Grey solid, `5` = Light solid). Level `6` breaks the shade entirely.
   * Crucially, `RMX3943` runs with `sys.oplus.blur.level=3` and `gauss_blur_disabled` / `pan_view_gauss_blur_disabled`. Even though `ro.surface_flinger.supports_background_blur=1`, `sys.oplus.support_blur=1`, and `sys.oplus.live_blur=1` exist on the platform, SystemUI's blur feature gate and blur level `3` steer `NotificationBlurMode` toward `NO_BLUR_LIGHT` / `NO_BLUR_DARK` rather than `SHADE_LIGHT` / `SHADE_DARK` / `WALLPAPER_A`.
2. **AGSL `BlurDrawable` & `PlatformBlurHelper`:**
   * In ColorOS 17 (`c17-statusbar`), live acrylic panels use `ViewBlurProxy` -> `PlatformBlurHelper.ensureBlurDrawable` -> `com.oplus.posteffect.BlurDrawable` + `BlurDrawableShaderBaseStringKt.buildShaderString` (`OpticsEffect`, `GradientStrokeEffect`, `InnerShadowEffect`).
   * During panel/notification motion, `NotificationPlatFormBlurParamsManager.updateMirrorScale` dynamically drives mirror scale (`0.94f`).
   * If `anim_level=1` pushes `ScrimUtil`, `OplusQSRootViewComponent`, or Launcher/SystemUI containers onto translucent glass/mirror-scale paths while `gauss_blur_disabled` / `OVERLAY_DISABLED` / `ro.oplus.gaussianlevel=1` prevents `PlatformBlurHelper` or `BlurDrawable` from binding a live blurred backdrop (or disables the AGSL shader pass), the container blends raw scrim alpha over unblurred wallpaper/panels or mismatches QS `TileDeformOutlineProvider` stroke/corner updates.
3. **`RMX3943`'s Hybrid ColorOS 17 Flag Set (`qs_deform_enable=true`):**
   * Uniquely, `RMX3943` disables blur (`gauss_blur_disabled`) and LightOS QS tile theming (`apply_light_os_qs_tile=false`), yet explicitly sets **`com.android.systemui.qs_deform_enable=true`** and **`com.android.systemui.enable_soa_vfx_in_light_os=true`**, alongside **`ro.oplus.fusionlight=true`** and ColorOS 17 **`G2` conic corners** (`smooth_corner_g2=53.57143`, `smooth_weight_g2=3.0`).
   * Therefore, `RMX3943` already executes ColorOS 17's `TileDeformOutlineProvider` / `CornerOutlineProvider` morphing code inside `OplusSystemUI` — tuned for `anim_level=3` solid-fill QS cards. Promoting `anim_level` to `1` alters timing/radius/scrim expectations around an already hybrid QS/SystemUI layout.

---

## 5. Traced Execution Paths: `anim_level=1` vs `anim_level=3` and `anim_level=4`

```mermaid
flowchart TD
    P["Boot & Prop State on RMX3943<br/>ro.oplus.lightos=true | os_type=light_low<br/>composeuni=false | graphite=false | gauss_blur_disabled"] --> B{"persist.sys.oplus.anim_level"}

    B -->|"3 (Stock) or 4 (Strict LightOS)"| L34["Tier >= 3 Branch Selected<br/>Lightweight curves + opaque/solid cards"]
    L34 --> S34["SystemUI: sys.oplus.blur.level=3 + NO_BLUR_*<br/>Matches gauss_blur_disabled & no material_blur"]
    L34 --> LA34["Launcher: light_weight_os + home_gesture_light_animation<br/>Matches OVERLAY_DISABLED & windowanimaiton.light"]
    L34 --> G34["Compositor: Non-UniRender GL path stays within<br/>Mali-G57 MC2 + bufferqueue=count_minus1 budget"]
    S34 & LA34 & G34 --> R34["Cohesive Result: Visually consistent,<br/>predictable LightOS transitions"]

    B -->|"1 (Forced Flagship Tier)"| L1["Tier 1 Branch Selected (Partial!)<br/>Only anim_level-gated branches promote"]
    L1 --> S1["SystemUI Split: Tier-1 scrim/layout alpha & motion<br/>vs gauss_blur_disabled + blur.level=3 + unset material keys"]
    L1 --> LA1["Launcher Split: Requests Tier-1 spring/scale handoff<br/>while light_weight_os, OVERLAY_DISABLED,<br/>home_gesture_light_animation & windowanimaiton.light hold"]
    L1 --> G1["Compositor Split: Tier-1 choreography over<br/>composeuni=false + graphite=false + count_minus1=1<br/>+ disable_backpressure=1 on Mali-G57 MC2"]
    S1 & LA1 & G1 --> R1["Broken / Inconsistent Result:<br/>Mismatched curves, scrim/blur desync & frame pacing jitter"]
```

### Side-by-Side Subsystem Trace

| Execution Stage | `anim_level=1` on `RMX3943` (Conflicting Split State) | `anim_level=3` on `RMX3943` (Stock Cohesive State) | `anim_level=4` on `RMX3943` (Strict Cohesive State) |
| :--- | :--- | :--- | :--- |
| **1. Property Evaluation** | `persist.sys.oplus.anim_level=1` triggers Tier-1 checks, contradicting `sys.oplus.device_level=3`, `sys.oplus.blur.level=3`, `ro.oplus.gaussianlevel=1`, and `ro.oplus.lightos=true`. | `persist=3`, `device_level=3`, `blur.level=3`, `ro.oplus.lightos=true` are **mutually consistent**. *(Note: `prop.txt` shows `sys.oplus.anim_level=1` already anomalously present at runtime.)* | `4 >= 3` satisfies all low-tier thresholds (`>= 3`) identically or more conservatively (verified as stock on `OPLUS_OSSI` `RMX3941`). |
| **2. Launcher / App Launch & Home Gesture** | Launcher branches gated only on `anim_level <= 1` prepare flagship `CustomRectFSpringAnim` parameters, while `home_gesture_light_animation`, `light_weight_os`, `OVERLAY_DISABLED`, `wallpaper_blur=0`, and WM `oplus.software.windowanimaiton.light` clamp gesture/window/wallpaper curves to LightOS. | Launcher, Wallpaper, and WindowManager all execute LightOS gesture & window curves together without expecting overlay shaders or spring backdrop blur. | Launcher & WM remain locked on the LightOS gesture/window curves with no shader/overlay expectations. |
| **3. Control Center & Notification Shade** | `anim_level=1` raises glass/transparency & panel choreography expectations, while `gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `blur.level=3`, `ro.oplus.gaussianlevel=1`, and unset `system_material_blur_enable` block live Gaussian blur output. Meanwhile `qs_deform_enable=true` keeps C17 tile deformation active. | Solid/opaque `NO_BLUR_*` cards and non-blur panel scrims align with `blur.level=3`, `gauss_blur_disabled`, and `qs_deform_enable=true` (`apply_light_os_qs_tile=false`). | Same non-blur solid-fill shade & panel expectations; zero conflict with `gauss_blur_disabled`. |
| **4. Surface Composition (`RenderEngine` / `UniRender`)** | High-complexity motion and shader/layer expectations hit **`persist.sys.unirender.composeuni.enable=false`**, `sys.unirender.com.android.launcher.enable=0`, `debug.renderengine.graphite=false`, `ro.oplus.bufferqueue.count_minus1=1`, and `debug.sf.disable_backpressure=1` on `MT6835` Mali-G57 MC2. | Reduced layer count, no live multi-pass blur composition, and LightOS duration curves fit cleanly inside Mali-G57 MC2 + non-UniRender GL `RenderEngine` frame budgets. | Minimal composition overhead; stays safely inside `MT6835` GPU & BufferQueue limits. |

---

## 6. Challenging Phase 02: Alternative & Complementary Root Causes

Relying solely on *"LightOS XMLs + `ScrimUtil` kill-switches"* leaves out **three verifiable hardware/runtime mechanisms** uncovered in `RMX3943` `prop.txt` and `PMX110` comparisons:

### Alternative Cause A — `ComposeUni` (`UniRender`) Disabled + Legacy GL `RenderEngine` + `BufferQueue` Compression *(Strong Evidence / Major Contributor)*
* **Evidence:** `PMX110` explicitly enables `ro.oplus.sys.unirender.composeuni.enable=1` (`PMX110/my_product/build.prop`). `RMX3943` explicitly sets `persist.sys.unirender.composeuni.enable=false`, `sys.unirender.composeuni.boot=0`, `sys.unirender.com.android.launcher.enable=0`, `debug.renderengine.graphite=false`, `ro.oplus.bufferqueue.count_minus1=1`, and `debug.sf.disable_backpressure=1`.
* **Why it matters independently of `ScrimUtil`:** Even if blur XMLs were completely removed, ColorOS 17's flagship `anim_level=1` Launcher-to-App `CustomRectFSpringAnim` transitions and real-time `RenderNode` effects (`com.oplus.posteffect.drawable.b`, `PlatformBlurHelper` mirror scaling) assume unified launcher/system composition (`ComposeUni`) and Skia/Vulkan Graphite-class headroom. Running Tier-1 animations when `ComposeUni=0` and BufferQueue depth is reduced (`count_minus1=1`) with backpressure disabled (`disable_backpressure=1`) directly explains **motion choppiness, skipped frames, and gesture interruption stutter** even where no blur is drawn.

### Alternative Cause B — Stock `sys.oplus.anim_level=1` vs `persist.sys.oplus.anim_level=3` Runtime Split *(Confirmed Anomaly in `prop.txt`)*
* **Evidence:** `RMX3943`'s own `prop.txt` already contains `[persist.sys.oplus.anim_level]: [3]` alongside **`[sys.oplus.anim_level]: [1]`** and `[sys.oplus.high_end_device]: [true]` vs `[sys.oplus.device_level]: [3]`.
* **Implication:** Components do **not** read a single uniform property. Those reading `sys.oplus.anim_level` or `sys.oplus.high_end_device` (`true` on 8GB RAM!) already lean toward higher-tier branches at stock, balanced only because `persist.sys.oplus.anim_level=3` and `LightOS` XMLs pin the rest of the pipeline down. Flipping `persist.sys.oplus.anim_level` to `1` pushes the `persist`-reading components across the threshold too, breaking the stock equilibrium—and if toggled without restarting `com.android.systemui` / `com.android.launcher` (or without explicit `offValueFor()` writes as documented in `NukeColoros/Tweaks.kt`), cached boot-time fields (`ScrimUtil.DEBUG_LEVEL`, static tier checks) remain stale relative to live property listeners.

### Alternative Cause C — Display Hardware & GPU Fill-Rate Ceilings (`MT6835` Mali-G57 MC2 + `ro.oplus.platformlevel=c:2,g:2`)
* **Evidence:** `RMX3943` uses `MT6835` (Dimensity 6300 / Mali-G57 MC2), `persist.sys.oplus.platformlevel=c:2,g:2`, `sys.oplus.hmbird.manager.enable=0` (Hummingbird BPF scheduler off at runtime), and `ro.vendor.oplus.display.forbid.refresh.change=1`.
* **Implication:** Even if every LightOS XML gate were unlocked cleanly (as `Blurnie` attempts via bind-mounts + `ro.oplus.gaussianlevel=3`), Mali-G57 MC2 fill-rate + disabled `hmbird` + disabled `ComposeUni` creates a real GPU/frame-time bottleneck for concurrent multi-pass AGSL shaders, unlike static XML conflicts.

---

## 7. Hypotheses for Specific Visual Anomalies *(Unverified at Runtime)*

> [!WARNING]
> The following six visual behaviors are **technical hypotheses** derived from static XML, property, and source-contract analysis—**not confirmed runtime observations** on `RMX3943`, as no live device profiling or `RMX3943` APK bytecode decompilation was performed.

1. **Broken App-Launch / Gesture-Home Transitions:** Launcher reads `anim_level=1` to engage flagship spring handoff behavior (`CustomRectFSpringAnim`), while `home_gesture_light_animation`, `OVERLAY_DISABLED`, and WindowManager's `oplus.software.windowanimaiton.light` clamp the window animation curve or omit launch blur (`wallpaper_blur=0`), causing an abrupt pop/snap between the closing app surface and the home screen.
2. **Abrupt Interpolation & Interruptible Gesture Stutter:** Without `ComposeUni` (`sys.unirender.com.android.launcher.enable=0`), with `debug.renderengine.graphite=false`, `ro.oplus.bufferqueue.count_minus1=1`, and `debug.sf.disable_backpressure=1`, rapid mid-gesture reversals (`CustomRectFSpringAnim` spring re-targeting) can drop below refresh cadence or latch unsignaled frames (`debug.sf.latch_unsignaled=1`), producing jerky velocity changes instead of smooth spring damping.
3. **Scrim Inconsistencies & Low-Contrast / Washed-Out Panels:** SystemUI paths expecting Tier-1 frosted glass apply translucent scrim alphas (intended to sit atop blurred content), but `gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, and `sys.oplus.blur.level=3` (`NO_BLUR_*` / solid `ScrimUtil` fallback) either omit the blur layer underneath or conflict between `NotificationBlurMode` states, leaving overly transparent, flat-grey, or mismatched shade/tile contrast.
4. **Missing or Partially Stripped Blur (Control Center, Shade, Volume, Launcher):** Even under `anim_level=1`, live blur fails to appear cleanly because `ro.oplus.display.disable.volume_blur=1`, `disable_volume_blur`, `gauss_blur_disabled`, `ro.oplus.gaussianlevel=1`, and unset `system_material_blur_enable` / `animationBlurrySwitch` keep shader blur disabled or clamped at minimum level `1`.
5. **Corner Rounding & QS Deformation Mismatches:** `RMX3943` enables ColorOS 17 `qs_deform_enable=true` (`TileDeformOutlineProvider` + `G2` `CornerOutlineProvider`) while disabling `apply_light_os_qs_tile` and `OVERLAY_DISABLED`. Under `anim_level=1`, animated corner/radius transitions (`TileFixedRadiusShareTransitionProperty`, `smooth_corner_g2`) may expand or morph without their matching Tier-1 `BlurDrawable` / `GradientStrokeEffect` border or clip cleanly against unblurred card bounds.
6. **Mismatched Animation Timing Across Subsystems:** When `persist.sys.oplus.anim_level=1` alters SystemUI/Launcher interpolator durations or stiffness scales (`AbsAnimation.getScaledStiffness`) while `oplus.software.windowanimaiton.light` and `ro.oplus.lightos=true` preserve LightOS duration tables elsewhere, status-bar/panel elements, lockscreen tilt-shift (`kg_light_os_level=2`), and app windows finish at visibly staggered timestamps.

---

## 8. Origin Attribution: `RMX3943`-Specific vs LightOS Inherited vs ColorOS 17 Architecture

| Factor | Classification | Evidence Basis |
| :--- | :--- | :--- |
| **`ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.vendor.oplus.config.go=true`, `gauss_blur_disabled`, `light_weight_os`, `OVERLAY_DISABLED`, `home_gesture_light_animation`, `oplus.software.windowanimaiton.light`** | **Inherited LightOS Configuration** | Confirmed across both `RMX3943` (C17 `GDPR_realme-Light`) and `OPLUS_OSSI` `RMX3941` (C15 `export_realme-Light`); absent on flagship `PMX110` & `CPH2767`. |
| **AGSL `BlurDrawable` / `OpticsEffect` / `GradientStrokeEffect`, `ScrimUtil.DEBUG_LEVEL` (`debug.systemui.gaussblur_level`), `system_material_blur_enable`, `TileDeformOutlineProvider`, `G2` conic corners, `ComposeUni` (`ro.oplus.sys.unirender.composeuni.enable`)** | **ColorOS 17 Architectural Evolution** | Confirmed across `c17-statusbar`, `matte`, `TrueColorOS`, `What-Color-OS`, and `PMX110` (`anim_level=1` alone is no longer the unified gate it was in pre-C15/pre-LightOS builds). |
| **Exact hybrid combination: `persist=3` + `sys.oplus.anim_level=1` + `sys.oplus.high_end_device=true` + `qs_deform_enable=true` + `enable_soa_vfx_in_light_os=true` + `ro.oplus.fusionlight=true` + `composeuni=false` + `MT6835` Mali-G57 MC2 + `bufferqueue.count_minus1=1`** | **`RMX3943`-Specific Integration Profile** | Directly observed in `RMX3943` `oplus_dump` + `prop.txt`. Unlike pure C15 LightOS (`RMX3941` had `fusionlight=false` and `anim_level=4`), `RMX3943` layers selective ColorOS 17 motion/deform hooks atop an `anim_level=3` LightOS + non-UniRender MT6835 base. |

---

## 9. Evidence Verification Ledger

| Finding | Evidence Class | Exact Basis |
| :--- | :---: | :--- |
| `persist.sys.oplus.anim_level` scale (`1` flagship on `PMX110`/`CPH2767`, `3` stock on `RMX3943`, `4` stock on `OPLUS_OSSI` `RMX3941`, `1..3` meaning in `AnimLevelManager`/`AodSettings`/`NukeColoros`) | **CONFIRMED** | Directly observed in `PMX110`, `CPH2767`, `oplus_ossi_dump`, `RMX3943` `prop.txt`, `AnimLevelManager.kt`, `AodSettings.kt`, `Tweaks.kt`. |
| Presence of LightOS XML kill-switches (`gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `disable_volume_blur`, `light_os`, `OVERLAY_DISABLED`, `home_gesture_light_animation`, `oplus.software.windowanimaiton.light`) + `RMX3943` hybrid flags (`qs_deform_enable=true`, `ro.oplus.fusionlight=true`, `G2` icons) | **CONFIRMED** | Directly observed in `RMX3943` `oplus_dump/my_product/etc/extension/*.xml` and `my_stock/etc/extension/com.oplus.app-features.xml`. |
| Split runtime props on `RMX3943` (`persist.sys.oplus.anim_level=3` vs `sys.oplus.anim_level=1`; `sys.oplus.high_end_device=true` vs `sys.oplus.device_level=3`; `composeuni=false`, `graphite=false`, `count_minus1=1`, `disable_backpressure=1` vs `PMX110` `composeuni.enable=1`) | **CONFIRMED** | Directly observed in `RMX3943` `prop.txt` vs `PMX110/my_product/build.prop`. |
| ColorOS 17 SystemUI/Launcher contracts (`ScrimUtil.DEBUG_LEVEL`, `BlurDrawable` AGSL shaders, `TileDeformOutlineProvider`, `CustomRectFSpringAnim`, `NotificationBlurMode`, `Settings.System` material keys) | **CONFIRMED** | Directly observed in decompiled hook targets & source in `c17-statusbar`, `matte/Matte.java`, `TrueColorOS`, `What-Color-OS`. |
| Exact execution conflict between `anim_level=1` callers and unflipped LightOS XMLs + non-UniRender compositor causing broken visuals while `3`/`4` stay aligned | **STRONG INFERENCE** | Supported by cross-firmware comparison (`RMX3943` vs `PMX110` vs `OPLUS_OSSI`), `NukeColoros`/`Matte`/`Blurnie` multi-gate requirements, and ColorOS 17 architecture. |
| Exact `if/else` bytecode checks inside `RMX3943`'s `OplusSystemUI.apk` & `Launcher.apk` and specific visual glitch symptoms (`anim_level=1` scrim contrast, corner clip, timing skew) | **UNVERIFIED HYPOTHESIS** | Requires future Phase 03 static bytecode inspection (`OplusSystemUI.apk`, `Launcher.apk`, `framework.jar`, RRO APKs) and runtime trace capture on `RMX3943` (not yet executed). |
