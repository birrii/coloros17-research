# Dependency graph — inputs, gates and consumers on RMX3943

Target: realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.
Derived from `research.db` (`property_consumers`, `feature_consumers`, `tier_semantics`) and `catalogues/config-symbols.json`. Offline static analysis only.

## 1. Graph (inputs → gates → observable behaviour)

```mermaid
graph TD
  subgraph INPUTS["Configuration inputs (proven values)"]
    P_ANIM["persist.sys.oplus.anim_level<br/>stock 4 / live 3"]
    P_LIGHTOS["ro.oplus.lightos = true"]
    P_GAUSS["ro.oplus.gaussianlevel = 1"]
    P_ANILEVEL["ro.oplus.animationlevel<br/>(unset = 0)"]
    P_BLURSF["ro.surface_flinger.supports_background_blur = 1"]
    F_GAUSS["com.android.systemui.gauss_blur_disabled = true"]
    F_LIGHTOS["com.android.systemui.light_os = true"]
    F_LAUNCHER["com.android.launcher.light_weight_os = true"]
    F_WINANIM["oplus.software.windowanimaiton.light = true"]
    F_TEXTURE["com.oplus.appcompat.texture_effect.Enable<br/>UNDECLARED = false"]
    S_BLUR["Settings.System.system_material_blur_enable = 1"]
    S_STROKE["Settings.System.system_material_stroke_enable = 0"]
    S_ANIMBLUR["Settings.System.animationBlurrySwitch = 1"]
    R_BOOLS["SystemUI res: coui_blur_enable=true,<br/>is_immersive_theme=false"]
  end

  subgraph TIERGATES["Tier gates reading persist.sys.oplus.anim_level"]
    G_RN["RenderNode.setBackgroundRenderEffect<br/>>2 rejected"]
    G_SCRIM["ScrimUtil ANIM_LEVEL<br/>(debug.systemui.gaussblur_level override)"]
    G_COUI["COUIMaterialStateManager<br/>1<=l<3"]
    G_CORNER["OplusSmoothRoundedManager / RoundCornerUtil<br/>l<3"]
    G_ADAPT["AdaptiveSmoothAnimUtils<br/>LIGHT_OS_ANIM_LEVEL = 3|4"]
    G_SEAMLESS["OplusViewSeamlessTransition<br/>>3 disabled"]
    G_NMS["NotificationManagerService.IS_LOW_ANIM_LEVEL<br/>l>=3"]
    G_VCACHE["OplusViewCacheRusHelper<br/>l!=1"]
    G_LAUNCH["Launcher ui.gdg/ui.gdc + spring table"]
    G_VOL["VolumeMaterialCapability"]
  end

  subgraph FIXEDGATES["Tier-independent gates"]
    G_PLATANIM["OplusPlatformLevelUtils.getPlatformAnimationLevel() = 1"]
    G_PLATGAUSS["getPlatformGaussianLevel() = 1"]
    G_BLURSUP["OplusBlurViewUtils.isSupportBlur() = false"]
    G_WMCORNER["OplusWindowAnimationManager.getWindowCornerRadius() = 0.0f"]
    G_LIGHTANIM["isLightEnterRecents / isDisableWallPaperZoomOut / isPagePreviewDisableBlur = true"]
    G_BLURENG["OplusBlurStartable skips Blur.initBlur<br/>PlatformBlurManagerImpl.pauseBlur"]
  end

  subgraph EFFECTS["Observable behaviour"]
    E_HWUI["HWUI backdrop RenderEffect active"]
    E_TRANSPARENT["Material fills transparent"]
    E_COUIBLUR["COUI base blur on, spotlight/stroke off"]
    E_CORNERS["G2 smooth corners on"]
    E_SPRING["Launcher flagship underdamped springs"]
    E_SFBLUR["Launcher requests SF blur radius"]
    E_NOSTATIC["Launcher stops fading static blur view"]
    E_LOWANIM["Window/activity transitions = _low"]
    E_ZEROCORNER["WM corner radius 0.0f"]
    E_LIGHTREC["Recents/folder/wallpaper stay light"]
    E_NOBLUR["Gauss/platform blur paused"]
    E_NOUX["Notification dispatch loses UX boost"]
    E_NOVC["View cache disabled"]
  end

  P_ANIM --> G_RN --> E_HWUI
  P_ANIM --> G_SCRIM --> E_TRANSPARENT
  P_ANIM --> G_COUI
  R_BOOLS --> G_COUI
  S_BLUR --> G_COUI --> E_COUIBLUR
  S_STROKE --> G_COUI
  F_TEXTURE --> G_COUI
  P_ANIM --> G_CORNER --> E_CORNERS
  P_ANIM --> G_ADAPT
  P_ANIM --> G_SEAMLESS
  P_ANIM --> G_NMS --> E_NOUX
  P_ANIM --> G_VCACHE --> E_NOVC
  P_ANIM --> G_LAUNCH
  S_ANIMBLUR --> G_LAUNCH
  G_LAUNCH --> E_SPRING
  G_LAUNCH --> E_SFBLUR
  G_LAUNCH --> E_NOSTATIC
  P_ANIM --> G_VOL
  P_LIGHTOS --> G_PLATANIM --> E_LOWANIM
  P_ANILEVEL --> G_PLATANIM
  P_GAUSS --> G_PLATGAUSS --> G_BLURSUP
  P_BLURSF --> G_BLURSUP
  F_WINANIM --> G_WMCORNER --> E_ZEROCORNER
  F_LAUNCHER --> G_LIGHTANIM --> E_LIGHTREC
  F_GAUSS --> G_BLURENG --> E_NOBLUR
  G_SCRIM --> E_TRANSPARENT
  F_LIGHTOS --> G_SCRIM
```

