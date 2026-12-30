# Root cause report — why `persist.sys.oplus.anim_level=1` renders inconsistently on RMX3943

**Device:** realme 14x 5G (`RMX3943` / `RE6092`), firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`, SoC `MT6835` (Dimensity 6300)
**Phase:** 03.2 — Deep Offline Static Reverse Engineering
**Method:** offline static analysis of the verified Phase 03.1 baseline (`dump/`, 496 artifacts, all SHA-256 re-checked); JADX decompilation cached by artifact hash, decisive branches re-verified in baksmali. No device interaction, no runtime instrumentation, no internet research.
**Evidence base:** `research.db` (41 static findings, 41 property rows, 22 feature rows, 112 tier rows, 10 hypothesis rows), `evidence.jsonl`, `catalogues/overlays.json`, `catalogues/config-symbols.json`, workstream reports 3.1–3.6.

---

## 1. Executive answer

**Changing `persist.sys.oplus.anim_level` from `3`/`4` to `1` on RMX3943 does not move the device from one coherent animation tier to another. It moves *part* of the UI stack to flagship/A+ behaviour while the rest stays pinned to the light stack by `ro.*` constants and partition features that no tier value can override.**

Tiers `3` and `4` are *internally consistent*: every layer (SystemUI scrims, notification colours, launcher springs, window transitions, corner geometry) uses the LightOS/B vocabulary, and the surfaces that were made transparent are backed by a static wallpaper-blur drawable.

Tier `1` is *internally inconsistent*, and the inconsistency is implemented in shipped code:

1. **Transparency is switched on without a backdrop.** `MaterialColorManager.access$shouldSetTransparentColors()` returns `true` at levels 1–2, so the caller runs `setCurrentMaterialColor(0); currentCapsuleMaterialColor = 0; currentButtonMaterialColor = 0`. At level 3 the same transparency is used, but `ScrimControllerExImp` attaches a `WallpaperBlurDrawable` underneath it (`isLowGaussianLevel`). At level 1 that drawable is released, an `AutoBlurDrawable` is attached instead, and `adjudgeScrimBehindBlurType()` immediately forces `BlurTypeNon` because `GaussBlurUtils.isGaussBlurDisabled()` is `true` (`com.android.systemui.gauss_blur_disabled` is declared in `my_product`).
2. **The blur engine is never initialised at any tier.** `OplusBlurStartable.start()` returns before `Blur.initBlur(context)` on this device, and `PlatformBlurManagerImpl.updatePlatformBlurState()` calls `pauseBlur()` and reports `useMotionBlur()==false`. So the "material" transparency of step 1 has nothing to show through.
3. **The material half of the COUI stack can never turn on.** `COUIMaterialStateManager` computes `MATERIAL_BLUR_ENABLE = true` at levels 1/2 (theme check passes, `system_material_blur_enable=1`), but `MATERIAL_FEATURE_ENABLE = AppFeature("com.oplus.appcompat.texture_effect.Enable", false)` and that feature is **declared nowhere** on RMX3943; `system_material_stroke_enable=0`. Spotlight (flag 4) and caustic shadow (flag 8) therefore stay `false`.
4. **Motion is upgraded while the transition vocabulary is not.** Launcher switches to the flagship spring table `ta.gdx` (close stiffness `250/160`, damping `0.84`, alpha delay `110–140 ms`) and to `Interpolators.gdp(0.7, 0.0)`, but window/activity transitions are permanently the `_low` variant (`283/162/183 ms`, `25 %`/`6.5 %` travel, `linear` exit) because `OplusAnimationUtils.getPlatformAnimation()` keys off `OplusPlatformLevelUtils.getPlatformAnimationLevel()`, which is a **constant 1** (`ro.oplus.lightos=true`, `ro.oplus.animationlevel` unset).
5. **Two components disagree about whether blur is supported.** Launcher's own gate `ui.gdg.gdi()` becomes `true` at level 1 (`animationBlurrySwitch=1`), so `OplusDepthController` stops fading in `OplusStaticBlurView` and instead calls `OplusBlurManager.setBackgroundBlurRadius(...)`. The framework's gate `OplusBlurViewUtils.isSupportBlur()` is `getGaussianSupport() && getGaussianLevelSupport(ctx) && !LIGHT_OS_ANIM_LEVEL`; `getGaussianLevelSupport()` is `getPlatformGaussianLevel() != 1` and `ro.oplus.gaussianlevel=1`, so it is **false at every tier**.
6. **Corner geometry has two authorities.** `OplusSmoothRoundedManager.SMOOTH_ON` / `RoundCornerUtil.isSmoothRoundRectOn()` turn **on** at levels 1–2 (`ANIM_LEVEL < 3`), while `OplusWindowAnimationManager.getWindowCornerRadius()` returns **`0.0f`** unconditionally because `oplus.software.windowanimaiton.light` is declared.
7. **Three secondary regressions are unique to level 1.** `OplusViewCacheRusHelper` disables ViewCache only at level 1; `NotificationManagerService.IS_LOW_ANIM_LEVEL` (`>= 3`) drops the `OplusUIFirstManager` binder-thread UX boost for notification dispatch at level 1; `DimmerExtImpl` stops skipping the dim animation over starting surfaces because `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` flips `false`.

**Implementation-level summary:** level 1 is a *mixed-mode* configuration. Transparent surfaces are computed by code paths that assume a live blur which `gauss_blur_disabled` prevents, material decoration is gated by an app feature that this product never declares, and flagship motion curves are applied on top of a light-tier window-transition vocabulary that is chosen from a read-only property. Nothing in this chain requires a GPU bottleneck or frame starvation to explain the artefact; every link is a boolean in shipped code.

**Confidence:** every individual gate is **STATICALLY VERIFIED** (decompiled method + exact branch, decisive ones re-checked in smali). The *combination* as the cause of the user-visible artefact is **STRONG INFERENCE**: it is the only combination consistent with all verified gates, but §8 lists the runtime checks that would close the remaining gap.

---

## 2. Verified animation tier semantics

Full matrix: [`animation-tier-matrix.md`](animation-tier-matrix.md) (27 components × 4 tiers, generated from `research.db:tier_semantics`).

Property semantics inside the OPlus UI stack: `1` = A+ (flagship), `2` = A, `3` = B+ (LightOS high), `4` = B (LightOS low). Note the **inverted scale** of `ro.oplus.animationlevel` / `getPlatformAnimationLevel()`, where `1` means *low*.

Key tier facts (all statically verified):

| Behaviour | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| HWUI backdrop `RenderNode.setBackgroundRenderEffect` | on | on | off | off |
| Notification colours (`MaterialColorManager`) | transparent | transparent | transparent unless keyguard material state | opaque |
| Notification blur mode (`NotificationBlurMode`) | NO_BLUR (gauss disabled) | NO_BLUR | NO_BLUR | NO_BLUR |
| QS panel 2nd-element animation | runs | runs | suppressed | suppressed |
| COUI `MATERIAL_BLUR_ENABLE` / `WINDOW_BACKGROUND_BLUR_ENABLE` | true | true | never computed | never computed |
| COUI `MATERIAL_FEATURE_ENABLE` (spotlight/caustic) | false | false | false | false |
| G2 smooth corners (`OplusSmoothRoundedManager`) | on | on | off | off |
| Launcher spring table | `ta.gdx` (d=0.84) | `ta.gdx` | `ta.gdc` (d=1.0) | `ta.gdc` |
| Launcher SF blur request (`ui.gdg.gdi`) | true | false | false | false |
| WM `LIGHT_OS_ANIM_LEVEL` / spring-slide anim | false / on | false / on | true / off | true / off |
| `OplusViewSeamlessTransition` | A+ (blur+corners) | A (dim 0.5) | B+ (dim 0.5) | disabled |
| `NotificationManagerService` UX boost | off | off | on | on |
| ViewCache | off | on | on | on |
| Activity/window transitions | `_low` | `_low` | `_low` | `_low` |
| WM window corner radius | 0.0f | 0.0f | 0.0f | 0.0f |
| Framework blur support gate | false | false | false | false |

The last three rows are the *tier-independent* rows; they are the reason no single property change can make the stack coherent.

---

## 3. Property consumer / producer map

Full table: [`property-consumers.md`](property-consumers.md).

* `persist.sys.oplus.anim_level` — **16 recorded consumer rows** (several aggregate helper methods, e.g. `ui.gdc` covers seven tier helpers) spanning SystemUI, SystemUIPlugin, OplusLauncher, framework, services, oplus-framework, oplus-services and the COUI libraries, plus **2 producers** (`my_product/build.prop:250 = 4` stock, `getprop.txt:1489 = 3` live). This is the only tier property with real consumers.
* `sys.oplus.anim_level`, `sys.oplus.blur.level`, `sys.oplus.device_level`, `sys.oplus.high_end_device` — **zero consumers, zero producers**; they exist only in the `getprop` snapshot. Any hypothesis built on them is refuted (H7).
* `ro.oplus.lightos=true` → `getPlatformAnimationLevel() = 1` forever → `_low` activity transitions.
* `ro.oplus.gaussianlevel=1` → `getPlatformGaussianLevel() = 1` → `getGaussianLevelSupport() = false` → framework blur support false forever.
* `debug.renderengine.graphite` — no consumer; SurfaceFlinger reads `vendor.debug.sf.renderengine.backend`, `persist.renderengine.graphite` and `debug.renderengine.graphite_{preview,preview2,desktop}_optin` (H6 refuted). The vendor `build.prop` also sets it twice (`true` at `:66`, `false` at `:262`).
* `ro.oplus.display.disable.volume_blur=1` — dangling producer: no Java or native consumer in the acquired set.

---

## 4. Feature-gate precedence

Full table: [`feature-gate-precedence.md`](feature-gate-precedence.md).

1. Each decisive feature is declared on exactly one partition (`my_product` for SystemUI, `my_stock` for Launcher, `my_product/.../com.oplus.oplus-feature.xml` for `oplus.*`), so there is no cross-partition conflict for the gates that matter. `oplus.software.adaptive_smooth_animation` is declared twice with the same value.
2. **Undeclared features resolve to the reader's default, which is `false` everywhere.** `com.oplus.appcompat.texture_effect.Enable` is read with `false` in SystemUI, SystemUIPlugin, UXDesign, ColorfulEngine and OplusLauncher, and declared nowhere — this is the single most consequential absence found in the whole phase.
3. `build.prop` duplicates are **last-wins** (`ro.oplus.fusionlight=false,false,true` → `true`; `debug.renderengine.graphite=true,…,false` → `false`); both effective values match the live `getprop`, which validates the rule.
4. `ro.*` properties and `oplus.software.windowanimaiton.light` outrank the tier property.
5. Decoys: `com.android.systemui.qs_deform_enable` (declared `true`, never queried) and `com.android.systemui.disable_volume_blur` (declared `true`, constant only, never read).

---

## 5. SystemUI execution paths

1. **Startup caching.** `ScrimUtil.<clinit>` reads `debug.systemui.gaussblur_level` (default `-1`) → `persist.sys.oplus.anim_level` (default `-1`) → `OplusPlatformLevelUtils.getPlatformGaussianLevel()`. Values are frozen for the process lifetime; a property change requires a SystemUI restart.
2. **Blur engine.** `OplusBlurStartable.start()` skips `Blur.initBlur` because `GaussBlurUtils.isGaussBlurDisabled()` is true (`com.android.systemui.gauss_blur_disabled`). `PlatformBlurManagerImpl.updatePlatformBlurState()` pauses blur and returns `useMotionBlur()==false`.
3. **Scrim behind.** `ScrimControllerExImp.refreshBehindDrawable()` keeps `WallpaperBlurDrawable` only when `ScrimUtil.isLowGaussianLevel()` (3/4). At 1/2 it attaches `AutoBlurDrawable`, then `adjudgeScrimBehindBlurType()` forces `BlurTypeNon` because gauss blur is disabled.
4. **Notification colours.** `MaterialColorManager.access$shouldSetTransparentColors()` → caller zeroes material/capsule/button colours (see §1 item 1 and WS 3.6 R7).
5. **Blur type decision.** `ViewBlurManager.decideBlurType()` returns `BlurTypeNon` at 1/2/4 and `BlurTypeBlendWallpaper` (shade) at 3.
6. **QS panel.** `QsViewBackgroundKt.isMixColorSupport(ctx, GaussBlurUtils.isQSGaussBlurDisabled())` flips mix-colour on at 1/2, because `isQSGaussBlurDisabled()` deliberately ignores `gauss_blur_disabled`.
7. **Volume panel.** `VolumeMaterialCapability.resolve()` → `paintBackend = PLATFORM` at 1/2, `SOLID` at 3/4; `spotLightEnabled` requires the undeclared texture feature and is always false.
8. **Capsule/LiveAlert** (`SystemUIPlugin`, `com.oplus.systemui.plugins.common.util.a`) uses its own `debug.systemui.anim_level` → `persist.sys.oplus.anim_level` ordering and checks `== 1` / `<= 2` separately.
9. **Notification blur mode** — `NotificationMaterialColorExImpl.isSupported()` first checks `GaussBlurUtils.isGaussBlurDisabled()`; because that is `true` here it returns `false` at every tier, so `NotificationMaterialColorModeController.calculateBlurMode` always selects `NO_BLUR_DARK/LIGHT` (`WALLPAPER_A/B` and `SHADE_*` are dead branches).
10. **QS panel** — `QSPanelAnimatorManager` caches `isLowGaussianLevel` once; at 1/2 the second control-centre element animates, at 3/4 it is suppressed (`setSecondElementVisible(… && !isLowGaussianLevel)`), and `initStatusWhenExpandStarted()` returns early.
9. **Shell transitions** (`ShellContinuousTransitionUtils`): `ENABLE_FULL_SCENE_CONTINUOUS` is false **only** at level 4.

---

## 6. Launcher and WindowManager execution paths

**Launcher**
* `ui.gdg.gda()` caches `persist.sys.oplus.anim_level` (project override only for `24749`/8 GiB). `ui.gdg.gdi()` (realtime-blur support) becomes `true` only at level 1 because `animationBlurrySwitch=1`. `ui.gdg.gdj()` (high gaussian) is true only at level 1.
* `ui.gdc.gdb()` (light spring table) is true at 3/4, so `CustomRectFSpringAnim.gdw()` picks `ta.gdc` (750/1000, damping 1.0, alpha delay 20/50 ms) at 3/4 and `ta.gdx` (250/160, damping 0.84, alpha delay 110/140 ms) at 1/2.
* `OplusDepthController.setBlur()` skips `OplusStaticBlurView` at level 1 and sends `OplusBlurManager.setBackgroundBlurRadius(...)` instead.
* `jj.gdd.gde()` (`com.android.launcher.light_weight_os`, declared in `my_stock`) keeps `isLightEnterRecentsAnimation()`, `isLightFolderAnimation()`, `isDisableWallPaperZoomOut()` and `isPagePreviewDisableBlur()` **true at every tier**, so light recents run underneath flagship springs.
* `com.android.launcher.device_rm` (`isRLMDevice()`) neutralises `home_gesture_light_animation`; `com.android.launcher.OVERLAY_DISABLED` is also declared.

**WindowManager / system_server**
* `AdaptiveSmoothAnimUtils.<clinit>` caches `S_ANIMATION_LEVEL`: `LIGHT_OS_ANIM_LEVEL = (3||4)`, `HIGH_PERFORMANCE_ANIM_LEVEL = (1||2)`, `ENABLE_SPRING_SLIDE_ANIM = debug prop && !LIGHT_OS_ANIM_LEVEL`.
* `OplusViewSeamlessTransition.isFeatureEnable(ActivityRecord)` reads the property dynamically and disables itself only above 3; `ViewSeamlessSpringConfigFactory` builds A+ (blur, smooth corners 2.7f), A and B+ (dim 0.5) configs.
* `OplusWindowAnimationManager` (feature `oplus.software.windowanimaiton.light`) forces `getWindowCornerRadius()==0.0f`, disables rounded corners on XML window animations and rotation, and selects light rotation animations.
* `NotificationManagerService.<clinit>` computes `IS_LOW_ANIM_LEVEL = anim_level >= 3` and gates the `OplusUIFirstManager.setBinderThreadUxFlag(-1,1)` boost with it.
* `SpringScrollHelper` stiffness 1500 (1/2) vs 2300 (3/4); `InternalPopupWindowExtImpl.shouldUseSmoothCorner()` true only above 3; `ActivityOptionsExtImpl.ENABLE_SHORTCUT_CONTINUOUS` true at 1/2.

---

## 7. Material, graphics and resource dependencies

* **Four rendering paths** (WS 3.4): (A) HWUI backdrop `RenderEffect` — unlocked at `anim_level <= 2` by `RenderNode`; (B) offscreen IPC `BlurService` + AGSL `RuntimeShader` — no tier logic inside the service; (C) SurfaceFlinger compositor blur via `SurfaceControl.Transaction.setBackgroundBlurRadius` — engine present, `ro.surface_flinger.supports_background_blur=1`, but the framework *client* gate denies it; (D) OPlus hardware material nodes (`OplusMaterialUtil` → `setOplusMaterial*`) — used by UXDesign/ColorfulEngine/COUI and gated by the undeclared texture feature.
* **Overlays do not re-tier anything** (WS 3.5): of 60 RROs, 22 are enabled; the SystemUI RRO overrides only one dimen and QS tile strings, the `oplus` RRO overrides a single colour, and the devicecase RRO is **not installed**. `coui_blur_enable=true` and `is_immersive_theme=false` are therefore effective base values.
* **Animation resources**: `OplusAnimationUtils.getPlatformAnimation()` maps `201981966/69/72/73` → `201982011..14` (`_low`) because the platform animation level is 1. Concrete diff: open enter 350 ms/100 % travel → 283 ms/25 % travel plus a 100 ms 0→1 alpha fade; close exit 350 ms/100 % → 183 ms/50 % `linear` with a 105 ms alpha fade starting at 78 ms.
* **Native**: `BlurService` contains no tier checks; `surfaceflinger` has no `debug.renderengine.graphite` string; `librenderkit.so` blur chain is property-independent.

---

## 8. Cross-component causal chain (condensed)

```
gauss_blur_disabled=true ─┐
                          ├─> Blur.initBlur skipped, PlatformBlurManager paused
