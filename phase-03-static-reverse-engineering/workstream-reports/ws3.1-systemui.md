# Workstream 3.1 — SystemUI & Control Center Initial Evidence Ledger

**Analyzed Artifacts:**
- `dump/com.android.systemui__system_ext__SystemUI.apk` (`SHA-256: c4a87e3906d5...`, `112,183,047` B) -> cached under `decompiled/c4a87e3906d5__SystemUI/` (`43,869` files) + targeted `baksmali` under `smali/c4a87e3906d5__SystemUI/`
- `dump/com.oplus.systemui.plugins__system_ext__SystemUIPlugin.apk` (`SHA-256: d65ee44fb788...`, `9,113,302` B) -> cached under `decompiled/d65ee44fb788__SystemUIPlugin/` (`4,272` files)

---

## 1. Key Consumers & Cache Architecture (`STATICALLY VERIFIED`)

1. **`ScrimUtil` (`com.oplusos.systemui.common.util.ScrimUtil`, `SystemUI.apk`) — Smali-Verified:**
   - Static `<clinit>` reads **once at SystemUI startup**:
     - `DEBUG_LEVEL = SystemProperties.getInt("debug.systemui.gaussblur_level", -1)`
     - `ANIM_LEVEL = SystemProperties.getInt("persist.sys.oplus.anim_level", -1)`
     - `ANIM_DYNAMIC_BLUR = SystemProperties.get("persist.sys.oplus.systemui.dynamic_blur", "false")`
     - `IS_4GB_DEVICE = SystemProperties.getBoolean("ro.oplus.4gb_device", false)`
   - **Never reads `sys.oplus.anim_level` or `sys.oplus.blur.level`.**
   - Precedence: `DEBUG_LEVEL != -1` overrides `ANIM_LEVEL`; `ANIM_LEVEL != -1` overrides `OplusPlatformLevelUtils.getInstance(ctx).getPlatformGaussianLevel()`.
   - Threshold methods (exact smali `if-eq`/`if-lt`/`if-gt`):
     - `isHighGaussianLevel()`: `level == 1` (fallback: `platformGaussianLevel == 3`)
     - `isMiddleGaussianLevel()`: `level == 2` (fallback: `platformGaussianLevel == 2`)
     - `isMiddleOrHighAnimLevel()`: `level <= 2` (`1` or `2`; fallback: `platformGaussianLevel >= 2`)
     - `isLowGaussianLevel()`: `level >= 3` (**BOTH `3` and `4` return `true`**; fallback: `platformGaussianLevel == 1` -> matches `ro.oplus.gaussianlevel=1` on `RMX3943`!)
     - `isLightOsGaussianLevel()` / `isBPAnimLevel()`: **`level == 3` ONLY**
     - `isBAnimLevel()`: **`level == 4` ONLY**
   - **Crucial Challenge Finding (`3` != `4`):** Inside SystemUI, `anim_level=3` (`isBPAnimLevel()` / `isLightOsGaussianLevel()`) and `anim_level=4` (`isBAnimLevel()`) are **NOT identical**.

