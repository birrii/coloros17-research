# Caching & Invalidation Matrix

**Target firmware:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.

Most LightOS gates are **cached statically once** in `<clinit>` or `<init>`, meaning live property or `app_feature` edits do **not** take effect uniformly across running processes.

---

## 1. Static / Process-Lifetime Cached Readers (Require Process Restart or Reboot)

| Scope / Restart Required | Class & Method | Cached Identifier(s) | Storage / Mechanism | Evidence |
|---|---|---|---|---|
| **Boot / `system_server`** | `com.android.server.wm.AdaptiveSmoothAnimUtils.<clinit>` | `persist.sys.oplus.anim_level`, `oplus.software.adaptive_smooth_animation` | Static field `S_ANIMATION_LEVEL` | `VERIFIED` (`F-3.3-04`) |
| **Boot / `system_server`** | `com.android.server.notification.NotificationManagerService.<clinit>` | `persist.sys.oplus.anim_level` | Static boolean `IS_LOW_ANIM_LEVEL` | `VERIFIED` (`F-3.3-05`) |
| **Boot / `system_server`** | `com.android.server.wm.viewcache.OplusViewCacheRusHelper.<clinit>` | `persist.sys.oplus.anim_level` | Static `sAnimationLevel` | `VERIFIED` (`F-3.3-09`) |
| **Boot / `system_server`** | `com.android.server.wm.OplusWindowAnimationManager.isLightOS` | `oplus.software.windowanimaiton.light` | Static | `VERIFIED` (`F-3.3-08`) |
| **Boot / `system_server`** | `com.android.server.wm.CrossDeviceService.<clinit>` | `ro.oplus.ltw.ability_level` | Static | `VERIFIED` (`F-3.3-13`) |
| **Boot / `system_server`** | `com.android.server.wm.GlobalUniRenderRUSHelper` | `sys_global_uni_render_list.xml` (absent) | Boot + RUS update (`resetOldProp`) | `VERIFIED` (`F-3.3-14`) |
| **Per `SystemUI` process** | `com.oplusos.systemui.common.util.ScrimUtil.<clinit>` | `debug.systemui.gaussblur_level`, `persist.sys.oplus.anim_level`, `ro.oplus.4gb_device` | Static fields | `VERIFIED` (`F-3.1-01/02`) |
| **Per `SystemUI` process** | `com.oplusos.systemui.common.feature.FeatureOption.<clinit>` | `ro.oplus.os_type`, `com.android.systemui.light_os`, `apply_light_os_qs_tile`, `enable_soa_vfx_in_light_os` | Static fields | `VERIFIED` (`F-3.3-12`) |
| **Per `SystemUI` process** | `com.oplusos.systemui.common.feature.NotificationFeatureOption.<clinit>` | `gauss_blur_disabled`, `pan_view_gauss_blur_disabled` | Static fields | `VERIFIED` (`F-3.1-03/05/06/11`) |
| **Per `SystemUI` process** | `com.oplus.systemui.plugins.qs.animator.QSPanelAnimatorManager.<init>` | `persist.sys.oplus.anim_level` (via `ScrimUtil`) | Cached `isLowGaussianLevel` field | `VERIFIED` (`F-3.1-12`) |
| **Per `SystemUIPlugin` load** | `com.oplus.systemui.plugins.common.util.a.<clinit>` | `debug.systemui.anim_level`, `persist.sys.oplus.anim_level` | Static | `VERIFIED` (`F-3.1-10`) |
| **Per `OplusLauncher` process** | `ui.gdg.gda` | `persist.sys.oplus.anim_level` | Static, once per Launcher process | `VERIFIED` (`F-3.2-01`) |
| **Per `OplusLauncher` process** | `jj.gdd.gde` / `jj.gdd.gdd` / `jj.gdd.gdc` / `AppFeatureUtils.isRLMDevice` | `light_weight_os`, `OVERLAY_DISABLED`, `support_quick_launchapp`, `device_rm` | Static | `VERIFIED` (`F-3.2-03/05`) |
| **Per process (COUI)** | `com.coui.appcompat.COUIMaterialStateManager` (SystemUI, Launcher, UXDesign, ColorfulEngine) & `com.coui.appcompat.a.a` (SystemUIPlugin) | `persist.sys.oplus.anim_level` (`sCurrentAnimLevel`), `com.oplus.appcompat.texture_effect.Enable` | Static fields | `VERIFIED` (`F-3.5-01`) |
| **Per process (COUI/FW)** | `com.coui.appcompat.roundcorner.RoundCornerUtil`, `com.oplus.view.OplusSmoothRoundedManager` | `persist.sys.oplus.anim_level`, `persist.sys.oplus.upgrade_anim_level` | Static (`sIsSmoothOn` / `SMOOTH_ON`) | `VERIFIED` (`F-3.1-09`, `F-3.3-06`) |
| **Per process (FW)** | `com.oplus.util.OplusPlatformLevelUtils.<clinit>` | `ro.oplus.animationlevel`, `ro.oplus.lightos`, `ro.oplus.gaussianlevel` | Static (underlying props are `ro.*` immutable anyway) | `VERIFIED` (`F-3.3-02/03`) |
| **Per process (FW)** | `android.app.ActivityOptionsExtImpl.<clinit>` | `persist.sys.oplus.anim_level` | Static `ENABLE_SHORTCUT_CONTINUOUS` | `VERIFIED` (`property-consumers.md`) |
| **Lazy (cached on first call)** | `com.oplusos.systemui.common.feature.VolumeFeatureOption.isVolumeDynamicBlurEnable` | `com.android.systemui.volume_dynamic_blur.enable` | Lazy static | `VERIFIED` (`F-3.5-04`) |