anim_level=1 ─────────────┘        │
   │                               │
   ├─> MaterialColorManager: colours = 0 (transparent)   [needs backdrop]
   ├─> ScrimControllerExImp: WallpaperBlurDrawable released, AutoBlurDrawable + BlurTypeNon
   ├─> COUIMaterial: base blur on, texture/spotlight/stroke off (feature undeclared, stroke=0)
   ├─> Launcher: ta.gdx underdamped springs + SF blur radius request, static blur view not faded
   ├─> Framework: OplusBlurViewUtils.isSupportBlur() = false (ro.oplus.gaussianlevel=1)
   ├─> WM: LIGHT_OS_ANIM_LEVEL false (spring slide on, dim skip off)
   ├─> Corners: SMOOTH_ON true, but windowCornerRadius = 0.0f (windowanimaiton.light)
   ├─> Activity transitions: still _low (platform level 1 from ro.oplus.lightos)
   └─> ViewCache off, notification UX boost off
```

Result: transparent surfaces, flagship motion, light-tier transitions and disabled corner geometry coexist in the same frame. Every arrow is backed by a decompiled branch recorded in `research.db:static_findings` (F-3.1-01 … F-3.5-05).

---

## 9. Previous hypotheses — confirmed or refuted

Full text: [`hypothesis-verification.md`](hypothesis-verification.md). Summary of the 10 prompt questions:

| # | Question | Verdict |
|---|---|---|
| 1 | Does `anim_level=1` activate flagship implementations? | STRONG INFERENCE — partially, in a bounded set of components |
| 2 | Do LightOS XML gates override/coexist with tier checks? | STATICALLY VERIFIED — coexist and win where read unconditionally |
| 3 | Does `ScrimUtil` depend on `anim_level`? | STATICALLY VERIFIED — direct `<clinit>` dependency |
| 4 | Do Launcher and WM select incompatible paths? | STATICALLY VERIFIED |
| 5 | Is ComposeUni required by any tier-1 implementation? | REFUTED |
| 6 | Does `debug.renderengine.graphite=false` select the backend? | REFUTED |
| 7 | Is the `sys.oplus.anim_level=1` vs `persist…=3` difference intentional? | REFUTED — no producer, no consumer |
| 8 | Are material settings present in the Settings.System snapshot? | STATICALLY VERIFIED — yes, plus the decisive *absence* of the texture feature |
| 9 | Are G2 corners / QS deformation coupled to material rendering? | STATICALLY VERIFIED — independent |
| 10 | Do tiers 3 and 4 share identical branches? | REFUTED |

Phase 02.1 conclusions that had to be revised are listed in `workstream-reports/ws3.6-reconciliation.md` §1 (R1–R7).

---

## 10. Remaining evidence gaps

1. `sys.oplus.*` producer unknown — no writer in any acquired artifact; possibly written by a native process outside Phase 03.1 scope.
2. `ro.oplus.display.disable.volume_blur=1` has no consumer in the acquired set (Java or native).
3. `ScrimBlurStateUtilsExImpl` front-scrim path enters `BlurTypePlatformStatic` at level 1 without re-checking `isGaussBlurDisabled()` after `Blur.initBlur` was skipped — whether the platform blur manager silently no-ops cannot be settled statically.
4. Whether `ViewRootManager.getBackgroundBlurDrawable()` still returns a drawable when `isSupportBlur()==false`.
5. Whether SystemUI and Launcher observe the same live value of `animationBlurrySwitch` / `system_material_blur_enable` (two independent caches, boot ordering unproven).
6. Per-user overlay state was not captured in Phase 03.1; all animation-relevant overlays are `isStatic=true`, which makes a per-user divergence unlikely but not impossible.
7. `MT6835` is classified as *middle* CPU/GPU in `oplus-framework-res`, yet the device reports `ro.oplus.gaussianlevel=1` and `ro.oplus.lightos=true` — the firmware ships a middle-tier SoC configured as a light-tier device. This is a configuration fact, not an inference; the product decision behind it is out of scope.

---

## 11. Questions requiring future runtime validation (explicitly out of scope here)

1. Log the effective `MATERIAL_*` flags (`MaterialStateManager` debug output) at boot with `anim_level=1` vs `3`.
2. Check whether `PlatformBlurManagerImpl.pauseBlur()` is a no-op when called before `Blur.initBlur` (level-1 SystemUI path).
3. Verify whether the visible artefact disappears when only `com.android.systemui.gauss_blur_disabled` is removed, versus when only `persist.sys.oplus.anim_level` is restored to 3 — this discriminates between the SystemUI chain (§5) and the launcher/WM chain (§6).
4. Test tier `2`: it shares the level-1 SystemUI/material gates and the `ta.gdx` spring table, but differs in `ShellContinuousTransition`, `ViewSeamless` config, ViewCache and `OplusViewSeamlessTransition`. If the artefact is identical at 2, the cause is in the shared 1/2 gates; if it differs, the cause is in a 1-only gate (ViewCache, UX boost, A+ seamless).
5. Confirm with a real SurfaceFlinger dump that `setBackgroundBlurRadius` requests from Launcher are dropped (client gate) rather than executed and visually masked.

---

## 12. Deliverables index

| Path | Content |
|---|---|
| `research.db` | `static_findings` (41), `property_consumers` (41), `feature_consumers` (22), `tier_semantics` (112), `hypothesis_checks` (10) + intact Phase 01/02/03.1 tables |
| `evidence.jsonl` | 69 records: one per static finding (with artifact SHA-256, class, method, branch, Java/smali excerpt, confidence) and one per tier row |
| `animation-tier-matrix.md` | 27-component × 4-tier matrix generated from the DB |
| `property-consumers.md` | every read/write site per property |
| `feature-gate-precedence.md` | feature resolution rules and effective values |
| `dependency-graph.md` | input → gate → behaviour graph, contradictions, depth analysis |
| `hypothesis-verification.md` | the 10 prompt questions with verdicts and evidence ids |
| `workstream-reports/ws3.1…ws3.6` | per-workstream evidence ledgers and the reconciliation/backtracking log |
| `catalogues/overlays.{md,json}` | 60 RRO overlays: target, priority, `isStatic`, activation state |
| `catalogues/config-symbols.json` | every declaration of the 30 properties and 27 app features in `dump/config/` |
| `scripts/` | `overlay_inventory.py`, `config_symbol_scan.py`, `populate_research_db.py`, `generate_reports.py`, `init_research_db.py`, `re_cache.py` |
