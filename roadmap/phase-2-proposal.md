# Phase 2 Proposal — Read-Only Local Firmware & Runtime Verification

This proposal outlines a structured, **non-destructive** Phase 2 workflow to answer the [unresolved questions](unresolved-questions.md) on `RMX3943_17.0.0.110(EX01)` before writing or flashing any persistent mod.

---

## Stage 1: Non-Destructive Read-Only Property & Partition Snapshot

*(Zero writes; read-only inspection once user authorizes device/dump access)*

1. **System Properties & Settings Baseline:**
   - *(Already captured in `prop.txt`)*: `persist.sys.oplus.anim_level=3`, `ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.oplus.image.my_stock.type=GDPR_realme-Light`.
   - Still capture `Settings.System` & `Settings.Secure` keys (`system_material_blur_enable`, `system_material_stroke_enable`, `animationBlurrySwitch`, `qs_settings_fluid_glass_switch`).
2. **Remaining Feature XML & RRO Extraction (Read-Only):**
   - *(`my_product/etc/extension/` & `my_stock/etc/extension/` already captured in `oplus_dump`)*
   - Still pull `/my_region/etc/extension/*.xml`, and list `/my_product/overlay/`, `/my_stock/overlay/`, `/my_region/overlay/`, `/odm/etc/precache/`.
3. **Package & Version Inventory:**
   - Record exact `versionCode` / `versionName` and APK paths for:
     - `com.android.launcher`
     - `com.android.systemui`
     - `com.android.settings`
     - `com.oplus.athena`
     - `com.oplus.uxdesign` / Theme Store
     - `com.oplus.wallpapers` / `com.oplus.posteffect`

## Stage 2: Offline APK & Native Symbol Inspection (Zero Device Risk)

4. **OplusLauncher Symbol Mapping:**
   - Run `ColorOS17HomeToolkit`'s `tools/find_launcher_symbols.py` (`androguard`) against the pulled `OplusLauncher.apk` to establish exact R8 mappings.
   - Decompile/inspect `CustomRectFSpringAnim`, `LauncherContentAnimManager`, `MultiDynamicAnimation`, `LayerBlurDrawable`, `RenderEffectDrawable`, and `com.oplus.posteffect.drawable.*` to document stock spring constants per `AnimType` and per `anim_level`.
5. **SystemUI & PostEffect Contract Verification:**
   - Inspect `com.android.systemui` & framework JARs (`oplus-framework.jar`, `oplus-services.jar`) for:
     - `ScrimUtil.DEBUG_LEVEL` branches (`-1..5`)
     - `com.oplus.posteffect.agsl.DrawableShader` / `BlurDrawableShaderBaseStringKt`
     - `com.oplus.posteffect.BlurDrawable` & `OplusRenderEffect.createGradientBlurEffect`
     - `OplusMultiLayerBlurManager` & `CardBackgroundView`
6. **RenderEngine / SurfaceFlinger Backend Check:**
   - Verify active RenderEngine backend (`SkiaGL` vs `GaneshVk` vs `GraphiteVk`) via `dumpsys SurfaceFlinger` and check `libdisplayppex.so` / Skia blur filter presence without modifying binaries.

## Stage 3: Reversible Experimental Validation Order

Once Phase 2 inspection confirms exact targets:

1. **Test A (Reversible Shell/ADB Prop Trial):** Temporarily test `debug.systemui.gaussblur_level=1`, `system_material_blur_enable=1`, and `debug.systemui.anim_level=1` + `am crash com.android.systemui`, measuring 120Hz frame pacing (`dumpsys gfxinfo com.android.systemui`) on Mali-G57 MC2.
2. **Test B (KernelSU-Next XML Bind-Mount Prototype):** Build a minimal, OTA-safe `post-fs-data.sh` module (using `Mountify`/`Magic Mount`) stripping the verified `LightOS` & blur disable flags (`gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `disable_volume_blur`, `home_gesture_light_animation`, `windowanimaiton.light`, `light_weight_os`, `OVERLAY_DISABLED`) from `/my_product/etc/extension/*.xml` and `/my_stock/etc/extension/*.xml`, paired with `resetprop persist.sys.oplus.anim_level 1` and `ro.oplus.display.disable.volume_blur 0`.
3. **Test C (LSPosed `libxposed` API 102 Stack):** Verify `Zygisk Next`/`ReZygisk` + `LSPosed 2.2.0+` + boot-rescue safety (`5x Vol+` SystemUI reset) before deploying surgical `CustomRectFSpringAnim` / `OplusLauncherPerfHooks` / `AthenaPolicyHooker` / `ColorOS-Archive-To-Open` mods.

---

## Exit Criteria for Moving to Implementation

- Confirmed exact `OplusLauncher` `versionCode` and verified spring/Quickstep class signatures.
- Confirmed exact `/my_product/etc/extension/*.xml` capability gates on `RMX3943_17.0.0.110(EX01)`.
- Measured 120Hz frame-time baseline vs live-blur load on Dimensity 6300 / Mali-G57 MC2.
