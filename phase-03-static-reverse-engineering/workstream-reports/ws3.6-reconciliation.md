# Workstream 3.6 — Cross-Workstream Reconciliation

**Scope:** reconcile WS 3.1 (SystemUI), 3.2 (OplusLauncher), 3.3 (framework/services), 3.4 (material/graphics/native) and 3.5 (resources/overlays/config) into a single evidence-backed execution graph, record every conclusion that had to be revised, and state the consolidated answer.
**Everything below is offline static analysis** of the acquired `dump/` baseline; no device interaction.

---

## 1. Revisions to earlier workstreams (explicit backtracking log)

| # | Earlier statement | Correction after reconciliation | Impact |
|---|---|---|---|
| R1 | WS 3.2 §2.1 left open: *"`ui.gdg.gdb(context) == 3` in `OplusLauncherAppTransitionHelper:4858` must be checked in WS 3.3"* | `ui.gdg.gdb(ctx)` → `OplusPlatformLevelUtils.getPlatformAnimationLevel()`. WS 3.3 §3.2 proved it returns **1** on RMX3943 (`ro.oplus.animationlevel` unset → `IS_LIGHT_OS`). The `== 3` branch is **dead code on this device** | Icon-alpha threshold always takes the non-`3` path; no tier-3 behaviour exists in launcher icon transitions |
| R2 | WS 3.2 §3 items 1–2 (open) | Resolved by WS 3.3 §3.2 / §2.1: `OplusPlatformLevelUtils` never reads `persist.sys.oplus.anim_level`; `sys.oplus.*` has zero consumers (WS 3.3 §2.1) | Platform level is a **constant 1/1** on this device; every tier-sensitive difference comes from `persist.sys.oplus.anim_level` reads elsewhere |
| R3 | WS 3.4 §2.1: *"`COUIMaterialStateManager`'s animation-level gate (`1 <= 1 < 3`) unlocks … still requires `system_material_blur_enable`, `stroke_enable`, `coui_blur_enable`, `!is_immersive_theme` and AppFeature `texture_effect.Enable`"* (implied all-or-nothing) | WS 3.5 §2 measured the actual code: the predicate is **not** a conjunction. `MATERIAL_BLUR_ENABLE = themeOk && settings(blur)`, while `MATERIAL_FEATURE_ENABLE = AppFeature(texture_effect.Enable, false)` is a **separate** flag that only gates spotlight (flag 4) and caustic shadow (flag 8) | At `anim_level=1` the material stack is **partially** on: base blur on, decorative texture off. This is the single most important refinement of the whole phase |
| R4 | Handoff §2.4 recorded the UXDesign SHA-256 as `4cc58c908f2081fa148136d8446a7b319bdac2f36123799df6cad5610b5d1b3` | The authoritative `dump/metadata/checksums.sha256` value is `4cc58c908f2081fa148136d8446a7b**7319**bdac2f36123799df6cad5610b5d1b3` (the handoff copy lost the `7319` chunk). `ws3.4-material-graphics.md` line 15 rewritten | Prevents an unreproducible hash in the evidence ledger |
| R5 | WS 3.1 §3 note that `qs_deform_enable` is *absent from code* | WS 3.5 confirms it is **declared `true`** in `my_product/.../com.oplus.app-features.xml:17` yet still never queried; QS deformation is unconditional | Feature is a decoy: it cannot be used to explain or fix deformation behaviour |
| R6 | Implied assumption (WS 3.2/3.4) that a SurfaceFlinger blur request from Launcher will be honoured | WS 3.6 §2 / WS 3.3 §3.7: the *framework* blur support gate `OplusBlurViewUtils.isSupportBlur()` is **hard-false** on this device (`ro.oplus.gaussianlevel=1` → `getGaussianLevelSupport()==false`), while *Launcher's own* gate `ui.gdg.gdi()` becomes **true** at `anim_level=1`. Two independent gates disagree | Explains "requested but missing" blur: one component asserts support, another denies it |
| R7 | WS 3.1 §2 stated that `MaterialColorManager` zeroes fills "whenever `isMiddleOrHighAnimLevel` (`anim_level <= 2`)" | Re-read from smali (`access$shouldSetTransparentColors`): tiers 1/2 return `true`; tier 3 also returns `true` when `!ViewBlurManager.isKeyguardMaterialColorState()`; tier 4 returns `false`. Transparency is therefore shared with tier 3 — the difference is that tier 3 keeps a `WallpaperBlurDrawable` underneath it while tier 1 has none (WS 3.1 §2, `ScrimControllerExImp`) | Sharpens the primary chain: it is *transparent with no backdrop*, not *transparent* alone, that distinguishes level 1 from level 3 |

