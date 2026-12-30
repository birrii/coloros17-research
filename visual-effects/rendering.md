# Rendering Pipeline — SurfaceFlinger, RenderEngine & Native Blurs

## 1. Android 17 SurfaceFlinger & RenderEngine Stack

In Android 17 (API 37), SurfaceFlinger's `RenderEngine` handles offscreen composition, shadows, color transforms, and cross-window blurs whenever layers cannot be flattened by Hardware Composer (HWC) (**Verified** — [android.googlesource.com](https://android.googlesource.com/), [developer.android.com](https://developer.android.com/)).

- **Skia Backends in AOSP RenderEngine:**
  - `SkiaGLRenderEngine` (OpenGL ES)
  - `GaneshVkRenderEngine` (Vulkan Ganesh)
  - `GraphiteVkRenderEngine` (`GRAPHITE_RENDERENGINE` compile flag — Skia's next-gen Vulkan backend reducing CPU command-buffer overhead) (**Verified** — [android.googlesource.com](https://android.googlesource.com/)).
- **Android 17 QPR2 Window Blur Policy:**
  - SurfaceFlinger supports window blurs natively on compatible devices without requiring `ro.surface_flinger.supports_background_blur` (deprecated/removed in 17 QPR2).
  - System server can dynamically throttle or temporarily disable window blurs at runtime under **thermal or GPU pressure** to preserve frame rate (**Verified** — [developer.android.com](https://developer.android.com/)).

---

## 2. OPlus Native RenderEngine Extensions (Verified)

Inspection of `What-Color-OS` (`app/src/main/assets/lg-sf/symtab.txt` and `service.sh`) reveals the exact native Skia blur symbols and OPlus shared library in SurfaceFlinger/RenderEngine (**Verified**):

- **Library:** `/system_ext/lib64/oplusex/libdisplayppex.so`
- **C++ Mangled Symbols in RenderEngine (`libsurfaceflinger` / `RenderEngine`):**
  - `android::renderengine::skia::BlurFilter::drawBlurRegion(SkCanvas*, SkRRect const&, unsigned int, float, SkRect const&, sk_sp<SkImage>, sk_sp<SkImage>)`
  - `android::renderengine::skia::IBlurUtilsExt::generate(GrRecordingContext*, unsigned int, sk_sp<SkImage>, SkRect const&)`
  - `android::renderengine::skia::KawaseBlurFilter::generate(SkiaGpuContext*, unsigned int, sk_sp<SkImage>, SkRect const&)`
  - `android::renderengine::skia::KawaseBlurDualFilter::generate(SkiaGpuContext*, unsigned int, sk_sp<SkImage>, SkRect const&)`
  - `android::renderengine::skia::GaussianBlurFilter::generate(SkiaGpuContext*, unsigned int, sk_sp<SkImage>, SkRect const&)`

### Technical Significance
1. **Dual-Kawase vs. Gaussian:** ColorOS's RenderEngine uses `KawaseBlurFilter` and `KawaseBlurDualFilter` (multi-pass downsample/upsample Kawase blur) via `IBlurUtilsExt` in addition to `GaussianBlurFilter`, which explains how ColorOS achieves wide-radius blurs at lower shader cost than naive single-pass Gaussian filters.
2. **Vulkan Pipeline Precache (`ONextBox` `SoftLightGlassHooker.kt`):**
   - ColorOS stores per-package graphics precache policies at `/odm/etc/precache/<package>/oplus_precache_configs.json` (with runtime overrides checked at `/data/oplus/multimedia/precache/<package>/oplus_precache_configs.json`).
   - `HardwareRenderer.setupDiskCache(File)` manages the Vulkan pipeline cache for SystemUI (`QsPipelineCache`).
3. **Direct `libgui.so` Surface Transforms (`ColorOS-FoldMotion`):**
   - Rust library `libfoldmotion_rs.so` invokes `ASurfaceControl_acquire`/`release`, `ASurfaceTransaction`, and `/system/lib64/libgui.so` symbols (`Transaction::setTransformationMatrix4x4`, `setWarpEffect`, `setCornerRadius`, `setWindowCrop`) directly from `com.android.launcher` for 4x4 perspective and 12-point mesh warps (**Verified**).

---

## 3. Hardware Bottleneck Analysis: MediaTek Dimensity 6300 (`MT6835`)

- **GPU:** Arm **Mali-G57 MC2** (2 Valhall shader cores) paired with **LPDDR4X** memory (**Verified** — [notebookcheck.net](https://www.notebookcheck.net/), [deviceinfohw.ru](https://www.deviceinfohw.ru/)).
- **Display & RenderEngine Baseline on `RMX3943` (`prop.txt` — Verified):**
  - Screen: `720x1604` (`6.67"` IPS LCD), `120Hz` (`ro.surface_flinger.game_default_frame_rate_override=120`, `persist.oplus.display.vrr=1`, `ro.vendor.oplus.display.forbid.refresh.change=1`).
  - SurfaceFlinger/RenderEngine props: `ro.surface_flinger.supports_background_blur=1`, `ro.surface_flinger.max_frame_buffer_acquired_buffers=3`, `debug.renderengine.graphite=false`, `debug.hwui.initialize_gl_always=1`, `debug.sf.latch_unsignaled=1`, `debug.sf.disable_backpressure=1`.
  - *Silver lining:* The `720x1604` HD+ framebuffer has ~2.25x fewer pixels than 1080p+ and ~4x fewer than 1.5K flagship displays, substantially lowering pixel fill-rate pressure on Mali-G57 MC2 compared to FHD+ budget phones!
  - *Remaining risk:* LPDDR4X memory bandwidth and 2-core ALU count still bottleneck multi-layer `KawaseBlurDualFilter` passes + AGSL `RuntimeShader` 7-tap chromatic dispersion at 120Hz (`8.33ms` frame budget), and Android 17's thermal blur throttling may engage under sustained load. Note that `debug.renderengine.graphite=false` means Stock uses Ganesh (GL/Vk) rather than Skia Graphite.
- **Native SurfaceFlinger Patch Risk:** `What-Color-OS`'s `lg-sf/service.sh` documents a 120-second boot stability watchdog (`suspect` -> `disabled` after 2 crashes) because patching `surfaceflinger` / `libdisplayppex.so` carries bootloop/crash risk if build-IDs don't match (**Verified**). On `RMX3943`, avoid binary patching SF unless strictly needed and backed by anti-bootloop protection.