---

## 2. Dynamic / Uncached Readers (No Process Restart Required for That Specific Gate)

| Class & Method | Identifier(s) Read | Timing | Evidence |
|---|---|---|---|
| `android.graphics.RenderNode.setBackgroundRenderEffect` | `persist.sys.oplus.anim_level` | Dynamic per call | `VERIFIED` (`F-3.3-01`) |
| `com.android.server.wm.OplusViewSeamlessTransition.isFeatureEnable` | `persist.sys.oplus.anim_level` | Dynamic per call | `VERIFIED` (`F-3.3-10`) |
| `com.android.internal.policy.InternalPopupWindowExtImpl.shouldUseSmoothCorner` | `persist.sys.oplus.anim_level` | Dynamic per call | `VERIFIED` (`property-consumers.md`) |
| `com.android.server.wm.floathandle.OplusBlurViewUtils.getGaussianLevelSupport` | `ro.oplus.gaussianlevel` (via `OplusPlatformLevelUtils` — immutable anyway) | Per call wrapper over static `ro.*` | `VERIFIED` (`F-3.3-07`) |
| `com.oplus.systemui.volume.utils.material.VolumeMaterialCapability.resolve` | `persist.sys.oplus.anim_level` (via `ScrimUtil` — static!) + `VolumeFeatureOption` (lazy) | Re-evaluates per panel inflation using cached inputs | `VERIFIED` (`F-3.5-04`) |
| `ta.gdw.gdw` | `ui.gdc` (derived from cached `ui.gdg.gda`) | Per animation using cached tier | `VERIFIED` (`F-3.2-04`) |
| `com.oplus.systemui.panelanimation.platformblur.PlatformBlurManagerImpl.updatePlatformBlurState` | `isGaussBlurDisabled()` (cached!) | Per call using cached flag | `VERIFIED` (`F-3.1-06`) |
| `com.oplus.systemui.notification.row.material.NotificationMaterialColorExImpl.isSupported` | `isGaussBlurDisabled()` (cached!) + `isMiddleOrHigh` (cached!) | Per call using cached flags | `VERIFIED` (`F-3.1-11`) |

---

## 3. Split-Brain Risk After Live Property Changes

Because `RenderNode.setBackgroundRenderEffect` and `OplusViewSeamlessTransition` read `persist.sys.oplus.anim_level` **dynamically**, while `system_server` (`AdaptiveSmoothAnimUtils`, `NotificationManagerService`, `OplusViewCacheRusHelper`), `SystemUI` (`ScrimUtil`, `COUIMaterialStateManager`, `RoundCornerUtil`), and `OplusLauncher` (`ui.gdg.gda`) **cache it statically**, changing `persist.sys.oplus.anim_level` at runtime without rebooting creates **cross-process split-brain state** where different subsystems operate at different tier numbers simultaneously.
