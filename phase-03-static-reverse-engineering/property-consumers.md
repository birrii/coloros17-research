# Property consumer / producer map

Target: realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`
Generated from `research.db` by `scripts/generate_reports.py`; offline static analysis only.

Every row is a static read site (`consumer`) or a static write site (`producer`). `role = consumer` with `class_name = none` means the property has **no** reader in any acquired artifact.

| Property | Role | WS | Artifact | Class | Method | Default | Caching | Condition / effect | Confidence |
|---|---|---|---|---|---|---|---|---|---|
| `debug.renderengine.graphite` | consumer | 3.4 | `n/a` | `none (surfaceflinger reads vendor.debug.sf.renderengine.backend)` | `n/a` | `false` | n/a | no consumer | STATICALLY VERIFIED |
| `debug.sf.disable_backpressure` | producer | 3.5 | `config` | `vendor/build.prop:173 + my_product/build.prop:199` | `n/a` | `1` | boot | native consumer (SF) | STATICALLY VERIFIED |
| `debug.systemui.anim_level` | consumer | 3.1 | `SystemUIPlugin` | `com.oplus.systemui.plugins.common.util.a` | `<clinit>` | `-1` | static, once | capsule blur ==1 override | STATICALLY VERIFIED |
| `debug.systemui.gaussblur_level` | consumer | 3.1 | `SystemUI` | `com.oplusos.systemui.common.util.ScrimUtil` | `<clinit>` | `-1` | static, once | DEBUG_LEVEL overrides anim level for gauss helpers | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | producer | 3.5 | `config` | `my_product/build.prop:250` | `n/a` | `4` | boot | stock default = 4 | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | producer | 3.5 | `config` | `getprop.txt:1489` | `n/a` | `3` | runtime snapshot | live value at acquisition = 3 | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.1 | `SystemUI` | `com.oplusos.systemui.common.util.ScrimUtil` | `<clinit>` | `-1` | static, once per SystemUI process | DEBUG_LEVEL(-1) overrides; else ANIM_LEVEL; else platformGaussianLevel | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.1 | `SystemUI` | `com.oplus.systemui.panelanimation.platformblur.PlatformBlurManagerImpl` | `updatePlatformBlurState` | `n/a` | per call | isGaussBlurDisabled() -> pauseBlur | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.1 | `SystemUI` | `com.oplus.systemui.notification.row.material.NotificationMaterialColorExImpl` | `isSupported` | `n/a` | per call | gauss_blur_disabled -> false; else isMiddleOrHigh | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.1 | `SystemUI` | `com.oplus.systemui.plugins.qs.animator.QSPanelAnimatorManager` | `<init>` | `-1` | static, once | isLowGaussianLevel: >=3 suppresses 2nd element | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.1 | `SystemUI` | `com.coui.appcompat.COUIMaterialStateManager` | `getAnimLevelVersion` | `-1` | static field sCurrentAnimLevel | 1 <= l < 3 => material eligible | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.1 | `SystemUI` | `com.coui.appcompat.roundcorner.RoundCornerUtil` | `isSmoothRoundRectOn` | `3` | static | l < 3 -> SMOOTH_ON | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.2 | `Launcher` | `ui.gdg` | `gda` | `-1` | static, once per launcher process | SEPARATE_SOFT==24749 && 8GiB -> 2 | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.2 | `Launcher` | `ui.gdc` | `gdf/gdg/gdd/gdc/gdb/gde/gdh` | `n/a` | derived from ui.gdg | tier equality helpers | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.2 | `Launcher` | `ta.gdw` | `gdw` | `n/a` | per animation | spring table ta.gdc vs ta.gdx | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.3 | `framework` | `android.graphics.RenderNode` | `setBackgroundRenderEffect` | `-1` | dynamic per call | > 2 -> reject | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.3 | `oplus-services` | `com.android.server.wm.AdaptiveSmoothAnimUtils` | `<clinit>` | `0` | static, system_server boot | 3\|\|4 -> LIGHT_OS_ANIM_LEVEL | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.3 | `services` | `com.android.server.notification.NotificationManagerService` | `<clinit>` | `-1` | static | >= 3 -> IS_LOW_ANIM_LEVEL | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.3 | `oplus-framework` | `com.oplus.view.OplusSmoothRoundedManager` | `<clinit>` | `3` | static | < 3 -> SMOOTH_ON | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.3 | `oplus-services` | `com.android.server.wm.viewcache.OplusViewCacheRusHelper` | `<clinit>` | `0` | static | == 2\|\|3\|\|4 -> view cache | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.3 | `oplus-services` | `com.android.server.wm.OplusViewSeamlessTransition` | `isFeatureEnable` | `-1` | dynamic | > 3 -> disabled | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.3 | `oplus-framework` | `android.app.ActivityOptionsExtImpl` | `<clinit>` | `0` | static | == 1\|\|2 -> ENABLE_SHORTCUT_CONTINUOUS | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.3 | `oplus-framework` | `com.android.internal.policy.InternalPopupWindowExtImpl` | `shouldUseSmoothCorner` | `-1` | dynamic | > 3 -> true | STATICALLY VERIFIED |
| `persist.sys.oplus.anim_level` | consumer | 3.5 | `SystemUI` | `com.oplus.systemui.volume.utils.material.VolumeMaterialCapability` | `resolve` | `n/a` | per panel inflation | 1\|\|2 -> PLATFORM backend | STATICALLY VERIFIED |
| `persist.sys.unirender.composeuni.enable` | consumer | 3.3 | `oplus-services` | `com.android.server.wm.GlobalUniRenderRUSHelper` | `resetOldProp/updateUniRenderFunSwitch` | `false` | boot + RUS update | no XML -> resetOldProp sets false | STATICALLY VERIFIED |
| `ro.oplus.4gb_device` | consumer | 3.3 | `SystemUI` | `com.oplusos.systemui.common.util.ScrimUtil` | `<clinit>` | `false` | static | IS_4GB_DEVICE flag | STATICALLY VERIFIED |
| `ro.oplus.animationlevel` | producer | 3.5 | `config` | `not set anywhere` | `n/a` | `0` | n/a | unset -> fallback path | STATICALLY VERIFIED |
| `ro.oplus.bufferqueue.count_minus1` | producer | 3.5 | `config` | `my_product/build.prop:196` | `n/a` | `1` | boot | native consumer | STATICALLY VERIFIED |
| `ro.oplus.display.disable.volume_blur` | consumer | 3.5 | `n/a` | `none` | `n/a` | `1` | n/a | dangling producer | UNVERIFIED |
| `ro.oplus.fusionlight` | consumer | 3.3 | `oplus-services` | `com.android.server.display.feature.stat.OplusEventTracker` | `report(stat)` | `false` | per event | display/sensor feature statistics only | STATICALLY VERIFIED |
| `ro.oplus.gaussianlevel` | consumer | 3.3 | `oplus-framework` | `com.oplus.util.OplusPlatformLevelUtils` | `<clinit>` | `0` | static | 1 -> gaussian level 1 | STATICALLY VERIFIED |
| `ro.oplus.gaussianlevel` | consumer | 3.3 | `oplus-services` | `com.android.server.wm.floathandle.OplusBlurViewUtils` | `getGaussianLevelSupport` | `n/a` | per call | level != 1 -> support | STATICALLY VERIFIED |
| `ro.oplus.lightos` | consumer | 3.3 | `oplus-framework` | `com.oplus.util.OplusPlatformLevelUtils` | `<clinit>` | `false` | static | true -> platform anim level 1 | STATICALLY VERIFIED |
| `ro.oplus.ltw.ability_level` | consumer | 3.3 | `oplus-services` | `com.android.server.wm.CrossDeviceService` | `<clinit>` | `n/a` | static | cross-device capability only | STATICALLY VERIFIED |
| `ro.oplus.os_type` | consumer | 3.3 | `SystemUI` | `com.oplusos.systemui.common.feature.FeatureOption` | `<clinit> (light_base checks)` | `n/a` | static | == light_base; light_low -> false | STATICALLY VERIFIED |
| `sys.oplus.anim_level` | consumer | 3.3 | `n/a` | `none` | `n/a` | `1` | n/a | 0 consumers in all decompiled trees | STATICALLY VERIFIED |
| `sys.oplus.blur.level` | consumer | 3.3 | `n/a` | `none` | `n/a` | `3` | n/a | 0 consumers | STATICALLY VERIFIED |
| `sys.oplus.device_level` | consumer | 3.3 | `n/a` | `none` | `n/a` | `3` | n/a | 0 consumers | STATICALLY VERIFIED |
| `sys.oplus.high_end_device` | consumer | 3.3 | `n/a` | `none` | `n/a` | `true` | n/a | 0 consumers | STATICALLY VERIFIED |
| `sys.unirender.com.android.launcher.enable` | producer | 3.3 | `oplus-services` | `com.android.server.wm.GlobalUniRenderRUSHelper` | `resetOldProp` | `0` | boot | forced 0 without RUS list | STATICALLY VERIFIED |
| `sys.unirender.composeuni.boot` | consumer | 3.3 | `framework` | `android.widget.Magnifier` | `-` | `false` | per call | read with sys.altair.composeuni.boot fallback | STATICALLY VERIFIED |

## Notes

* `persist.sys.oplus.anim_level` has 18 verified consumer rows (several rows aggregate helper methods, e.g. the `ui.gdc` row covers seven tier helpers) across SystemUI, SystemUIPlugin, OplusLauncher, framework, services, oplus-framework, oplus-services and the COUI libraries, plus 2 producers (stock `build.prop` = 4, live `getprop` = 3). It is the only tier property with real consumers.
* `sys.oplus.anim_level`, `sys.oplus.blur.level`, `sys.oplus.device_level` and `sys.oplus.high_end_device` have **zero** consumers and **zero** producers: they exist only in the `getprop` snapshot and must not be used to explain any behaviour.
* `ro.oplus.lightos=true` collapses the platform animation level to `1` for the whole device lifetime, which is why activity transitions are always the `_low` variant.
* `ro.oplus.gaussianlevel=1` collapses the platform gaussian level to `1`, which makes the framework blur-support gate `OplusBlurViewUtils.isSupportBlur()` false at every tier.