---

## 2. Consolidated per-component tier semantics

`persist.sys.oplus.anim_level` semantics inside the OPlus UI stack: `1 = A+ (flagship)`, `2 = A`, `3 = B+ (LightOS high)`, `4 = B (LightOS low)`.
Everything marked **bold** differs from level `3` (the live snapshot value).

| Component / gate | 1 | 2 | 3 | 4 | Evidence |
|---|---|---|---|---|---|---|
| `RenderNode.setBackgroundRenderEffect` (HWUI backdrop) | **on** | **on** | off | off | WS 3.3 §3.1 |
| `ScrimUtil.isHighGaussianLevel` | **true** | false | false | false | WS 3.1 §1 |
| `ScrimUtil.isMiddleOrHighAnimLevel` | **true** | **true** | false | false | WS 3.1 §1 |
| `ScrimUtil.isLowGaussianLevel` | false | false | true | true | WS 3.1 §1 |
| `ScrimUtil.isBPAnimLevel` / `isBAnimLevel` | false | false | BP **true** | B **true** | WS 3.1 §1 |
| `ViewBlurManager.decideBlurType` (shade) | **Non** | **Non** | **BlendWallpaper** | **Non** | WS 3.1 §2 |
| `OplusBlurStartable` → `Blur.initBlur` | **skipped** (`gauss_blur_disabled`) | **skipped** | **skipped** | **skipped** | WS 3.1 §2 |
| `COUIMaterialStateManager.isLowAnimationLevel` | false | false | **true** | **true** | WS 3.5 §2 |
| `MATERIAL_BLUR_ENABLE` / `WINDOW_BACKGROUND_BLUR_ENABLE` | **true** | **true** | false | false | WS 3.5 §2 |
| `MATERIAL_FEATURE_ENABLE` (`texture_effect.Enable`) | **false** (undeclared) | false | false | false | WS 3.5 §2 |
| `RoundCornerUtil.isSmoothRoundRectOn` / `OplusSmoothRoundedManager.SMOOTH_ON` | **true** | **true** | false | false | WS 3.1 §3 / WS 3.3 §3.5 |
| `OplusWindowAnimationManager.getWindowCornerRadius` | **0.0f** | **0.0f** | **0.0f** | **0.0f** (feature `windowanimaiton.light`) | WS 3.3 §3.8 |
| Activity/window slide animations (`OplusAnimationUtils`) | **`_low`** | **`_low`** | **`_low`** | **`_low`** (platformLevel==1) | WS 3.5 §4 |
| `CustomRectFSpringAnim` spring table | **`ta.gdx`** (160/250, d=0.84) | **`ta.gdx`** | `ta.gdc` (750/1000, d=1.0) | `ta.gdc` | WS 3.2 §2.2 |
| `ui.gdg.gdi()` (Launcher SF-blur gate) | **true** | false | false | false | WS 3.2 §1.1 |
| `OplusDepthController.setBlur` | **SF blur radius** | static blur view | static blur view | static blur view | WS 3.2 §2.3 |
| `isLightEnterRecentsAnimation` / `isLightFolderAnimation` / `isDisableWallPaperZoomOut` / `isPagePrevewDisableBlur` | **true** | **true** | **true** | **true** (`light_weight_os`) | WS 3.2 §1.2 |
| `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` | **false** | **false** | true | true | WS 3.3 §3.3 |
| `ENABLE_SPRING_SLIDE_ANIM` | **true** | **true** | false | false | WS 3.3 §3.3 |
| `OplusViewSeamlessTransition` (A+ blur + smooth corners) | **A+ config** | A config | B+ config | **disabled** | WS 3.3 §3.6 |
| `InternalPopupWindowExtImpl.shouldUseSmoothCorner` | false | false | false | **true** | WS 3.3 §3.7 |
| `SpringScrollHelper` stiffness | **1500** | **1500** | 2300 | 2300 | WS 3.3 §3.7 |
| `OplusViewCacheRusHelper.isDeviceEnableViewCache` | **false** | true | true | true | WS 3.3 §3.7 |
| `NotificationManagerService.IS_LOW_ANIM_LEVEL` (UX boost) | **false** | **false** | true | true | WS 3.3 §3.4 |
| `LiteOSAnimController.getLowResScaleFactor` | – | – | **0.8** | **0.9** | WS 3.3 §2.4 |
| Volume panel `paintBackend` | **PLATFORM** | **PLATFORM** | SOLID | SOLID | WS 3.5 §5.1 |

