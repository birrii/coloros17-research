# Blur & Transparency Pipeline

## 1. Multi-Layer Blur Stack in ColorOS 17

ColorOS 17 combines AOSP window blur primitives with proprietary OPlus blur drawables and SurfaceFlinger/Skia extensions (**Verified**):

1. **AOSP `BackgroundBlurDrawable` (`com.android.internal.graphics.drawable.BackgroundBlurDrawable`):**
   - Punches a region hole through the window and instructs SurfaceFlinger to blur underlying layers (**Verified** — AOSP).
   - Used as a fallback by `ThemeEnhancer` when `com.oplus.posteffect.BlurDrawable` is unavailable, and hooked by `ONextBox` (`SoftLightNativeBlurPass.kt`) and `dreamglass-cos17` (`BoundedGlassDrawable` must protect `setColorFilter(null)`, `getOutline`, state, and alpha callbacks).
2. **OPlus `BlurDrawable` (`com.oplus.posteffect.BlurDrawable`):**
   - Native ColorOS blur drawable accepting `panelBlurRadius` (**Verified** — `ThemeEnhancer/docs/guide.md`).
   - Paired with `com.oplus.posteffect.agsl.DrawableShader` (`RuntimeShader` + `uniBDFBitmap`) in ColorOS 17 Launcher & SystemUI (**Verified** — `ONextBox`).
3. **`OplusRenderEffect` (`com.oplus.graphics.OplusRenderEffect`):**
   - Exposes `createGradientBlurEffect(startRadius, endRadius, ..., mixColor, RenderEffect)` (8-arg method) for progressive/gradient panel and keyguard transition blurs (**Verified** — `ONextBox/SoftLightNativeBlurPass.kt`).
4. **Keyguard Multi-Layer Blur:**
   - `com.oplus.systemui.keyguard.anim.transition.OplusMultiLayerBlurManager.applyBlur(..., SurfaceControl)` manages lockscreen-to-home blur transitions (**Verified** — `ONextBox`).
5. **Android 17 QPR2 Native `RenderNode` Backdrop Blur:**
   - AOSP Android 17 QPR2 adds `RenderNode.setBackdropRenderEffect()` and removes the legacy `ro.surface_flinger.supports_background_blur` property gate (**Verified** — [developer.android.com](https://developer.android.com/)).

---

## 2. Blur Control Keys & Observed Behavior

| Key / Property | Type | Values & Observed Effect | Persistence | Evidence |
|---|---|---|---|---|
| `debug.systemui.gaussblur_level` | System Prop | Read once at SystemUI boot by `ScrimUtil.DEBUG_LEVEL`. `-1` = stock default; `1` = full live glass blur; `2` = alternate/lighter blur; `3`/`4`/`5` = disables card blur (Dark/Grey/Light solid); `6` = breaks shade | Volatile (RAM; resets on reboot) | **Verified** (`Matte.java`, `TrueColorOS`, `NukeColoros`) |
| `debug.systemui.anim_level` | System Prop | `1` = blurred glass Live Alerts / Fluid Cloud capsules | Volatile (RAM) | **Verified** (`NukeColoros`, `TrueColorOS`) |
| `persist.sys.oplus.anim_level` | System Prop | `1` = Flagship blur + anims; `2` = Midrange; `3` = Low-end opaque | Persistent (`/data/property`) if privileged | **Verified** (`TrueColorOS`, `AnimLevel`) |
| `system_material_blur_enable` | `Settings.System` | `1` = enable live panel material blur; `0` = explicit off | Persistent in Settings DB (may be reset by OEM logic on reboot) | **Verified** (`NukeColoros`, `TrueColorOS`) |
| `system_material_stroke_enable` | `Settings.System` | `1` = enable contour glow edge highlights | Persistent in Settings DB | **Verified** (`TrueColorOS`) |
| `animationBlurrySwitch` | `Settings.System` | `1` = enable wallpaper/transition blur | Persistent in Settings DB | **Verified** (`TrueColorOS`) |
| `qs_settings_fluid_glass_switch` | `Settings.Secure` | `1` = Fluid Glass Quick Settings switch | Persistent in Settings DB | **Community reported** (4PDA / VN guides) |
| `is_desktop_wallpaper_blur_enable` | `Settings.Secure` | `1` = desktop wallpaper blur | Persistent in Settings DB | **Community reported** (VN guides) |

> **Important Implementation Nuance (`NukeColoros/Tweaks.kt`):** ColorOS SystemUI often ignores `setprop ''` or `settings delete`. To cleanly revert `debug.systemui.*` or `system_material_blur_enable`, tools must explicitly write `0` to `system_material_blur_enable` and `-1` (or the device's stock `2`/`3` level) to `debug.systemui.*`, followed by `am crash com.android.systemui` (**Verified**).

---

## 3. XML & Property Kill-Switches (Verified on `RMX3943` Dump)

Direct inspection of `prop.txt` and `oplus_dump` confirms that `RMX3943_17.0.0.110(EX01)` has **both** property-level and XML-level blur suppressors (**Verified**):

- **Props in `prop.txt`:**
  - `ro.surface_flinger.supports_background_blur=1`, `ro.oplus.gaussianlevel=1`, `sys.oplus.support_blur=1`, `sys.oplus.blur_enable=1`, `sys.oplus.live_blur=1`, `sys.oplus.blur.level=3` (surface/blur support is turned on in base props!)
  - **Active blockers:** `persist.sys.oplus.anim_level=3` and `ro.oplus.display.disable.volume_blur=1`.
- **XML Kill-Switches in `oplus_dump`:**
  - `/my_product/etc/extension/com.oplus.app-features.xml`:
    - `com.android.systemui.gauss_blur_disabled`
    - `com.android.systemui.pan_view_gauss_blur_disabled`
    - `com.oplus.wallpapers.wallpaper_blur` (`int:0`)
    - `com.android.systemui.disable_clock_crop_mix_color` (`boolean:true`)
    - `com.android.systemui.apply_light_os_qs_tile` (`boolean:false`)
    - `com.android.systemui.light_os` / `kg_light_os_level=2`
  - `/my_product/etc/extension/feature_com.android.systemui.xml`:
    - `com.android.systemui.disable_volume_blur`
  - `/my_stock/etc/extension/com.oplus.app-features.xml`:
    - `com.android.launcher.OVERLAY_DISABLED` / `com.android.launcher.light_weight_os`

This explains why `setprop` alone is often insufficient on LightOS realme devices: XML flags in `my_product` and `my_stock` explicitly instruct SystemUI and Launcher to skip Gaussian blur and use LightOS panels even when `sys.oplus.support_blur=1`.
