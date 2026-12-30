# Native Graphics, RenderEngine, Blur & Property Verification (`RMX3943`)

**Method:** Offline AArch64 ELF binary analysis via `llvm-nm.exe`, `llvm-strings.exe`, `llvm-objdump.exe`, and ADRP+ADD `.rodata` xref resolution against `dump/native/` artifacts.

---

## 1. Inspected Native Binaries & Checksums

| Binary | SHA-256 | Role |
|---|---|---|
| `dump/native/system__bin__surfaceflinger` | `a508ead03c7c3bf93932e87eb3e1113ecdfca60ed2fa227c249b614dd90cb91f` | Display compositor & RenderEngine host |
| `dump/native/system__lib64__libSurfaceFlingerProp.so` | `4a31ee8f019364f4c42c418829d3f0bb51d4429c5073cb208d8083438dd266bb` | Sysprop wrapper (`ro.surface_flinger.supports_background_blur`) |
| `dump/native/system__lib64__libhwui.so` | `b6a496c779114683c6ba9322fbb3e4db67f79798a7caba50a33de62b2d84943c` | App/SystemUI HWUI renderer (`SkiaGL`/`SkiaVk`, `nSetBackdropRenderEffect`, UniRender command helpers) |
| `dump/native/system_ext__lib64__liboplushwui_jni.so` | `89393d509d613ed547500ca54e37e3b3c29afd0151c79bc526321576b1fec0ab` | OPlus HWUI/UniRender JNI (`nSetBackdropRenderEffectWithMode`, `GlobalBlurEffectParam`) |
| `dump/native/system_ext__lib64__librenderengineextimpl.so` | `250a85cc1b163d70b647f74c5d106c290078300581c824117506c373d0374d50` | OPlus RenderEngine Skia blur & material shaders (`AcrylicFilter`, `MaterialFilter`, `BlurGenerator`, `OplusMouriMap`) |
| `dump/native/system_ext__lib64__libgaussgraphic.so` | `a6e1b16aa5a33a118b783efeea87b826c979242195d928f216f24980f48dd55a` | CPU NE10/Gaussian blur JNI (`com.oplus.launcher.graphic.GaussianBlur`) |
| `BlurService.apk!/lib/arm64-v8a/librenderkit.so` | (`858,424` B inside `8755ed251466`) | GLES shader Kawase/Fast blur engine for `org.vfx.renderkit.RenderEngine` |

---

## 2. Absence of `anim_level` & `ro.oplus.gaussianlevel` in Native Renderers (`STATICALLY VERIFIED`)

- Full ASCII string & ELF xref scans of `system__bin__surfaceflinger`, `system__lib64__libhwui.so`, `system_ext__lib64__liboplushwui_jni.so`, `system_ext__lib64__librenderengineextimpl.so`, `system_ext__lib64__libhwuiextimpl.so`, `system_ext__lib64__libgaussgraphic.so`, `system_ext__lib64__liboplusFssEffects.so`, and `BlurService.apk!/lib/arm64-v8a/librenderkit.so` found **zero** references to `persist.sys.oplus.anim_level`, `sys.oplus.anim_level`, or `ro.oplus.gaussianlevel`.
- **Implication:** Native `libhwui.so` (`nSetBackdropRenderEffect`), `librenderengineextimpl.so` (`BlurGenerator`, `AcrylicFilter`, `MaterialFilter`), and `librenderkit.so` (`OneSixteenthKawaseBlurFilter`, `FastBlurFilter`, `KawaseBlurFilter`) do **not** enforce `anim_level` gates themselves. All `anim_level` gating of RenderEffect and blur shaders happens in Java/framework wrappers (`RenderNode.java:748-756`, `COUIMaterialStateManager`, `ViewBlurProxy`, `OplusViewSeamlessRemoteManager`).

---

## 3. Verification of `debug.renderengine.graphite=false` & RenderEngine Backend (`STATICALLY VERIFIED`)

`vendor/build.prop` sets `debug.renderengine.graphite=true` (line 66) and overrides it with `debug.renderengine.graphite=false` (line 262); `getprop.txt` reports `[debug.renderengine.graphite]: [false]`. Disassembly of `surfaceflinger` establishes:

