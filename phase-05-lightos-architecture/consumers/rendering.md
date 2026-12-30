# Consumers — Rendering & Native Graphics Pipeline

> **Scope & Provenance:** Read-only Phase 05.1 synthesis of Phase 03 (`ws3.4-material-graphics.md`, `native-analysis/surfaceflinger-and-renderengine.md`, `ws3.3-framework.md` §3.1) and Phase 04 (`findings.md`, `evidence-log.md`). Raw binaries/APKs are not checked into this repo.

## 1. The Four Rendering Paths for Blur & Material Effects

> **Core Native Finding (`VERIFIED`):** Full ASCII string and ELF xref scans of `surfaceflinger`, `libhwui.so`, `liboplushwui_jni.so`, `librenderengineextimpl.so`, `libhwuiextimpl.so`, `libgaussgraphic.so`, `liboplusFssEffects.so`, and `BlurService.apk!/lib/arm64-v8a/librenderkit.so` found **ZERO** references to `persist.sys.oplus.anim_level`, `sys.oplus.anim_level`, or `ro.oplus.gaussianlevel`. **All `anim_level` gating occurs in Java/framework wrappers**, not inside native shaders or engines.

| Path | Mechanism | Key Binaries / Classes | `anim_level` Gate Location | RMX3943 Runtime Status | Section 14 Taxonomy | Evidence Level |
|---|---|---|---|---|---|---|
| **Path A** | HWUI View Backdrop `RenderEffect` | `RenderNode.setBackgroundRenderEffect()` → `libhwui.so` (`nSetBackdropRenderEffect`), `liboplushwui_jni.so` (`nSetBackdropRenderEffectWithMode`) | **Java:** `RenderNode.java:748-756` (rejects `> 2`) | Off at `3`/`4`; **unlocked at `1`/`2`** | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| **Path B** | Offscreen IPC `BlurService` + AGSL `RuntimeShader` | `system_ext__BlurService.apk` (`c.v`, `c.d0`) + `librenderkit.so` (`858,424` B, GLES2/EGL Kawase 1/16) → `ContinuousBlurDrawable` / `PlatformBlurHelper` (`GradientStrokeEffect`, `InnerShadowEffect`, `OpticsEffect`) | **Client-side only** (`OplusBlurStartable`, `ViewBlurProxy`, `ScrimUtil`); `BlurService` has **zero** `anim_level` checks | **Dead**: `com.oplus.blur` excluded by `/my_stock/etc/config/app_v2.xml` (`memory="4,6,8"`) | `IMPLEMENTATION_DEPENDENT`, `PERFORMANCE`, `SECURITY_DEPENDENT` | `VERIFIED` |
| **Path C** | SurfaceFlinger Compositor Blur | `OplusBlurManager` / `SurfaceControl.Transaction.setBackgroundBlurRadius` → `surfaceflinger` + `librenderengineextimpl.so` (`BlurGenerator`, `AcrylicFilter`, `MaterialFilter`, `OplusMouriMap`) | **Client-side only** (`ScrimUtil`, `OplusBlurProperties`, `OplusBlurViewUtils`); native checks `ro.surface_flinger.supports_background_blur` | Native engine **capable & enabled** (`=1`), but **160/160 layers have `backgroundBlurRadius=0`** at baseline | `COSMETIC`, `PERFORMANCE`, `HARDWARE_DEPENDENT` | `VERIFIED` |
| **Path D** | OPlus Hardware View Material Nodes | `OplusMaterialUtil` → `RenderNode.setOplusMaterial{Base,Corner,Edge,Shadow,MetaBall}Params` / `setMetaBallChain` | **Java:** `COUIMaterialStateManager`, `UXDesign` `r0.h()`, `ColorfulEngine`, `COUIButton` | Partial at `1`/`2` (`stroke_enable=0`, `texture_effect.Enable` undeclared) | `COSMETIC`, `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |

---

## 2. Detailed Native Findings

### `L-CON-RN-01` — `librenderkit.so` (`BlurService.apk`)
- **Evidence Level:** `VERIFIED` (Phase 03 `ws3.4-material-graphics.md` §2.2, `surfaceflinger-and-renderengine.md` §1–2)
- **Role:** Hosts `org.vfx.renderkit.RenderEngine` GLES2/EGL shaders (`OneSixteenthKawaseBlurFilter`, `FastBlurFilter`, `KawaseBlurFilter`, `BufferBlur_*` at `0.25f` scale, `BlurParam` float[30] with `BgBlend`/`FgBlend`).
- **IPC Limits:** `persist.sys.oplus.blur.async_capture=true`, `ro.oplus.sf.blurshot_double_buffer=true`, `max_active_windows=4`, `max_captures_per_vsync=1`.
- **Taxonomy:** `IMPLEMENTATION_DEPENDENT`, `PERFORMANCE`

### `L-CON-RN-02` — `BlurUtils::setPersistentEarlyWakeup`
- **Evidence Level:** `VERIFIED` (runtime observation, Phase 04 `F-4.02`, `evidence-log.md` S0.2)
- **Observed Output:** `dumpsys SurfaceFlinger | grep -i blur` shows:
  `EarlyWakeupInfo{... trace: com.android.systemui.statusbar.BlurUtils::setPersistentEarlyWakeup, isStartRequest: true}`
  even while **160/160 layers** report `backgroundBlurRadius=0` and `com.oplus.blur` is not installed.
- **Implication:** SystemUI still issues persistent early-wakeup requests to SurfaceFlinger (`POWER_THERMAL` / scheduling overhead risk) for blur work that cannot be serviced.
- **Taxonomy:** `POWER_THERMAL`, `PERFORMANCE`, `IMPLEMENTATION_DEPENDENT`

### `L-CON-RN-03` — `ro.surface_flinger.supports_background_blur` & Upstream Android 17 QPR2
- **Evidence Level:** `VERIFIED` (RMX3943 native disassembly, `surfaceflinger-and-renderengine.md` §4); `UNKNOWN` (Android 17 QPR2 upstream diff)
- **RMX3943 Binary Behavior:** `system__bin__surfaceflinger` (`0x5497d8`, `0x2c7754`) reads `ro.surface_flinger.supports_background_blur` (`0x9b490`, default `"0"`, live value **`1`**) and stores `true` at `[x22, #0x567]`. `librenderengineextimpl.so` exports `BlurGenerator` (`quarterKawaseBlur`, `oneEighthKawaseBlur`, `oneSixteenthKawaseBlur`), `BlurUtils::useNativeKawaseBlurTemporaryImage()`, `AcrylicFilter`, `MaterialFilter`, `OplusMouriMap::blur()`, and `SkiaRenderEngineExtImpl::createDitherShader`.
- **Android 17 QPR2 Upstream Note:** Phase 05.1 spec §6 Group C asks to account for upstream Android 17 QPR2 changes to compositor background blur support. No AOSP QPR2 commit/source diff is checked into this repository (`UNKNOWN` exact QPR2 delta on RMX3943's OEM branch); RMX3943 (`RMX3943_17.0.0.110(EX01)`, API 37) clearly retains the active `ro.surface_flinger.supports_background_blur` property gate in `surfaceflinger`.
- **Taxonomy:** `HARDWARE_DEPENDENT`, `IMPLEMENTATION_DEPENDENT`

### `L-CON-RN-04` — RenderEngine Backends (`SkiaGL` / `GaneshVk` / `GraphiteVk`) & `debug.renderengine.graphite`
- **Evidence Level:** `VERIFIED` (Phase 03 `surfaceflinger-and-renderengine.md` §3, `ws3.4-material-graphics.md` §3)
- **`debug.renderengine.graphite`:** Set `true` at `vendor/build.prop:66`, overridden to `false` at `vendor/build.prop:262`, live value `false`. **Literal string does NOT exist anywhere in `surfaceflinger` or `dump/native/`.** It is **NOT** a backend switch.
- **Actual Backend Selection (`surfaceflinger` `0x3fc3b0`–`0x3fc748`):**
  1. `vendor.debug.sf.renderengine.backend` (`0x3fc3b8`): compares against `"skiagl"`, `"skiaglthreaded"`, `"skiavk"`, `"skiavkthreaded"`.
  2. `persist.renderengine.graphite` (`0x3fc64c`): coupled with aconfig flag `graphite_renderengine`.
  3. Opt-ins (`0x3fc6a4`/`0x3fc6dc`/`0x3fc710`): `debug.renderengine.graphite_preview_optin`, `graphite_preview2_optin`, `graphite_desktop_optin` (plus `.precompile`/`.prewarm`).
  4. **Graphite→Ganesh Fallback (`0x54bf5c`–`0x54c100`):** When Vulkan/Graphite conditions are inactive (`0x54bf84`), logs `"SurfaceFlinger::init ----- change unirenderengine graphics form Graphite to Ganesh"` (OEM spelling `form`).
- **Additional Native Flags Read by `surfaceflinger`:** `debug.sf.disable_backpressure` (`1`), `ro.oplus.bufferqueue.count_minus1` (`1`). `libhwui.so` also reads `ro.oplus.display.enable_skiavk` (`0x6699e8`, `0x82c6f4`).
- **Taxonomy:** `HARDWARE_DEPENDENT`, `PERFORMANCE`

## Unresolved Gaps
- Exact upstream Android 17 QPR2 compositor blur patchset / branch merge point in `RMX3943_17.0.0.110(EX01)` is **not** verifiable from files in this repository (`UNKNOWN`).
- Active runtime RenderEngine backend log line (`SkiaGL` vs `GaneshVk` vs `GraphiteVk`) on RMX3943 was not captured in Phase 04 `evidence-log.md`.
- `libgaussgraphic.so` (NE10 CPU blur JNI) Java call sites are not mapped in repo reports.
- `sys.oplus.blur_enable=1`, `sys.oplus.live_blur=1`, `sys.oplus.support_blur=1` exist in Phase 04 `getprop` (`F-4.07`) with no identified native/Java consumer in Phase 03 (`UNKNOWN`).
