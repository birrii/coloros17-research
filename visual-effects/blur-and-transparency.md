# Which pixels get blurred?

**Verified · Android 12+ framework, all brands subject to support.** The source of the pixels determines which API can affect them. [AOSP window blurs, updated 2026-12-16](https://source.android.com/docs/core/display/window-blurs) and [RenderEffect, updated 2026-12-17](https://developer.android.com/reference/android/graphics/RenderEffect) describe three different operations.

| Path | Input and bounds | Useful discriminator for RMX3943 |
|---|---|---|
| RenderEffect.createBlurEffect | RenderNode's own drawing or another effect | Can soften a graphic without affecting the window underneath. An app-level demonstration cannot confirm compositor blur. |
| Window.setBackgroundBlurRadius | Content behind that window, clipped to its background geometry | A translucent background exposes the result. Opaque fill can completely hide it. Corner masks can change independently. |
| FLAG_BLUR_BEHIND and WindowManager.LayoutParams.setBlurBehindRadius | Scene behind a foreground window, extending beyond it | A dialog can soften the rest of the screen. Dimming alone reduces contrast without softening edges. |

**Verified · important version boundary.** The [same AOSP guide, sections on OEM support and runtime changes, 2026-12-16](https://source.android.com/docs/core/display/window-blurs) explicitly records removal of `ro.surface_flinger.supports_background_blur` in **Android 17 QPR2**. Earlier releases allowed selected devices to opt in. AOSP describes SurfaceFlinger support across devices from QPR2 onward. This changes the meaning of a missing property. It says nothing about a particular panel requesting blur. Battery saver, certain video paths and developer overrides can still suspend window blur. WindowManager exposes an enabled state and a change listener. Android recommends increasing background opacity or dimming when unavailable.

**Unknown · RMX3943_17.0.0.110(EX01).** API 37 and ColorOS 17 alone do not establish that QPR2 change or the OEM's backports. Before interpreting a legacy report, require evidence of the actual platform branch, then separate framework availability, current runtime state, caller request and visible result. Treat them as four independent questions. No affirmative evidence ties the shade to one of these APIs.

**Community reported · China, ColorOS 17, unspecified build/model.** A [Bilibili tutorial description, 2026-12-04](https://www.bilibili.com/zh-Hans/video/BV1WTkmzwEXe/) attributes Control Center blur to `debug.systemui.gaussblur_level`. The description also changes SystemUI process state, confounding attribution. No reader code, persistence test or controlled comparison was supplied. This is a search term only. It is distinct from the AOSP support property and does not define animation tiers.

**Hypothesis · future visual comparison.** With matching wallpaper, theme, display density and power state, compare a panel over a sharp static grid and over moving content. Record whether edges spread, attenuate uniformly, become displaced or freeze. Compare center and corners separately. Spread suggests filtering, displacement suggests sampling distortion, and frozen detail suggests a snapshot. Downsampling and recording compression can mimic softness. No observation alone identifies an implementation.