## 2. Contradictions the graph exposes

| # | Contradiction | Edge pair |
|---|---|---|
| C1 | Transparency is computed for a blur the same process refuses to render | `G_SCRIM → E_TRANSPARENT` vs `F_GAUSS → G_BLURENG → E_NOBLUR` |
| C2 | Launcher asserts realtime blur is supported while the framework asserts it is not | `G_LAUNCH → E_SFBLUR` vs `P_GAUSS → G_PLATGAUSS → G_BLURSUP` |
| C3 | Corners are enabled at framework level while WM still zeroes them | `G_CORNER → E_CORNERS` vs `F_WINANIM → G_WMCORNER → E_ZEROCORNER` |
| C4 | Motion is flagship-grade while window transitions remain low-end | `G_LAUNCH → E_SPRING` vs `G_PLATANIM → E_LOWANIM` |
| C5 | Static blur fallback is dropped exactly where live blur is unavailable | `G_LAUNCH → E_NOSTATIC` vs `G_BLURENG → E_NOBLUR` |
| C6 | Material blur is "on" but its texture half can never be on | `S_BLUR → G_COUI → E_COUIBLUR` vs `F_TEXTURE (false)` |

Each contradiction is an *independently verified* pair of gates; none of them can be resolved by changing
`persist.sys.oplus.anim_level`, because one side of every pair is a `ro.*` constant or a partition feature.

## 3. Depth of the tier property

| Depth | Symbol | Consumers |
|---|---|---|
| 0 (input) | `persist.sys.oplus.anim_level` | — |
| 1 (direct readers) | `ScrimUtil`, `RenderNode`, `COUIMaterialStateManager`, `OplusSmoothRoundedManager`, `AdaptiveSmoothAnimUtils`, `OplusViewSeamlessTransition`, `NotificationManagerService`, `OplusViewCacheRusHelper`, `SpringScrollHelper`, `ActivityOptionsExtImpl`, `InternalPopupWindowExtImpl`, `LocalFloatingToolbarPopupExtImpl`, `OplusOverScrollerRUSHelper`, `ui.gdg`, `RoundCornerUtil`, `VolumeMaterialCapability`, `ShellContinuousTransitionUtils`, `OplusShellStartingWindowUtils`, `Capsule util`, `NotificationMaterialColorExImpl`, `QSPanelAnimatorManager` | 21 symbols (18 `property_consumers` rows, some aggregating helper methods) |
| 2 (derived flags) | `ui.gdc.*`, `MaterialColorManager`, `ViewBlurManager`, `ScrimControllerExImp`, `ScrimBlurStateUtilsExImpl`, `VolumeMaterialCapability.paintBackend`, `OplusDepthController` | 7 |
| 3 (visible behaviour) | shade scrim/transparency, notification cards, QS panel, volume panel, recents/app open-close, rotation, popup windows, notification dispatch latency | — |

## 4. What is *not* in the graph (deliberately)

* `sys.oplus.*` (4 properties): no producer, no consumer — inert.
* `debug.renderengine.graphite`: no consumer; SF reads different keys.
* ComposeUni / UniRender: forced off by `GlobalUniRenderRUSHelper` (no `sys_global_uni_render_list.xml`).
* `com.android.systemui.qs_deform_enable`, `com.android.systemui.disable_volume_blur`, `ro.oplus.display.disable.volume_blur`: declared but unread.
* Any GPU/frame-rate explanation: no static evidence supports it, and the prompt forbids inferring runtime starvation from property values.
