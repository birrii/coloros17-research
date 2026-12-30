# SystemUI, Blur Pipeline & Control Center Catalogue

Synthesized from `RMX3943` (`oplus_dump` + `prop.txt`), `PMX110` (`my_*`), `CPH2767`, `OPLUS_OSSI`, and three ColorOS 17 SystemUI reverse-engineering/modding repos (`SANWU5/c17-statusbar`, `nathanrodrigues2111/matte`, `thedeadunknown/TrueColorOS`).

## 1. ColorOS 17 Native Rendering & Blur Architecture (Verified in `c17-statusbar`)

Decompiled class contracts and hook targets in `c17-statusbar` establish the exact ColorOS 17 SystemUI rendering stack:

| Layer | Observed ColorOS 17 Classes / Methods | Technical Role |
| :--- | :--- | :--- |
| **View Blur Proxy** | `com.oplusos.systemui.common.blurability.ViewBlurProxy`, `drawable.AutoBlurDrawable`, `drawable.MaskBlurDrawable` | Binds per-view blur drawables to QS tiles, notification cards, and headers |
| **Platform Bridge** | `com.oplusos.systemui.common.blurability.platformblur.PlatformBlurHelper` (`ensureBlurDrawable`, `hostView`), `PlatformBlurDrawable` (`blurDrawable`) | Allocates and updates hardware blur drawables and mirror-scale (`0.94f` during motion via `NotificationPlatFormBlurParamsManager.updateMirrorScale`) |
| **PostEffect / AGSL Engine** | `com.oplus.posteffect.BlurDrawable`, `BlurParam` (`getBlurRadius`, `toFloatArray`), `com.oplus.posteffect.manager.BlurDrawableManager` (`sBlendTypeValue`), `com.oplus.posteffect.agsl.DrawableShader`, `BlurDrawableShaderBaseStringKt` (`buildShaderString`), `effects.OpticsEffect`, `effects.GradientStrokeEffect`, `effects.InnerShadowEffect` | Compiles and updates AGSL `RuntimeShader` liquid acrylic optics, multi-blend tinting (`u_multiBlendParams`), gradient contour strokes, and inner shadows |
| **Notification Blur Modes** | `com.oplus.systemui.notification.row.material.NotificationBlurMode` (`UNINITIATED`, `SHADE_LIGHT`, `SHADE_DARK`, `WALLPAPER_A`, `WALLPAPER_B`, `NO_BLUR_LIGHT`, `NO_BLUR_DARK`, `HEADS_UP_MATERIAL_LIGHT`, `HEADS_UP_MATERIAL_DARK`) | Enum separating live glass/wallpaper blur modes from solid `NO_BLUR_*` modes |
| **OPlus Material SDK** | `com.oplus.view.material.OplusMaterialUtil`, `OplusMaterialCornerParams`, `OplusMaterialEdgeParams`, `OplusMaterialShadowParams`, `com.oplus.view.OplusViewBackgroundRenderEffect` | System material corners (`G2`), edges/strokes, and dynamic shadows |
| **QS / Deformation** | `com.oplus.systemui.plugins.qs.OplusQSRootViewComponent`, `OplusQSResizeableTileView`, `TileDeformOutlineProvider`, `OplusQsVerticalSeekBar`, `QSPanelAnimatorManager` | QS expandable tile deformation (`qs_deform_enable`) and panel scroll animations |
| **Tilt-Shift & Lockscreen** | `OplusNotificationTiltShiftBlurContainer`, `OplusPanoramicAodRepository`, `OplusWallpaperAnimControllerImpl` | Lockscreen tilt-shift blur container and panoramic AOD transitions |

## 2. ColorOS 17 SystemUI Debug Properties & Settings Gates

| Mechanism | Key | Values Observed | Consumer & Behavior | Evidence |
| :--- | :--- | :--- | :--- | :--- |
| **SystemUI Debug Prop** | `debug.systemui.gaussblur_level` | `-1` (default), `1` (glass CC blur), `3` (Dark solid cards), `4` (Grey solid), `5` (Light solid), `6` (breaks shade) | Read once at SystemUI startup by `ScrimUtil.DEBUG_LEVEL`; ColorOS 17+ only (`TrueColorOS` & `Matte`) | **VERIFIED** (mod source) / **STRONG EVIDENCE** |
| **SystemUI Debug Prop** | `debug.systemui.anim_level` | `1` | Live Alert blur/animation debug override (`TrueColorOS`) | **VERIFIED** (mod source) |
| **Settings.System** | `system_material_blur_enable` | `1` | Control Center live blur toggle | **VERIFIED** (mod source) |
| **Settings.System** | `animationBlurrySwitch` | `0` / `1` | Wallpaper & Control Center blur switch | **VERIFIED** (mod source) |
| **Settings.System** | `system_material_stroke_enable` | `1` | Enables `GradientStrokeEffect` contour glow | **VERIFIED** (mod source) |

## 3. SystemUI Feature Flags Comparison (`RMX3943` vs `PMX110` vs `CPH2767`)

| Feature Flag | `RMX3943` | `PMX110` | `CPH2767` | Impact |
| :--- | :--- | :--- | :--- | :--- |
| `com.android.systemui.gauss_blur_disabled` | **Declared** | Absent | Absent | Strips SystemUI Gaussian blur on `RMX3943` |
| `com.android.systemui.pan_view_gauss_blur_disabled` | **Declared** | Absent | Absent | Strips notification/QS panel blur |
| `com.android.systemui.disable_volume_blur` | **Declared** | Absent | Absent | Strips volume dialog blur |
| `com.android.systemui.light_os` | **Declared** | Absent | Absent | Activates LightOS fallback paths in SystemUI |
| `com.android.systemui.kg_light_os_level` | `2` | Absent | Absent | Restricts lockscreen complexity |
| `com.android.systemui.apply_light_os_qs_tile` | `false` | Absent | Absent | Suppresses LightOS QS tile skin while `qs_deform_enable=true` |
| `com.android.systemui.qs_deform_enable` | `true` | Absent | Absent | Keeps ColorOS 17 QS tile deformation enabled |
| `com.android.systemui.enable_soa_vfx_in_light_os` | `true` | Absent | Absent | Keeps SOA VFX hooks selectively active in LightOS |
| `com.android.systemui.disable_clock_crop_mix_color` | `true` | Absent | Absent | Disables lockscreen clock dynamic color mixing |
| `com.android.systemui.support_keyguard_widget` | `false` | Absent | Absent | Disables lockscreen widgets on `RMX3943` |
| `com.android.systemui.support_status_bar_chip` | `true` | Absent | Absent | Live capsule/status chip enabled alongside `support_lite_livealert` |
| `com.oplus.systemui.enable_lightfeature_notificationshade` | Absent | `true` | Absent | Full-tier shade optical lighting on `PMX110` |
| `com.oplus.systemui.livealert_effect_light.enable` | Absent | `true` | Absent | Full-tier Live Alert glow on `PMX110` |
| `com.oplus.systemui.panoramic_aod.enable` | Absent | `true` | `true` | Panoramic AOD enabled on AMOLED flagships |
| `com.opus.systemui.disable_qs_list` | `weixinpay,osie,lris` | `weixinpay,osie,lris` | `weixinpay,osie,lris` | Shared QS blacklist across all tiers (note `com.opus.*` typo in stock XML) |
| `oplus.software.systemui.navbar_pick_color` | Absent | `true` | `true` | Dynamic navbar color sampling disabled on `RMX3943` |
