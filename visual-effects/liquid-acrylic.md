# Liquid Acrylic & Luminous Effect Architecture

## 1. Design Language: Rumor vs. Reality in ColorOS 17

- **Pre-Launch vs. Official Design:** Before ColorOS 17 launched (2026-09-17), leaks dubbed the visual overhaul "Liquid Glass" (likened to iOS 26/27). OPPO officially positioned ColorOS 17's visual material as **Luminous Effect (凝光视效)** / **Liquid Acrylic (液态亚克力)** under **Living Flow Design** (**Strong evidence** — [smzdm.com](https://www.smzdm.com/), [sspai.com](https://www.sspai.com/), [oppo.com](https://www.oppo.com/)).
- **Technical Trade-off:** Unlike aggressive refractive "Liquid Glass" (which distorts background pixels via SDF edge lenses and chromatic aberration), ColorOS 17's native **Liquid Acrylic** favors **progressive/dual-kawase frosted diffusion + subtle contour glow (`system_material_stroke_enable`) + adaptive contrast dimming**. This preserves text legibility and reduces fragment shader pressure (**Strong evidence** — [sspai.com](https://www.sspai.com/), [designcompass.org](https://www.designcompass.org/)).
- **Readability Backlash:** Even with frosted acrylic, ColorOS 17 notification cards draw light-grey frosted glass with white text over light backgrounds — prompting rootless tools like `Matte` (`nathanrodrigues2111/matte`) to force solid cards (`debug.systemui.gaussblur_level = 3/4/5`) (**Verified** — [Matte](https://github.com/nathanrodrigues2111/matte)).

---

## 2. How ColorOS 17 Implements Glass & Lighting Internally

Direct inspection of `ONextBox` (`SoftLightGlassHooker.kt`, `SoftLightGlassShader.kt`, `SoftLightLauncherPass.kt`, `SoftLightPanelPass.kt`) reveals ColorOS 17's exact shader architecture (**Verified**):

1. **AGSL `RuntimeShader` Material Pipeline (`com.oplus.posteffect.agsl`):**
   - ColorOS 17 generates fragment shaders dynamically via `com.oplus.posteffect.agsl.BlurDrawableShaderBaseStringKt` (or `com.oplus.posteffect.agsl.a`) and attaches them via `DrawableShader` (`com.oplus.posteffect.agsl.b`).
   - Verified shader uniform contract inside stock ColorOS 17 material shaders:
     - `uniform shader uniBDFBitmap;` — captured background backdrop sampler (`half4 outputCol = half4(uniBDFBitmap.eval(mapCoords).rgb, 1.0);`).
     - `uniform float u_commonArray[8];` — common layout/shape/blur control flags (e.g., `u_commonArray[6]` indicates rounded mask state).
     - `ShapeResult shapeResult = ...` — computed SDF/shape coverage (`return outputCol*shape;` vs `return outputCol;`).
2. **Where Native AGSL Materials Run:**
   - **Launcher:** `LayerBlurDrawable` (`mBlurDrawable`) and `RenderEffectDrawable` (`mUniRenderDrawable`) in `com.android.launcher3.uioverrides.states.blurdrawable.*`, distinguishing `FOLDER`, `WORKSPACE_BAR` (type `3`), `DOCK` (type `4`), `CARD` (`5/6/8`), and `WIDGET` (`7`).
   - **SystemUI & Panels:** Quick Settings / Control Center (`OplusQSSimpleHeader` / tiles), Volume Dialog (`volumedialog`), Notification rows (`ExpandableNotificationRow`, `OplusCustomRow`), Keyguard (`AbstractSubPlugin` / `IOplusStyleBase`), Smart Sidebar (`com.coloros.smartsidebar`), Global Search (`com.heytap.quicksearchbox`), and AOD (`com.oplus.aod`).
   - **Directional Tilt / Responsive Lighting:** Stock shaders and mods (`ONextBox` `SoftLightTilt`, `What-Color-OS` `ZuyqaWindowTilt`) feed gyroscope/tilt vectors into shader lamp uniforms (`onbLampOffset` / directional rim lighting) (**Verified**).

---

## 3. Community "Liquid Glass" Extensions (AGSL Injection)

Multiple ColorOS 16/17 Xposed modules upgrade native Liquid Acrylic into full refractive Liquid Glass by intercepting `uniBDFBitmap` / `DrawableShader` / `BlurDrawable` (**Verified**):
- **`ONextBox` (`SoftLightGlassHooker`):** Injects custom uniforms (`onbSoftGlass`, `onbLiquidStyle`, `onbToneControls`, `onbLampOffset`) directly into ColorOS's own `BlurDrawableShaderBaseStringKt` output, preserving SurfaceFlinger backdrop capture (`uniBDFBitmap`) and `ShapeResult` masking (**Verified**).
- **`ThemeEnhancer` (`BannerLiquidRim.java`):** Implements a 7-channel chromatic dispersion + rounded-rect SDF outer-rim `RuntimeShader` (`RIM_LENS`) keeping the interior transparent so SurfaceFlinger `HardwareBackdrop` renders at 0-frame lag (**Verified**).
- **`What-Color-OS` / `dreamglass-cos17`:** Uses `HardwareBackdropBlur` (`RenderNode` + `ImageReader` + `RenderEffect.createBlurEffect` + `HardwareBuffer`) and `VisibleCaptureSession` epoch tracking for expanded Fluid Cloud (`CardBackgroundView`) and banners (`FullScreenBannerContainer`), plus an optional SurfaceFlinger native trampoline (`libdisplayppex.so`) (**Verified**).

---

## 4. Target Device (`RMX3943` / Mali-G57 MC2) Reality Check

- Native AGSL `RuntimeShader` requires Android 13+ (`Build.VERSION.SDK_INT >= 33`) and `isRuntimeShaderSupported()` — **satisfied** on Android 17.
- However, **7-channel chromatic dispersion + full-screen `HardwareBackdrop` capture** is fragment-shader and memory-bandwidth intensive on a 2-core **Mali-G57 MC2 + LPDDR4X**. Lightweight native frosted acrylic or `ONextBox`-style shader toning (reusing stock `uniBDFBitmap` without extra offscreen screen-capture passes) is far more practical for `RMX3943` than continuous full-screen capture-based Liquid Glass.