1. **Exact string absent:** The literal string `"debug.renderengine.graphite"` does **not** exist anywhere in `system__bin__surfaceflinger` or `dump/native/`.
2. **Actual RenderEngine selection (`0x3fc3b0`–`0x3fc748`):**
   - `0x3fc3b8`: reads `vendor.debug.sf.renderengine.backend` (rodata `0xaaa5d`), comparing against `"skiagl"` (`0x6c6761696b73`), `"skiaglthreaded"`, `"skiavk"`, `"skiavkthreaded"`.
   - `0x3fc64c`: reads **`persist.renderengine.graphite`** (`0x740c0`, coupled with aconfig flag `graphite_renderengine`).
   - `0x3fc6a4` / `0x3fc6dc` / `0x3fc710`: reads `debug.renderengine.graphite_preview_optin`, `debug.renderengine.graphite_preview2_optin`, and `debug.renderengine.graphite_desktop_optin` (plus `debug.renderengine.graphite.precompile` / `debug.renderengine.graphite.prewarm` at `0x380280`, `0x38031c`).
3. **Graphite-to-Ganesh fallback (`0x54bf5c`–`0x54c100`):**
   - Checks RenderEngine choice and `hwui_uses_vulkan()`. When Vulkan/Graphite conditions are not active (`0x54bf84`), `0x54c0d8` logs `"SurfaceFlinger::init ----- change unirenderengine graphics form Graphite to Ganesh"`.
- **Conclusion:** `debug.renderengine.graphite=false` in `vendor/build.prop` is **not** read by `surfaceflinger` and does not by itself determine the compositor backend; RMX3943 defaults away from Graphite via `vendor.debug.sf.renderengine.backend` / aconfig flags / non-Graphite opt-ins being unset.

---

## 4. `supports_background_blur`, `ro.oplus.bufferqueue.count_minus1`, and `debug.sf.disable_backpressure`

In `system__bin__surfaceflinger`:
- `0x549664`: reads `debug.sf.disable_backpressure` (`0x7d400`; `1` on RMX3943).
- `0x549770`: reads `ro.oplus.bufferqueue.count_minus1` (`0x9b46e`; `1` on RMX3943), calls `atoi()` and if `== 1` invokes `0x3f8bf0`.
- `0x5497d8` & `0x2c7754`: read `ro.surface_flinger.supports_background_blur` (`0x9b490`, default `"0"`, live value `1`), storing `w8 != 0` (`true`) at `[x22, #0x567]`!
- **RenderEngine Blur Implementation (`librenderengineextimpl.so`):**
  - Exported Skia/OPlus shaders: `BlurGenerator` (`quarterKawaseBlur`, `oneEighthKawaseBlur`, `oneSixteenthKawaseBlur`), `BlurUtils::useNativeKawaseBlurTemporaryImage()`, `OplusMouriMap::blur()`, `AcrylicFilter` (`OplusBlur_Acrylic`), `MaterialFilter` (`OplusBlur_Material` with `appendShader`, `appendMixShader`, `appendOverlay`, `appendColorDodge`, `appendGlowOverlay`, `appendGlowColorDodge`, `appendGlowMixShader`), and `SkiaRenderEngineExtImpl::createDitherShader`.
  - Compositor-side SurfaceFlinger background blur is **supported and active natively** (`ro.surface_flinger.supports_background_blur=1`).

---

## 5. HWUI Backdrop Effect & UniRender Symbols

- `libhwui.so` exports `nSetBackdropRenderEffect` alongside `SkCanvas::onDrawCausticShadow`, `RenderProperties::getCausticShadowLayout/Params`, and `ro.oplus.display.enable_skiavk` (`0x6699e8`, `0x82c6f4`).
- `liboplushwui_jni.so` adds `nSetBackdropRenderEffectWithMode`, `nativeSetBlurEffectUpdate`, `GlobalBlurEffectParam`, `GlobalBlurUpdateParam`, and `URBaseRenderNodeCommandHelper` templates for UniRender IPC serialization (`_ZN7android10uirenderer12renderthread19OplusUniRenderProxy...`).
- `libgaussgraphic.so` exports three NE10/integer CPU blur JNI entrypoints (`blurIteration_native`, `blurIterationAlpha_native`, `blurBrightness_native`) for `com.oplus.launcher.graphic.GaussianBlur`.