2. **Intra-SystemUI Blur Precedence Conflict (`GaussBlurUtils`, `OplusBlurStartable`, `PlatformBlurManagerImpl`, `ScrimControllerExImp`, `ViewBlurManager`) — Smali-Verified:**
   - `GaussBlurUtils.isGaussBlurDisabled()` checks `NotificationFeatureOption.isGaussBlurDisabled` (`com.android.systemui.gauss_blur_disabled`, **declared** in `RMX3943` `my_product/etc/extension/com.oplus.app-features.xml`) OR `superSave`.
   - `GaussBlurUtils.isQSGaussBlurDisabled()` checks **ONLY** `superSave` (**ignores `gauss_blur_disabled`**!).
   - **`OplusBlurStartable.start()`** skips `Blur.initBlur(context)` whenever `isGaussBlurDisabled` (`true` on `RMX3943`) OR `(isLowGaussianLevel && !isLightOsGaussianLevel)`! Meanwhile `access$publishMaterialSettings` checks `qs_settings_fluid_glass_switch` and sets `system_material_blur_enable=1` ONLY when `!isLowGaussianLevel(context)` (Wait: `RMX3943` `settings_system.txt` already shows `system_material_blur_enable=1`, `system_material_blur_changed_by_user=1`, `animationBlurrySwitch=1`, `system_material_stroke_enable=0`).
   - **`PlatformBlurManagerImpl.updatePlatformBlurState()`** calls `pauseBlur()` and **`useMotionBlur()` returns `false`** when `GaussBlurUtils.isGaussBlurDisabled()` is `true` — **even when `anim_level=1`**!
   - **`ScrimControllerExImp.refreshBehindDrawable()`** uses `WallpaperBlurDrawable` (`requireWallpaperBlurDrawableForView`) ONLY when `!isWallpaperBlurDisable() && ScrimUtil.isLowGaussianLevel(context)` (`anim_level=3` or `4`!). At **`anim_level=1`**, `isLowGaussianLevel` flips to `false`, so `ScrimControllerExImp` releases `WallpaperBlurDrawable` and attaches `AutoBlurDrawable(viewBlurProxy, MaskDrawable)` — and IMMEDIATELY `adjudgeScrimBehindBlurType()` hits `GaussBlurUtils.isGaussBlurDisabled() == true` and forces `viewBlurProxy.setBlurType(BlurTypeNon.INSTANCE)`!
   - **`ViewBlurManager.decideBlurType()` (Smali-Verified):**
     - `anim_level=4` (`isBAnimLevel()`): returns `BlurTypeNon` everywhere.
     - `anim_level=3` (`isBPAnimLevel()`): returns `BlurTypeBlendWallpaper` in shade (wallpaper-blended card tint) and `BlurTypeNon` on lockscreen.
     - `anim_level=1`: skips `BlurTypeBlendWallpaper`, hits `GaussBlurUtils.isGaussBlurDisabled() == true`, and falls to `BlurTypeNon`!
   - **`com.oplus.systemui.notification.color.MaterialColorManager` (`SystemUI.apk`)** — smali-verified `access$shouldSetTransparentColors()`: returns `true` when `ScrimUtil.isMiddleOrHighAnimLevel(context)` (`anim_level <= 2`), or when `ScrimControllerEx.isThirdTheme`/super-power-save, or when `ScrimUtil.isBPAnimLevel()` (`3`) **and** `ViewBlurManager.isKeyguardMaterialColorState()` is false; `false` otherwise (tier `4` never takes a tier branch). Its caller then executes `setCurrentMaterialColor(0); currentCapsuleMaterialColor = 0; currentButtonMaterialColor = 0;` — i.e. notification/capsule/button fills become **`0` (transparent)**, expecting a blurred backdrop that `GaussBlurUtils.isGaussBlurDisabled()` simultaneously killed. *(Refined in WS 3.6 R7: the transparency is shared with tier `3`; what is unique to tiers `1`/`2` is that no wallpaper-blur drawable is attached underneath it.)*
   - **`ScrimBlurStateUtilsExImpl.getFrontScrimBlurType()`** (Lockscreen/Bouncer front scrim): checks `isBAnimLevel()` (`4`), then at `anim_level=1` (`z2 = false`), enters `BlurTypePlatformStatic` WITHOUT checking `NotificationFeatureOption.isGaussBlurDisabled` (note `isGaussBlurDisabled` is ONLY checked inside the `BlurTypeNon` branch at line 284, and `Blur.initBlur` never ran)!