---

## 3. Unified causal chains for "level 1 looks brocken"

### 3.1 SystemUI shader / notification shade (primary visual break)
1. `com.oplus.systemui.notification.color.MaterialColorManager.access$shouldSetTransparentColors()` returns `true` at levels 1–2 (`isMiddleOrHighAnimLevel`), and its caller sets `setCurrentMaterialColor(0)` / `currentCapsuleMaterialColor = 0` / `currentButtonMaterialColor = 0` (WS 3.1 §2, WS 3.6 R7). The shade is drawn transparent on purpose, expecting a blurred backdrop.
2. The same tier flips `ScrimControllerExImp` from `WallpaperBlurDrawable` to `AutoBlurDrawable`, and `ScrimBlurStateUtilsExImpl` into `BlurTypePlatformStatic` (WS 3.1 §2).
3. But `GaussBlurUtils.isGaussBlurDisable()` is **true** unconditionally (`com.android.systemui.gauss_blur_disabled` declared in `my_product`), so `OplusBlurStartable` never runs `Blur.initBlur`, `PlatformBlurManagerImpl` pauses blur, and `ViewBlurManager` falls back to `BlurTypeNon` (WS 3.1 §2).
4. COUI material blur cannot compensate: at level 1 `MATERIAL_BLUR_ENABLE=true` **but** the texture/spotlight half is `false` and `stroke_enable=0` (WS 3.5 §2).
**Result:** transparent shade over unblurred, untextured background — the classic "washed out / half-rendered" look. None of the four steps can be fixed by the other three; the gates are in four different packages.

### 3.2 Launcher gesture / recents (the "level 1 is worse than 3" paradox)
At `anim_level=1` the launcher simultaneously:
- switches to the **flagship underdamped** spring table (`ta.gdx`, close spring `160/250`, damping `0.84`, alpha delay `110–140 ms`) and flips `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR` to `gdp(0.7, 0.0)` (WS 3.2 §2.2), **and**
- keeps every `light_weight_os` degradation (`isLightEnterRecentsAnimation`, `isDisableWallPaperZoomOut`, `isPagePrevewDisableBlur` = true), **and**
- starts requesting SurfaceFlinger blur (`OplusDepthController` → `OplusBlurManager.setBackgroundBlurRadius`) while `OplusStaticBlurView` is no longer faded in (WS 3.2 §2.3), **and**
- window/activity transitions remain the `_low` 162–283 ms vocabulary (WS 3.5 §4).

So a 250 ms light-weight recents motion is driven by a damped 160/250 spring designed for the flagship 350 ms vocabulary, over a background that no longer receives the static blur it had at level 3, while the framework's own blur gate (`OplusBlurViewUtils.isSupportBlur`) still returns `false`. **Mismatch by construction, not by GPU load.**

### 3.3 WindowManager / activity transitions
`AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` flips `false` at level 1, so `LiteOSAnimController` returns to `DEFAULT`, `DimmerExtImpl` stops skipping dim over starting surfaces, `ENABLE_SPRING_SLIDE_ANIM` becomes `true`, and `ENABLE_FULL_SCENE_CONTINUOUS` stays `true` (it is only false at 4). Meanwhile `OplusWindowAnimationManager` keeps forcing `cornerRadius=0.0f` and light rotation because `oplus.software.windowanimaiton.light` is declared — a **feature that cannot be turned off by `anim_level`**. Corner geometry is therefore still disabled while every other layer has moved to A+ geometry (`OplusSmoothRoundedManager.SMOOTH_ON=true`). Two contradictory corner authorities in the same frame.

