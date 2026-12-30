# Workstream 3.4 — Material, Graphics, Shader & Native Pipeline Static Analysis

**Target Device:** realme 14x 5G (`RMX3943` / `RE6092`, `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 / API 37)
**Workstream Scope:** `BlurService.apk`, `VariUIEngine.apk`, `UXDesign.apk`, `ColorfulEngine.apk`, `oplus-framework.jar` (`OplusMaterialUtil`), `SystemUI.apk` (`com.oplus.posteffect.*`, `com.oplusos.systemui.common.blurability.*`, `COUIMaterialStateManager`), and `dump/native/`
**Verification Status:** Complete (`jadx` + ELF xref & `llvm-objdump` analysis)

---

## 1. Inspected APKs & Checksums

| Artifact | SHA-256 | Decompiled Dir | Files |
|---|---|---|---|
| `dump/system_ext__BlurService.apk` | `8755ed25146676a3aab506124bcfe66644afa2799c245976857c0e7b7d43c126` | `decompiled/8755ed251466__BlurService` | 213 |
| `dump/com.oplus.uiengine__my_stock__VariUIEngine.apk` | `bbd4b79ef48a3fc22dc3b18497144f2dc7a1b7fc09aa89b11ffaa1782a946132` | `decompiled/bbd4b79ef48a__VariUIEngine` | 4,696 |
| `dump/com.oplus.uxdesign__system_ext__UXDesign.apk` | `4cc58c908f2081fa148136d8446a7b7319bdac2f36123799df6cad5610b5d1b3` | `decompiled/4cc58c908f20__UXDesign` | 5,312 |
| `dump/com.heytap.colorfulengine__my_stock__ColorfulEngine.apk` | `2f7f96a1619f663bb17913f812dec22cd50570a98059da16b6f9c5245fc6bb73` | `decompiled/2f7f96a1619f__ColorfulEngine` | 7,013 |

*(See [surfaceflinger-and-renderengine.md](../native-analysis/surfaceflinger-and-renderengine.md) for full native SHA-256 hashes.)*

---

## 2. Four Rendering Paths for Blur & Material Effects

Static reverse engineering across `framework.jar`, `oplus-framework.jar`, `SystemUI.apk`, `BlurService.apk`, `OplusLauncher.apk`, `UXDesign.apk`, and `dump/native/` reveals **four distinct blur/material rendering paths** on RMX3943:

### 2.1 Path A: HWUI View Backdrop `RenderEffect` (`RenderNode.setBackgroundRenderEffect`)
- **Java API:** `OplusViewBackgroundRenderEffect.setBackgroundRenderEffect(RenderEffect, View)` -> `RenderNode.setBackgroundRenderEffect(RenderEffect)` -> `RenderNode.nSetBackdropRenderEffect` / `OplusBaseRenderNode.nSetBackdropRenderEffectWithMode`.
- **Material consumers:**
  - `COUIMaterialStateManager` (`SystemUI`, `UXDesign`, `ColorfulEngine`): `isLowAnimationLevel()` requires `1 <= sCurrentAnimLevel < 3` (true at levels **`1` and `2`**; disabled at **`3` and `4`**).
  - `COUIMaterialEffect.setBackgroundRenderEffect()`, `COUIMaterialBlurEffect`, `AppBarBlurHelper`, `ProgressiveBlurOverlay` (`SystemUI`), `OplusNotificationTiltShiftBlurContainer` (`SystemUI`), `PopupScrimView` / `WorkSpaceScrimView` / `AllAppsBlurUtils` / `OplusLauncherAllAppsContainerView` (`OplusLauncher`).
  - **RMX3943 conflict:** Switching `persist.sys.oplus.anim_level` from `3`/`4` to `1` unlocks `RenderNode.setBackgroundRenderEffect` AND unlocks `COUIMaterialStateManager`'s animation-level gate (`1 <= 1 < 3`). However, `COUIMaterialStateManager` still requires `system_material_blur_enable == 1`, `system_material_stroke_enable == 1`, `coui_blur_enable == true`, `!is_immersive_theme`, and AppFeature `com.oplus.appcompat.texture_effect.Enable`. Meanwhile callers in `OplusLauncher` (`PopupScrimView`) call `OplusViewBackgroundRenderEffect.setBackgroundRenderEffect` **without** `COUIMaterialStateManager` checks — directly triggering HWUI runtime backdrop shaders + 80 px mirror blur at `anim_level = 1`!

### 2.2 Path B: Offscreen IPC `BlurService` + AGSL `RuntimeShader` (`PlatformBlurHelper` / `ContinuousBlurDrawable` / `librenderkit.so`)
- **IPC target:** `BlurDrawableManager` binds `com.oplus.blur` / `com.oplus.BlurService` (`system_ext__BlurService.apk`), implemented by `c.v` (`BlurServiceImpl`) and `c.d0` (`WindowBlurSessionImpl`).
- **How it works:**
  1. `BlurService` uses `ScreenCapture` (`CaptureLayerUtils`) to capture the SurfaceControl layer hierarchy (`persist.sys.oplus.blur.async_capture=true`, `ro.oplus.sf.blurshot_double_buffer=true`, `max_active_windows=4`, `max_captures_per_vsync=1`).
  2. `org.vfx.renderkit.RenderEngine` (`librenderkit.so`, `BlurService.apk!/lib/arm64-v8a/librenderkit.so`) runs GLES2/EGL Kawase/Fast 1/16 downsampled blur (`BufferBlur_*` at `0.25f` scale, `OneSixteenthKawaseBlurFilter`, `FastBlurFilter`, `BlurParam` float[30] with `BgBlend`/`FgBlend`) into a `HardwareBuffer` / `SharedTexture` returned to SystemUI or Launcher.
  3. On the client side (`SystemUI`'s `com.oplus.posteffect.drawable.ContinuousBlurDrawable` / `PlatformBlurHelper` / `MultiPlatformBlurHelper`), `DrawableShader` composites the blurred `HardwareBuffer` through runtime AGSL shaders:
     - `GradientStrokeEffect` (`u_edgeArray[16]`, order `200`, `blendEdge`)
     - `InnerShadowEffect` (`u_shadowArray[16]`, order `300`, `blendShadowColor` with `RBox`/`sdBezierDistance`/`smoothSDF_D`)
     - `OpticsEffect` (`u_opticsArray[12]`, order `400`, `blendOptics` highlight refraction/luminance falloff)
- **Key finding:** **`BlurService` itself has ZERO `anim_level` or `ro.oplus.gaussianlevel` checks.** Its use is controlled on the client side (`ViewBlurProxy`, `ScrimUtil`, `OplusBlurProperties`).

### 2.3 Path C: SurfaceFlinger Compositor Blur (`OplusBlurManager` / `SurfaceControl.Transaction.setBackgroundBlurRadius` / `librenderengineextimpl.so`)
- Used by `BlurTypeMotion` in `ViewBlurProxy`, `OplusQSTransitionAnimatorController`, `OplusDepthController`, `CapsuleAnimationHelper`, `TransientTaskbarBlurBackgroundView`, `FlexibleTaskIndicatorWindowManager`.
- Natively executed inside `surfaceflinger` / `librenderengineextimpl.so` via `BlurGenerator` (`quarterKawaseBlur`, `oneEighthKawaseBlur`, `oneSixteenthKawaseBlur`), `AcrylicFilter`, and `MaterialFilter` when `ro.surface_flinger.supports_background_blur` is `1` (true on RMX3943).
- Has **no** native `anim_level` check; client wrappers (`ScrimUtil`, `OplusBlurProperties`, `OplusBlurViewUtils`) decide whether to attach blur radii (`0` vs non-zero).

### 2.4 Path D: OPlus Hardware View Material Nodes (`OplusMaterialUtil` -> `RenderNode.setOplusMaterial*`)
- Used by `UXDesign`, `ColorfulEngine`, `COUIButton`, `COUIMaterialStrokeEffect`, `ToolbarMaterialEffectDelegate`.
- Calls `RenderNode.setOplusMaterialBaseParams`, `setOplusMaterialCornerParams` (`4` or `0`, radius, weight), `setOplusMaterialEdgeParams`, `setOplusMaterialShadowParams`, and `setOplusMaterialMetaBallParams` / `setMetaBallChain`.
- In `UXDesign` (`r4/a.java`, `m5/h.java`, `COUIMaterialStateManager.java`), `r0.java` defines the authoritative internal tier naming:
  - `1` = `ANIMATION_LEVEL_A_PLUS`
  - `2` = `ANIMATION_LEVEL_A`
  - `3` = `ANIMATION_LEVEL_B_PLUS`
  - `4` = `ANIMATION_LEVEL_B`
  And `r0.h(Context)` checks `AppFeature("com.oplus.blur.support_upgrade_anim_material_blur", false) || (anim_level in {1, 2})`.
  Meanwhile `a9/p.java` (`MaterialBlurFragment`) and `c9/a.java` read/write `Settings.System` keys `system_material_blur_enable`, `system_material_stroke_enable`, `animationBlurrySwitch`, and `system_material_blur_changed_by_user` (checked against `getprop`/settings snapshot in WS 3.5).

---

## 3. Native Backend & Property Checks Summary
1. **`debug.renderengine.graphite` (`REFUTED` as backend switch):** Literal `debug.renderengine.graphite` does not exist in `surfaceflinger` or `libhwui.so`. `surfaceflinger` checks `vendor.debug.sf.renderengine.backend`, `persist.renderengine.graphite`, and `debug.renderengine.graphite_{preview,preview2,desktop}_optin`.
2. **`VariUIEngine`:** Contains independent GL/UI engine views (`EngineView`, `BackdropBlurView` stub, Lottie `GradientStroke` parser); does not read `persist.sys.oplus.anim_level` or `ro.oplus.gaussianlevel`.
3. **`ColorfulEngine` & `UXDesign`:** Embed the same COUI effect/material library (`COUIMaterialStateManager`, `COUIMaterialStrokeEffect`, `COUIMaterialBlurEffect`) gating effect activation on `persist.sys.oplus.anim_level in {1, 2}`, `system_material_blur_enable`, `system_material_stroke_enable`, and `com.oplus.appcompat.texture_effect.Enable`.
