# Consumers — SystemUI & SystemUIPlugin (`com.android.systemui`, `com.oplus.systemui.plugins`)

> **Scope & Provenance:** Read-only Phase 05.1 synthesis of Phase 03 (`ws3.1-systemui.md`, `ws3.5-overlays-config.md`, `ws3.6-reconciliation.md`, `research.db`) and Phase 04 (`findings.md`, `evidence-log.md`). Artifacts analyzed in Phase 03: `SystemUI.apk` (SHA-256 `c4a87e3906d5...`, 112,183,047 B) and `SystemUIPlugin.apk` (SHA-256 `d65ee44fb788...`, 9,113,302 B). Raw APKs are not checked into this repo.

## Summary Table

| # | Consumer Class & Method | Gate / Identifier(s) | Caching | Effective State on RMX3943 | Section 14 Taxonomy | Evidence Level |
|---|---|---|---|---|---|---|
| 1 | `ScrimUtil` (`<clinit>` + threshold helpers) | `debug.systemui.gaussblur_level`, `persist.sys.oplus.anim_level`, `persist.sys.oplus.systemui.dynamic_blur`, `ro.oplus.4gb_device`, `OplusPlatformLevelUtils` | Static `<clinit>` (once per SystemUI process) | `isHigh`=1, `isMiddle`=2, `isLow`=3/4, `isBP`=3, `isB`=4 | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 2 | `OplusBlurStartable.start()` | `GaussBlurUtils.isGaussBlurDisabled()`, `isLowGaussianLevel`, `isLightOsGaussianLevel` | Startup | Skips `Blur.initBlur(context)` unconditionally (`gauss_blur_disabled=true`) | `COSMETIC`, `PERFORMANCE`, `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| 3 | `Blur.initBlur(context)` | Called by `OplusBlurStartable.start()` | Startup | Never runs normally; opens if DB row `_id=50` deleted, then `bindService` fails (no `com.oplus.blur`) | `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| 4 | `PlatformBlurManagerImpl.updatePlatformBlurState()` / `useMotionBlur()` | `GaussBlurUtils.isGaussBlurDisabled()` | Per call | Calls `pauseBlur()` and `useMotionBlur()=false` even at `anim_level=1` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 5 | `ScrimControllerExImp.refreshBehindDrawable()` | `isWallpaperBlurDisable()`, `ScrimUtil.isLowGaussianLevel()`, `GaussBlurUtils.isGaussBlurDisabled()` | Per refresh | `WallpaperBlurDrawable` at `3`/`4`; `AutoBlurDrawable`→`BlurTypeNon` at `1`/`2` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 6 | `ViewBlurManager.decideBlurType()` | `isBAnimLevel()`, `isBPAnimLevel()`, `GaussBlurUtils.isGaussBlurDisabled()` | Per decision | `4`→`Non`; `3`→`BlendWallpaper` (shade)/`Non` (LS); `1`/`2`→`Non` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 7 | `MaterialColorManager.access$shouldSetTransparentColors()` | `isMiddleOrHighAnimLevel()`, `isBPAnimLevel()`, `isKeyguardMaterialColorState()`, `isThirdTheme` | Per update | Zeroes fills (`0`, transparent) at `1`/`2` (and `3` under condition) | `COSMETIC` | `VERIFIED` |
| 8 | `NotificationMaterialColorExImpl.Companion.isSupported()` | `GaussBlurUtils.isGaussBlurDisabled()`, `isThirdTheme`, `isMiddleOrHighAnimLevel()` | Per call | **`false` at ALL tiers (1–4)** (`NO_BLUR_DARK`/`NO_BLUR_LIGHT`) | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 9 | `QsViewBackgroundKt.isMixColorSupport()` | `ScrimUtil.isLowGaussianLevel()`, `GaussBlurUtils.isQSGaussBlurDisabled()` | Per call | `(Context, z)` overload flips ON at `1`/`2`; `(QsViewInfoProvider)` overload always returns `false` | `COSMETIC` | `VERIFIED` |
| 10 | `QSPanelAnimatorManager` | `ScrimUtil.isLowGaussianLevel()` | Constructor | Suppresses 2nd QS element anim & early-returns at `3`/`4`; full anim at `1`/`2` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 11 | `TileDeformOutlineProvider` / `CornerOutlineProvider` | None (`qs_deform_enable` is NOT read) | Construction | Unconditional geometry; stroke adapts to blur proxy config | `COSMETIC` | `VERIFIED` |
| 12 | `VolumeMaterialCapability.resolve()` | `isLowGaussianLevel()`, `isVolumeDynamicBlurEnable()`, `getEnableMaterialFeature()` | Per panel inflation | `PLATFORM` at `1`/`2`, `SOLID` at `3`/`4`; spotlight `false` (`texture_effect.Enable` undeclared) | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 13 | `SystemUIPlugin` Capsule/LiveAlert (`com.oplus.systemui.plugins.common.util.a`) | `debug.systemui.anim_level`, `persist.sys.oplus.anim_level` | `<clinit>` | `a()`: `==1` animates `blurRadius`; `b()`: `<=2` uses smooth capsule bg/fg | `COSMETIC` | `VERIFIED` |
| 14 | `ShellContinuousTransitionUtils` | `persist.sys.oplus.anim_level` | Static | `ENABLE_FULL_SCENE_CONTINUOUS` is `false` **only at `4`**, `true` at `1`/`2`/`3` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 15 | `ScrimBlurStateUtilsExImpl.getFrontScrimBlurType()` | `isBAnimLevel()`, `isGaussBlurDisabled()` | Per call | At `1`, enters `BlurTypePlatformStatic` without checking `isGaussBlurDisabled` | `COSMETIC` | `VERIFIED` |
| 16 | `BlurUtils.isMaterialBlurJumpSupported` | Referenced by Launcher `RenderEffectManager` | `UNKNOWN` | Method body **absent from repo** | `IMPLEMENTATION_DEPENDENT` | `UNKNOWN` (unresolved) |