---

## 4. Dependency graph (edges = "reads / gates")

```
ro.oplus.lightos (=true) ──> OplusPlatformLevelUtils.getPlatformAnimationLevel() = 1
                                  ├─> OplusAnimationUtils.getPlatformAnimation() -> *_low anims (all tiers)
                                  └─> OplusBlurViewUtils.isSupportBlur() = false (all tiers)

persist.sys.oplus.anim_level ──> ScrimUtil.<clinit> (with debug.systemui.gaussblur_level override)
   │                              ├─> MaterialColorManager (transparent fills at <=2, and at 3 unless keyguard material state)
   │                              ├─> ScrimControllerExImp / ScrimBlurStateUtilsExImpl
   │                              ├─> ViewBlurManager.decideBlurType
   │                              └─> VolumeMaterialCapability (platForm vs solid)
   ├─> RenderNode.setBackgroundRenderEffect (HWUI, >2 rejected)
   ├─> COUIMaterialStateManager (1<=l<3) -> MATERIAL_BLUR_ENABLE / WINDOW_BACKGROUND_BLUR
   ├─> RoundCornerUtil / OplusSmoothRoundedManager.SMOOTH_ON
   ├─> AdaptiveSmoothAnimUtils / LIGHT_OS_ANIM_LEVEL / SPRING_SLIDE
   ├─> OplusViewSeamlessTransition (+ RemoteManager, SpringConfigFactory)
   ├─> NotificationManagerService.IS_LOW_ANIM_LEVEL (UX binder boost)
   ├─> OplusViewCacheRusHelper (cache off at 1)
   └─> Launcher: ui.gdg.gda/gdg/gdf/gdi/gdj + ui.gdc.* + CustomRectFSpringAnim table

ro.oplus.gaussianlevel (=1) ──> getPlatformGaussianLevel() = 1 ──> getGaussianLevelSupport() = false
ro.oplus.4gb_device (=false) ──> ScrimUtil.IS_4GB_DEVICE

com.android.systemui.gauss_blur_disabled (=true) ──> GaussBlurUtils.isGaussBlurDisabled()
   ├─> OplusBlurStartable (skips Blur.initBlur)
   ├─> Pl atformBlurManagerImpl.pauseBlur / useMotionBlur=false
   └─> ViewBlurManager -> BlurTypeNon

com.oplus.appcompat.texture_effect.Enable (UNDECLARED -> false)
   └─> MATERIAL_FEATURE_ENABLE -> spotlight (flag 4) + caustic shadow (flag 8) off
       (consumers: VolumeMaterialCapability, QS media panels, SystemUI/UXDesign/ColorfulEngine/Launcher COUI)

settings_system: system_material_blur_enable=1, system_material_stroke_enable=0,
                 animationBlurrySwitch=1, system_material_blur_changed_by_user=1
   └─> OplusBlurProperties.mSysAnimBlurSwitchEnable (launcher gdi), MATERIAL_*

com.android.launcher.light_weight_os (=true, my_stock)
   └─> jj.gdd.gde/gdd -> light recents/folder/wallpaper/preview gates (all tiers)
com.android.launcher.device_rm (=true) -> isRLMDevie -> disables home_gesture_light_animation
```

---

## 5. Consolidated answer to the completion question

> **What exactly changes on RMX3943 when `persist.sys.oplus.anim_level` goes from `3`/`4` to `1`?**

**Statically verified:** at least **18 distinct gates in 9 packages** flip, and they do not flip in the same direction:

1. **Upgrades that turn on**: HWUI backdrop `RenderEffect` (framework), COUI base material blur + window-background blur (SystemUI/UXDesign/ColorfulEngine/Launcher), smooth-round corners + G2 geometry (`OplusSmoothRoundedManager`, `RoundCornerUtil`), `OplusViewSeamless` A+ config, flagship spring table `ta.gdx` in Launcher, platform-blur volume panel, spring slide animations in WM, A+ shortcut-continuous options.
2. **Upgrades that stay locked because they are governed by *other* inputs**: activity/window slide animations remain `_low` (platform level 1 via `ro.oplus.lightos`); `windowCornerRadius` remains `0.0f` (`windowanimaiton.light`); recents/folder/wallpaper-zoom remain "light" (`light_weight_os`); Gauss/platform blur remain paused (`gauss_blur_disabled`); COUI spotlight/stroke/caustic remain off (`texture_effect.Enable` undeclared, `stroke_enable=0`).
3. **Regressions that only happen at level 1**: `OplusViewCacheRusHelper` disables ViewCache; `NotificationManagerService` drops the UX binder boost to SystemUI; `DimmerExtImpl` stops skipping dim over starting surfaces; SystemUI zeroes material fill colours while blur is unavailable; Launcher stops fading in `OplusStaticBlurView` but requests SF blur that the framework's own gate denies.

**Implementation-level explanation of the observed "level 1 is brocken while 3/4 are normal":**
level 3/4 are **internally consistent** — they are a *fully* light stack (every layer uses the light/LightOS vocabulary, no HWUI backdrop, no flagship springs, material fill colours non-zero, no SF blur requests). Level 1 is **internally inconsistent** — it swaps only *part* of the stack to flagship/A+ behaviour while `ro.oplus.*` constants, `windowanimaiton.light`, `light_weight_os`, `gauss_blur_disabled` and the undecleared `texture_effect.Enable` keep the *rest* of the stack in light mode. The visible artefact is therefore not a performance problem but a **mixed-mode rendering problem**: transparencies computed for a blur/texture that the same firmware refuses to render, and motion curves from one vocabulary applied to durations from another.

**Confidence:** STATICALLY VERIFIED for every individual gate (each backed by a decompiled method + branch and, where decisive, smali). STRONG INFERENCE for the *combination* as the single cause of the user-visible artefact: it is the only combination consistent with all 18 gates, but final attribution still needs the runtime validation listed in §7.

---

## 6. Gaps and contradictions left open

1. `ro.oplus.display.disable.volume_blur=1` has **no consumer** in any acquired artifact (WS 3.5 §5.3) — probably consumed by a package outside Phase 03.1 scope; it must not be cited as a cause.
2. `sys.oplus.{anim_level,blur.level,device_level,high_end_device}` exist only in `getprop.txt` — **no producer** identified (not in SystemUI, Launcher, framework, services, oplus-services, oplus-framework, Athena, COSA). Whether they are legacy leftovers of an older tier-mechanism or written by an unacquired native process is **UNVERIFIED**.
3. `ScrimBlurStateUtilsExImpl` front-scrim path uses `BlurTypePlatformStatic` at level 1 **without** re-checking `isGaussBlurDisable()` after `Blur.initBlur` was skipped (WS 3.1 §2) — whether `PlatformBlurManagerImpl` silently no-ops or renders a degraded shader cannot be settled statically; flagged for runtime validation.
4. SurfaceFlinger's own acceptance of `setBackgroundBlurRadius` with `MaterialParams` when `ro.oplus.gaussianlevel=1` is only partially evidenced (WS 3.4 native notes); the native blur chain is present and property-independent, so the framework-side deny in `OplusBlurViewUtils` is a *client* deny, not an engine limitation. **STRONG INFERENCE.**
5. `animationBlurrySwitch=1` (Settings.System) is read by Launcher as `OplusBlurProperties.mSysAnimBlurSwitchEnable`; whether SystemUI's `OplusBlurProperties` copy observes the same live value at boot order cannot be proven statically (two different caches).

---

## 7. What must be validated at runtime (out of scope here)

1. Whether `ViewRootManager.getBackgroundBlurDrawable()` returns non-null when `isSupportBlur()==false` (i.e. whether the framework deny actually prevents the drawable).
2. Whether `PlatformBlurManagerImpl.pauseBlur()` is idempotent when called before `Blur.initBlur` (the level-1 SystemUI path).
3. The effective `MATERIAL_*` flags observed by SystemUI at boot with `anim_level=1` vs `3` (log line `"MaterialStateManager"` debug output exists in code).
4. Whether the mixed-mode artefact reproduces with `persist.sys.oplus.anim_level=2` (A tier) — predicted **no** SystemUI break (same material gates as 1) but **yes** motion mismatch (same launcher table). This is the cleanest discriminating experiment between the two causal chains in §3.