3. **QS Panels, Sliders, & Deformation (`QsViewBackgroundKt`, `QSPanelAnimatorManager`, `TileDeformOutlineProvider`, `RoundCornerUtil`) — Smali-Verified:**
   - `QsViewBackgroundKt.isMixColorSupport(Context, boolean z)`: returns `!(ScrimUtil.isLowGaussianLevel(ctx) || z)`. Callers like `OplusQsBrightnessSliderController` and `OplusQsDetailVolumeRootViewController` pass `GaussBlurUtils.isQSGaussBlurDisabled()` (which is `false` on `RMX3943`!), so flipping `anim_level=1` flips QS slider mix-color ON without live platform blur!
   - `QsViewBackgroundKt.isMixColorSupport(QsViewInfoProvider)` (**Smali-Verified**): calls `ScrimUtil.isLowGaussianLevel`, discards result, and unconditionally returns `false`.
   - `com.android.systemui.qs_deform_enable` is **absent in both `SystemUI.apk` and `SystemUIPlugin.apk` code** (`BaseEditableViewHolder` inflates `oplus_qs_deformation_container` & `TileDeformOutlineProvider` runs without querying `qs_deform_enable`).
   - `com.coui.appcompat.roundcorner.RoundCornerUtil.isSmoothRoundRectOn()` (and SystemUIPlugin clone `Hc.s()`) caches `persist.sys.oplus.anim_level` (`default=3`), `persist.sys.oplus.upgrade_anim_level` (`default=3`), and `persist.sys.oplus.default_smooth_weight` (`170`). When `anim_level` drops `< 3` (`1` or `2`), `sIsSmoothOn` flips from **`false` (`3`/`4`) -> `true` (`1`/`2`)** (`SmoothRound` / G2 corners toggle!).

4. **`SystemUIPlugin.apk` (`COUIMaterialStateManager`, `SpringOverScroller`, `CapsuleView`) & Embedded WM Shell (`ShellContinuousTransitionUtils`, `OplusShellStartingWindowUtils`):**
   - `com.coui.appcompat.a` (`MaterialStateManager` in `SystemUIPlugin`, and `COUIMaterialStateManager` in `SystemUI`): checks `1 <= anim_level < 3`, `R.bool.coui_blur_enable`, `!R.bool.is_immersive_theme`, `AppFeature("com.oplus.appcompat.texture_effect.Enable")`, `system_material_stroke_enable`, and `system_material_blur_enable`.
   - `com.oplus.systemui.plugins.common.util.a` (Capsule/LiveAlert): reads `debug.systemui.anim_level` then `persist.sys.oplus.anim_level`; `a()` checks `== 1` (animates `blurRadius` in `C0805n`), `b()` checks `<= 2` (switches `CapsuleView` to `capsule_view_smooth_{bg,fg}_ic`).
   - `C0604um` (`SpringOverScroller`): `1` uses `L=2.5, M=2.5, N=0.2f`; `2` uses `L=3.8, M=3.4`; `>= 3` (`3` & `4`) uses `L=4.5, M=4.0, N=0.24f`.
   - `OplusShellStartingWindowUtils` & `ShellContinuousTransitionUtils` (inside `SystemUI.apk`): `ANIMATION_LEVEL_HIGH=1`, `MID=2`, `LIGHT_HIGH=3`, `LIGHT_MID=4`. Notably `ShellContinuousTransitionUtils.ENABLE_FULL_SCENE_CONTINUOUS` is **`false` ONLY for `anim_level == 4`**, and **`true` for `anim_level == 1, 2, 3`**!

---

## 4. Prompt-listed targets verified in the close-out pass (addendum)

### 4.1 `NotificationBlurMode` & `NotificationMaterialColorModeController` — smali-equivalent verified in Java (and decisive branch readable) — `STATICALLY VERIFIED`
- `com.oplus.systemui.notification.row.material.NotificationMaterialColorModeController` caches `isMiddleOrHighAnimLevel = ScrimUtil.isMiddleOrHighAnimLevel(context)` at construction, and `access$updateBlurMode(state, isDark, isRegionB, isRegionA, …)` selects the `NotificationBlurMode` enum:
  ```java
  if (isRegionB || !NotificationMaterialColorExImpl.isSupported(ctx)) {
      blurMode = isDark ? NO_BLUR_DARK : NO_BLUR_LIGHT;
  } else if (state == 1 || state == 2) {            // KEYGUARD / SHADE_LOCKED
      blurMode = isRegionA ? WALLPAPER_A : WALLPAPER_B;
  } else {
      blurMode = isDark ? SHADE_DARK : SHADE_LIGHT; // SHADE
  }
  ```