---

## Detailed Consumer Records

### `L-CON-SU-01` — `ScrimUtil`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.1-01`, `F-3.1-02`, `ws3.1-systemui.md` §1, smali-verified)
- **Source Class / Method:** `com.oplusos.systemui.common.util.ScrimUtil.<clinit>`
- **Reads (once per SystemUI process):**
  - `DEBUG_LEVEL = getInt("debug.systemui.gaussblur_level", -1)`
  - `ANIM_LEVEL = getInt("persist.sys.oplus.anim_level", -1)`
  - `ANIM_DYNAMIC_BLUR = get("persist.sys.oplus.systemui.dynamic_blur", "false")`
  - `IS_4GB_DEVICE = getBoolean("ro.oplus.4gb_device", false)` (`false` on RMX3943)
- **Precedence:** `DEBUG_LEVEL != -1` → `ANIM_LEVEL != -1` → `OplusPlatformLevelUtils.getPlatformGaussianLevel()`.
- **Thresholds:** `isHighGaussianLevel()`=`1`, `isMiddleGaussianLevel()`=`2`, `isMiddleOrHighAnimLevel()`=`<=2`, `isLowGaussianLevel()`=`>=3` (both `3` and `4`!), `isLightOsGaussianLevel()`/`isBPAnimLevel()`=`3` only, `isBAnimLevel()`=`4` only.
- **Never reads:** `sys.oplus.anim_level` or `sys.oplus.blur.level`.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-SU-02` — `OplusBlurStartable.start()` & `Blur.initBlur()`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.1-05`, Phase 04 `F-4.02`, `evidence-log.md` S1b–S1f)
- **Condition:** Skips `Blur.initBlur(context)` if `GaussBlurUtils.isGaussBlurDisabled()` (`com.android.systemui.gauss_blur_disabled`, DB row `_id=50`, `parameters=NULL`) OR `(isLowGaussianLevel && !isLightOsGaussianLevel)`.
- **Runtime Proof (Phase 04 S1b–S1d):** After deleting row `_id=50` and restarting SystemUI, `Blur.initBlur()` executed and logged `BlurApp_1.0.49-ServiceConnector: [bindService] success=false` because `com.oplus.blur` is excluded from PackageManager by `/my_stock/etc/config/app_v2.xml`.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`, `IMPLEMENTATION_DEPENDENT`

### `L-CON-SU-03` — `PlatformBlurManagerImpl`, `ScrimControllerExImp`, `ViewBlurManager`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.1-03`, `F-3.1-06`, `F-3.1-07`, `ws3.1-systemui.md` §2)
- **`PlatformBlurManagerImpl.updatePlatformBlurState()` / `useMotionBlur()`:** Calls `pauseBlur()` and returns `false` when `GaussBlurUtils.isGaussBlurDisabled()` is `true` — even at `anim_level=1`.
- **`ScrimControllerExImp.refreshBehindDrawable()`:** Attaches `WallpaperBlurDrawable` only when `!isWallpaperBlurDisable() && ScrimUtil.isLowGaussianLevel(ctx)` (`3`/`4`). At `1`/`2`, drops `WallpaperBlurDrawable`, attaches `AutoBlurDrawable`, and immediately sets `BlurTypeNon.INSTANCE` due to `isGaussBlurDisabled()`.
- **`ViewBlurManager.decideBlurType()`:** `4` → `BlurTypeNon`; `3` → `BlurTypeBlendWallpaper` (shade) / `BlurTypeNon` (lockscreen); `1`/`2` → skips `BlendWallpaper`, hits `isGaussBlurDisabled()`, returns `BlurTypeNon`.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-SU-04` — `MaterialColorManager` & `NotificationMaterialColorExImpl`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.1-04`, `F-3.1-11`, `ws3.6-reconciliation.md` R7)
- **`MaterialColorManager.access$shouldSetTransparentColors()`:** Returns `true` for `anim_level` `1`/`2` (`isMiddleOrHighAnimLevel`), or `isThirdTheme`/super-power-save, or `isBPAnimLevel()` (`3`) when `!ViewBlurManager.isKeyguardMaterialColorState()`. Caller sets `currentMaterialColor=0`, `currentCapsuleMaterialColor=0`, `currentButtonMaterialColor=0` (transparent). *WS 3.6 R7 nuance:* transparency is shared with tier `3`; what breaks at `1`/`2` is that no `WallpaperBlurDrawable` sits underneath.
- **`NotificationMaterialColorExImpl.Companion.isSupported(Context)` (`:278-284`):**
  ```java
  if (GaussBlurUtils.isGaussBlurDisabled()) return false;
  return !ScrimControllerEx.isThirdTheme && ScrimUtil.isMiddleOrHighAnimLevel(context);
  ```
  Always `false` on RMX3943 → `NotificationBlurMode` pinned to `NO_BLUR_DARK` / `NO_BLUR_LIGHT` at all tiers.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-SU-05` — QS Stack (`QsViewBackgroundKt`, `QSPanelAnimatorManager`, `TileDeformOutlineProvider`)
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.1-08`, `F-3.1-12`, `F-3.1-13`, `ws3.1-systemui.md` §3/§4.2–4.3)
- **`QsViewBackgroundKt.isMixColorSupport(Context, boolean z)`:** Returns `!(isLowGaussianLevel(ctx) || z)`. Callers pass `GaussBlurUtils.isQSGaussBlurDisabled()` (ignores `gauss_blur_disabled`, so `false` on RMX3943!) — flips mix-color ON at `anim_level=1`/`2` without platform blur. Overloaded `isMixColorSupport(QsViewInfoProvider)` discards the call and always returns `false`.
- **`QSPanelAnimatorManager`:** Caches `isLowGaussianLevel` at construction; suppresses 2nd QS element animation and returns early in `initStatusWhenExpandStarted()` at `3`/`4`.
- **`TileDeformOutlineProvider` & `CornerOutlineProvider`:** Geometry-only; never query `com.android.systemui.qs_deform_enable` (decoy feature declared `true` in `my_product` but unread).
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-SU-06` — `VolumeMaterialCapability`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.5-04`, `ws3.5-overlays-config.md` §5.1)
- **Resolved:** `paintBackend = PLATFORM` at `1`/`2`, `SOLID` at `3`/`4` (`com.android.systemui.volume_dynamic_blur.enable` undeclared → `false`). `spotLightEnabled` is always `false` because `FeatureOption.getEnableMaterialFeature()` (`com.oplus.appcompat.texture_effect.Enable`) is undeclared.
- **Decoy Identifiers:** `com.android.systemui.disable_volume_blur` is declared `true` but has no read site; `ro.oplus.display.disable.volume_blur=1` is a dangling constant (`VolumeFeatureOption.java:22`) with no read site.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-SU-07` — `SystemUIPlugin` Capsule/LiveAlert & `ShellContinuousTransitionUtils`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.1-10`, `ws3.1-systemui.md` §4)
- **`com.oplus.systemui.plugins.common.util.a` (`SystemUIPlugin.apk`):** Reads `debug.systemui.anim_level` then `persist.sys.oplus.anim_level`. `a()` checks `==1` (animates `blurRadius` in `C0805n`); `b()` checks `<=2` (switches `CapsuleView` to `capsule_view_smooth_{bg,fg}_ic`). `SpringOverScroller` (`C0604um`) uses `(L=2.5, M=2.5, N=0.2f)` at `1`, `(3.8, 3.4)` at `2`, `(4.5, 4.0, 0.24f)` at `>=3`.
- **`ShellContinuousTransitionUtils` (`SystemUI.apk`):** `ENABLE_FULL_SCENE_CONTINUOUS` is `false` only at `anim_level==4`, and `true` at `1`, `2`, `3`.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-SU-08` — `BlurUtils.isMaterialBlurJumpSupported` (Unresolved)
- **Evidence Level:** `UNKNOWN` (name cited in `ws3.2-launcher.md` §2.3 as a call site inside Launcher's `RenderEffectManager.isUniRenderOpen()`; **no SystemUI definition or bytecode body exists in this repository**).
- **Taxonomy:** `IMPLEMENTATION_DEPENDENT`, `UNKNOWN`

## Unresolved Gaps
- `BlurUtils.isMaterialBlurJumpSupported`: implementation body absent from repo (`UNKNOWN`).
- `ScrimBlurStateUtilsExImpl.getFrontScrimBlurType()` at `anim_level=1` enters `BlurTypePlatformStatic` without checking `isGaussBlurDisabled()` after `Blur.initBlur` was skipped; runtime rendering outcome not tested in Phase 04.
- Exact `com.oplus.systemui.light_os` (`FeatureOption`) and `com.android.systemui.enable_soa_vfx_in_light_os` consumer sites inside `SystemUI.apk` are only summarized as `<clinit>` reads in `feature-gate-precedence.md` without line-by-line downstream traces.
