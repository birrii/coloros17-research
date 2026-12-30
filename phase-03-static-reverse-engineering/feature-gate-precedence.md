# Feature-gate precedence and effective values

Target: realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`
Generated from `research.db` by `scripts/generate_reports.py`; offline static analysis only.

| Feature | Resolver | WS | Artifact | Class | Method | Default | Caching | Precedence / effect | Confidence |
|---|---|---|---|---|---|---|---|---|---|
| `com.android.launcher.OVERLAY_DISABLED` | AppFeatureProviderUtils | 3.2 | Launcher | `jj.gdd` | `gdd` | `false` | static | declared my_stock -> true | STATICALLY VERIFIED |
| `com.android.launcher.device_rm` | AppFeatureProviderUtils | 3.2 | Launcher | `AppFeatureUtils` | `isRLMDevice` | `false` | static | declared my_stock -> true; disables home_gesture_light_animation | STATICALLY VERIFIED |
| `com.android.launcher.home_gesture_light_animation` | AppFeatureProviderUtils | 3.2 | Launcher | `AppFeatureUtils` | `isHomeGestureLightAnimation` | `false` | static | declared my_product but && !isRLMDevice() -> false | STATICALLY VERIFIED |
| `com.android.launcher.light_weight_os` | AppFeatureProviderUtils | 3.2 | Launcher | `jj.gdd` | `gde` | `false` | static | declared my_stock -> true for all tiers | STATICALLY VERIFIED |
| `com.android.systemui.apply_light_os_qs_tile` | hasAppFeature | 3.1 | SystemUI | `com.oplusos.systemui.common.feature.FeatureOption` | `<clinit>` | `false` | static | declared false | STATICALLY VERIFIED |
| `com.android.systemui.disable_volume_blur` | n/a | 3.5 | SystemUI | `com.oplusos.systemui.common.feature.FeatureOption` | `n/a` | `n/a` | n/a | declared true, no read site | STATICALLY VERIFIED |
| `com.android.systemui.enable_soa_vfx_in_light_os` | hasAppFeature | 3.1 | SystemUI | `com.oplusos.systemui.common.feature.FeatureOption` | `<clinit>` | `false` | static | declared true | STATICALLY VERIFIED |
| `com.android.systemui.gauss_blur_disabled` | AppFeatureProviderUtils.isFeatureSupport | 3.1 | SystemUI | `com.oplusos.systemui.common.feature.NotificationFeatureOption` | `<clinit>` | `false` | static | declared my_product -> true; blocks Blur.initBlur | STATICALLY VERIFIED |
| `com.android.systemui.light_os` | hasAppFeature | 3.1 | SystemUI | `com.oplusos.systemui.common.feature.FeatureOption` | `<clinit>` | `false` | static | declared -> true | STATICALLY VERIFIED |
| `com.android.systemui.pan_view_gauss_blur_disabled` | AppFeatureProviderUtils.isFeatureSupport | 3.1 | SystemUI | `com.oplusos.systemui.common.feature.NotificationFeatureOption` | `<clinit>` | `false` | static | declared -> true | STATICALLY VERIFIED |
| `com.android.systemui.qs_deform_enable` | n/a | 3.1 | SystemUI | `none (TileDeformOutlineProvider never queries it)` | `n/a` | `n/a` | n/a | declared true but dead | STATICALLY VERIFIED |
| `com.android.systemui.volume_dynamic_blur.enable` | VolumeFeatureOption lazy | 3.5 | SystemUI | `com.oplusos.systemui.common.feature.VolumeFeatureOption` | `isVolumeDynamicBlurEnable` | `false` | lazy | undeclared -> false | STATICALLY VERIFIED |
| `com.oplus.appcompat.texture_effect.Enable` | AppFeatureProviderUtils.getBoolean(...,false) | 3.5 | SystemUI | `com.coui.appcompat.COUIMaterialStateManager` | `updateState$coui_support_effect_release` | `false` | static | UNDECLARED -> false everywhere | STATICALLY VERIFIED |
| `com.oplus.appcompat.texture_effect.Enable` | AppFeatureProviderUtils.getBoolean(...,false) | 3.5 | Launcher | `com.coui.appcompat.COUIMaterialStateManager` | `<clinit>` | `false` | static | UNDECLARED -> false | STATICALLY VERIFIED |
| `com.oplus.appcompat.texture_effect.Enable` | AppFeatureProviderUtils.c(...,false) | 3.4 | UXDesign | `com.coui.appcompat.COUIMaterialStateManager` | `updateState` | `false` | static | UNDECLARED -> false | STATICALLY VERIFIED |
| `com.oplus.appcompat.texture_effect.Enable` | AppFeatureProviderUtils.c(...,false) | 3.4 | ColorfulEngine | `com.coui.appcompat.COUIMaterialStateManager` | `updateState` | `false` | static | UNDECLARED -> false | STATICALLY VERIFIED |
| `com.oplus.appcompat.texture_effect.Enable` | AbstractC0324kl.u(cr, key, "boolean") | 3.1 | SystemUIPlugin | `com.coui.appcompat.a` | `a` | `null->false` | static | UNDECLARED -> false | STATICALLY VERIFIED |
| `com.oplus.blur.support_upgrade_anim_material_blur` | AppFeature | 3.4 | UXDesign | `r0` | `h` | `false` | static | undeclared; anim_level 1/2 still true via OR | STATICALLY VERIFIED |
| `oplus.software.adaptive_smooth_animation` | OplusFeatureConfigManager.hasFeature | 3.3 | oplus-services | `com.android.server.wm.AdaptiveSmoothAnimUtils` | `<clinit>` | `false` | static | declared (my_product + my_stock) -> true | STATICALLY VERIFIED |
| `oplus.software.support_quick_launchapp` | OplusFeatureConfigManager.hasFeature | 3.2 | Launcher | `jj.gdd` | `gdc` | `false` | static | declared -> true | STATICALLY VERIFIED |
| `oplus.software.windowanimaiton.light` | OplusFeatureConfigManager.hasFeature | 3.3 | oplus-services | `com.android.server.wm.OplusWindowAnimationManager` | `isLightOS` | `false` | static | declared -> true; forces cornerRadius 0 | STATICALLY VERIFIED |
| `oplus.software.windowanimaiton.low.end.config` | OplusFeatureConfigManager.hasFeature | 3.3 | oplus-framework | `com.oplus.util.OplusAnimationUtils` | `getPlatformAnimation` | `false` | static | undeclared | STATICALLY VERIFIED |

## Precedence rules established from the files

1. **App features are declared once per feature.** For every gate that matters, the declaring partition is
   unambiguous (`my_product/etc/extension/com.oplus.app-features.xml` for SystemUI, `my_stock/...` for Launcher,
   `my_product/etc/extension/com.oplus.oplus-feature.xml` for `oplus.*` features). `oplus.software.adaptive_smooth_animation`
   is declared on both `my_product` and `my_stock` with the same value, so there is no precedence conflict.
2. **Undeclared features resolve to the caller's default, which is `false` everywhere.** The decisive case is
   `com.oplus.appcompat.texture_effect.Enable`: it is read with default `false` in SystemUI, SystemUIPlugin,
   UXDesign, ColorfulEngine and OplusLauncher, and it is declared nowhere on RMX3943.
3. **`build.prop` duplicates are last-wins.** `ro.oplus.fusionlight` is set `false,false,true` in `my_product/build.prop`
   and `debug.renderengine.graphite` is set `true` at `vendor/build.prop:66` then `false` at `:262`; both effective
   values match the live `getprop` snapshot, which validates the rule.
4. **`ro.*` features and properties outrank `persist.sys.oplus.anim_level`.** `ro.oplus.lightos`,
   `ro.oplus.gaussianlevel` and `oplus.software.windowanimaiton.light` are read unconditionally and are therefore
   immune to any tier change.
5. **Two feature gates are decoys.** `com.android.systemui.qs_deform_enable` (true) and
   `com.android.systemui.disable_volume_blur` (true) are declared but never queried by the code shipped on this build.