- **`NotificationMaterialColorExImpl.Companion.isSupported(Context)` (`NotificationMaterialColorExImpl.java:278-284`) is the decisive gate:**
  ```java
  if (GaussBlurUtils.isGaussBlurDisabled()) return false;
  return !ScrimControllerEx.isThirdTheme && ScrimUtil.isMiddleOrHighAnimLevel(context);
  ```
  On RMX3943 `com.android.systemui.gauss_blur_disabled` == `true`, so `isSupported() == false` at **every** `anim_level` (1–4): the notification blur mode is pinned to `NO_BLUR_DARK` / `NO_BLUR_LIGHT`, and the `WALLPAPER_A/B` / `SHADE_DARK/LIGHT` branches are dead code on this device. This is the `NotificationBlurMode` implementation-level confirmation that notification shade blur is *tier-independent and permanently disabled*.
- Enum: `UNINITIATED, SHADE_LIGHT, SHADE_DARK, NO_BLUR_LIGHT, NO_BLUR_DARK, WALLPAPER_A, WALLPAPER_B, HEADS_UP_MATERIAL_LIGHT, HEADS_UP_MATERIAL_DARK` (`NotificationBlurMode.java`).

### 4.2 `QSPanelAnimatorManager` — `STATICALLY VERIFIED`
- `com.oplus.systemui.plugins.qs.animator.QSPanelAnimatorManager` caches `isLowGaussianLevel = ScrimUtil.isLowGaussianLevel(oplusQSRootView.getContext())` once at construction.
- `access$updateTileStatus`: `setSecondElementVisible(visible, visible && isFractionAnimationRunning() && !isLowGaussianLevel)` — the **second QS element is animated only when `isLowGaussianLevel == false`**, i.e. `anim_level < 3` (1/2).
- `initStatusWhenExpandStarted()` **returns early when `isLowGaussianLevel` is true** (3/4), skipping first/second element visibility setup.
- Net: QS panel expansion behaviour differs by tier — at 1/2 it runs the full two-element animation, at 3/4 it suppresses the second-element animation. One more verified consumer of `persist.sys.oplus.anim_level` in the Control Center path.

### 4.3 `TileDeformOutlineProvider` & `CornerOutlineProvider` — `STATICALLY VERIFIED` (independent of tier/property)
- `com.oplus.systemui.plugins.qs.customize.view.animation.deform.tile.fixed.TileDeformOutlineProvider` extends `RoundRectOutlineProvider`; geometry (corner radius/weight) is injected at construction. `updateStrokeParams(AutoBlurDrawable, StrokeParamsTemplate)` adapts the stroke via `CornerOutlineProvider.Companion.adaptStrokeCornerParams` and `GradientStrokeLineAdapter` from `autoBlurDrawable.getViewBlurProxy().getBlurConfig()`. **No `SystemProperties`, no feature check, no `anim_level` read** — confirms QS deformation is unconditional geometry (its visual effect is only carried by the blur proxy it is attached to).
- `com.oplusos.systemui.common.outline.CornerOutlineProvider` is used by `OplusQSResizeableTileView` / `SepQSResPool`(`getTileOutline`, `getHighLightTileOutline`) — tile corner radius/weight from resources, **no `anim_level` / `qs_deform_enable` read**. Corners and deformation are decoupled from the tier property, and from `qs_deform_enable` (which is declared `true` but never queried; WS 3.5 §3).

### 4.4 "Liquid Acrylic" / "Control Center" nomenclature
- **No `Acrylic`, `LiquidAcrylic`, or `OplusControlCenter` class exists in `SystemUI.apk`** (ripgrep, 0 hits for `acrylic`). The ColorOS 17 equivalents are `com.coui.appcompat.COUIMaterialEffect` / `COUIMaterialBlurEffect` / `COUIMaterialThemeBlurEffect` + `com.oplusos.systemui.common.blurability.*` (`BlurConfig`, `AutoBlurDrawable`) and `COUIEffectVersionUtil.checkOPlusViewSubSDK(...)`. "Liquid Acrylic" is product/marketing vocabulary; the shipped implementation is the COUI material state machine (WS 3.5 §2).
- Control Center / QS transition code lives in `com.oplus.systemui.plugins.qs.animator.*` (`QSPanelAnimatorManager`, `QSElementAnimator`) and `OplusQSTransitionAnimatorController` (WS 3.4 §2.3, Path C). There is no separate Control Centre animation class that reads the tier property other than the three verified above (QSPanelAnimatorManager, QsViewBackgroundKt, OplusQSTransitionAnimatorController).
