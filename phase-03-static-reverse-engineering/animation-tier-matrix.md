# Animation tier matrix — `persist.sys.oplus.anim_level` 1..4 on RMX3943

Target: realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`
Generated from `research.db` by `scripts/generate_reports.py`; offline static analysis only.

Semantics of the property inside the OPlus UI stack: `1` = A+ (flagship), `2` = A, `3` = B+ (LightOS high), `4` = B (LightOS low). The live snapshot value at acquisition was `3`; the stock build default is `4`.

| Component | Gate / property | 1 (A+) | 2 (A) | 3 (B+) | 4 (B) | Companion requirement | Class.method |
|---|---|---|---|---|---|---|---|
| Activity transitions | `ro.oplus.lightos (platform level)` | _low | _low | _low | _low | platform level always 1 | `OplusAnimationUtils.getPlatformAnimation` |
| Launcher/blur gate | `anim_level + animationBlurrySwitch` | gdi=true (SF blur) | false | false | false | animationBlurrySwitch=1 | `ui.gdg.gdi` |
| Launcher/depth blur | `persist.sys.oplus.anim_level` | OplusBlurManager radius | static blur view | static blur view | static blur view | n/a | `OplusDepthController.setBlur` |
| Launcher/interpolator | `persist.sys.oplus.anim_level` | gdp(0.7,0) | gdp(0.7,0) | gdp(0.5,0) | gdp(0.5,0) | n/a | `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR` |
| Launcher/light gates | `com.android.launcher.light_weight_os` | true | true | true | true | XML feature, tier-independent | `jj.gdd.gde/gdd` |
| Launcher/spring table | `persist.sys.oplus.anim_level` | ta.gdx (250/160, d=0.84) | ta.gdx | ta.gdc (1000/750, d=1.0) | ta.gdc | ui.gdc.gdb() | `ta.gdw.gdw` |
| LiteOS scale factor | `persist.sys.oplus.anim_level` | n/a | n/a | 0.8 | 0.9 | LIGHT_OS only | `LiteOSAnimController.getLowResScaleFactor` |
| NMS/UX boost | `persist.sys.oplus.anim_level` | off | off | on | on | >=3 | `NotificationManagerService.<clinit>` |
| SystemUI/COUIMaterial | `anim_level + texture_effect.Enable` | MATERIAL_BLUR=true, FEATURE=false | BLUR=true, FEATURE=false | disabled (early return) | disabled | stroke_enable=0 | `com.coui.appcompat.COUIMaterialStateManager.updateState` |
| SystemUI/Capsule | `debug.systemui.anim_level > persist` | ==1 blurRadius anim | <=2 smooth icons | no | no | n/a | `com.oplus.systemui.plugins.common.util.a.a()/b()` |
| SystemUI/HWUI backdrop | `persist.sys.oplus.anim_level` | on | on | off | off | RenderNode rejects >2 | `android.graphics.RenderNode.setBackgroundRenderEffect` |
| SystemUI/QS panel animation | `persist.sys.oplus.anim_level` | 2-element animation runs | 2-element animation runs | 2nd element suppressed | 2nd element suppressed | isLowGaussianLevel | `com.oplus.systemui.plugins.qs.animator.QSPanelAnimatorManager.updateTileStatus` |
| SystemUI/ScrimUtil | `persist.sys.oplus.anim_level` | high gaussian, middle-or-high | middle-or-high | low gaussian, BP | low gaussian, B | debug.systemui.gaussblur_level overrides | `com.oplusos.systemui.common.util.ScrimUtil.isHigh/Middle/Low/BP/B` |
| SystemUI/ShellContinuousTransition | `persist.sys.oplus.anim_level` | ENABLE_FULL_SCENE=true | true | true | false | only tier 4 disables | `ShellContinuousTransitionUtils.ENABLE_FULL_SCENE_CONTINUOUS` |
| SystemUI/SpringOverScroller | `persist.sys.oplus.anim_level` | L=2.5 M=2.5 N=0.2 | L=3.8 M=3.4 | L=4.5 M=4.0 N=0.24 | L=4.5 M=4.0 N=0.24 | n/a | `C0604um.SpringOverScroller` |
| SystemUI/ViewBlurManager | `persist.sys.oplus.anim_level` | BlurTypeNon | BlurTypeNon | BlurTypeBlendWallpaper (shade) | BlurTypeNon | gauss_blur_disabled=true | `ViewBlurManager.decideBlurType` |
| SystemUI/Volume panel | `anim_level + volume_dynamic_blur` | PLATFORM backend, spotlight off | PLATFORM, off | SOLID | SOLID | volume_dynamic_blur undeclared | `VolumeMaterialCapability.resolve` |
| SystemUI/corners | `persist.sys.oplus.anim_level` | SMOOTH_ON=true | true | false | false | DEFAULT_G1_WEIGHT != 2.0 | `RoundCornerUtil / OplusSmoothRoundedManager.isSmoothRoundRectOn` |
| SystemUI/notification blur mode | `persist.sys.oplus.anim_level` | NO_BLUR (gauss disabled) | NO_BLUR (gauss disabled) | NO_BLUR (gauss disabled) | NO_BLUR (gauss disabled) | gauss_blur_disabled=true -> isSupported()==false | `com.oplus.systemui.notification.row.material.NotificationMaterialColorExImpl.isSupported` |
| SystemUI/notification colours | `persist.sys.oplus.anim_level` | transparent (0) colours | transparent (0) | transparent unless keyguard material state | opaque (default) | expects a blurred backdrop | `com.oplus.systemui.notification.color.MaterialColorManager.access$shouldSetTransparentColors` |
| WM/AdaptiveSmoothAnim | `persist.sys.oplus.anim_level` | HIGH_PERFORMANCE | HIGH_PERFORMANCE | LIGHT_OS | LIGHT_OS | adaptive_smooth_animation feature | `AdaptiveSmoothAnimUtils.<clinit>` |
| WM/blur support | `ro.oplus.gaussianlevel` | false | false | false | false | gaussian level 1 | `OplusBlurViewUtils.isSupportBlur` |
| WM/corner radius | `oplus.software.windowanimaiton.light` | 0.0f | 0.0f | 0.0f | 0.0f | feature pinned | `OplusWindowAnimationManager.getWindowCornerRadius` |
| WM/popup smooth corner | `persist.sys.oplus.anim_level` | false | false | false | true | >3 | `InternalPopupWindowExtImpl.shouldUseSmoothCorner` |
| WM/scroll spring | `persist.sys.oplus.anim_level` | 1500 | 1500 | 2300 | 2300 | n/a | `SpringScrollHelper.<clinit>` |
| WM/seamless transition | `persist.sys.oplus.anim_level` | A+ config (blur+corners) | A config (dim 0.5) | B+ config (dim 0.5) | disabled | >3 disables | `OplusViewSeamlessTransition.isFeatureEnable` |
| WM/spring slide | `persist.sys.oplus.anim_level` | on | on | off | off | n/a | `AdaptiveSmoothAnimUtils.ENABLE_SPRING_SLIDE_ANIM` |
| WM/view cache | `persist.sys.oplus.anim_level` | disabled | enabled | enabled | enabled | n/a | `OplusViewCacheRusHelper.isDeviceEnableViewCache` |

## Reading the matrix

A row whose four columns are identical is *tier-independent*: it is governed by a `ro.oplus.*` constant or a partition feature, and changing `anim_level` cannot move it. Those rows are the mechanical explanation for mixed-mode rendering at level 1 - half the stack switches, half cannot.
