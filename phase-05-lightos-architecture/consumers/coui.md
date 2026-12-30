# Consumers — COUI Library (`com.coui.appcompat.*`)

> **Scope & Provenance:** Read-only Phase 05.1 synthesis of Phase 03 (`ws3.1-systemui.md`, `ws3.4-material-graphics.md`, `ws3.5-overlays-config.md`, `ws3.6-reconciliation.md`, `research.db`), Phase 04 (`findings.md`, `evidence-log.md`), and the historical ColorOS 15 `NewSoundRecorder.apk` evidence recorded in Phase 05.1 prompt spec §5.2. Raw APKs are not checked into this repo. Exact OEM spelling **`HIGN_END`** is preserved.

## Summary Table

| # | Consumer Class & Method | Package(s) Bundling It | Gate / Identifier(s) | Effective State on RMX3943 | Section 14 Taxonomy | Evidence Level |
|---|---|---|---|---|---|---|
| 1 | `COUIMaterialStateManager.updateState$coui_support_effect_release()` (`isLowAnimationLevel`, `checkThemeEnable`) | `SystemUI`, `SystemUIPlugin` (`com.coui.appcompat.a`), `UXDesign`, `ColorfulEngine`, `OplusLauncher` | `persist.sys.oplus.anim_level`, `coui_blur_enable`, `is_immersive_theme`, `system_material_blur_enable`, `system_material_stroke_enable`, `com.oplus.appcompat.texture_effect.Enable` | Early return at `3`/`4`; **partial** at `1`/`2`: `MATERIAL_BLUR_ENABLE=true`, `WINDOW_BACKGROUND_BLUR_ENABLE=true`, `MATERIAL_STROKE_ENABLE=false`, `MATERIAL_FEATURE_ENABLE=false` | `COSMETIC`, `PERFORMANCE`, `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| 2 | `COUIMaterialEffect` / `COUIMaterialBlurEffect` / `COUIMaterialStrokeEffect` / `COUIMaterialThemeBlurEffect` | `SystemUI`, `UXDesign`, `ColorfulEngine` | `COUIMaterialStateManager`, `RenderNode.setBackgroundRenderEffect()`, `OplusMaterialUtil` | Base blur eligible at `1`/`2`; spotlight & caustic stay off | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 3 | `RoundCornerUtil.isSmoothRoundRectOn()` | `SystemUI`, `SystemUIPlugin` (`Hc.s()`), ColorOS 15 `NewSoundRecorder.apk` (spec §5.2) | `persist.sys.oplus.anim_level`, `persist.sys.oplus.upgrade_anim_level`, `persist.sys.oplus.default_smooth_weight` | `false` at `3`/`4`; **`true`** at `1`/`2` | `COSMETIC` | `VERIFIED` |
| 4 | `com.coui.appcompat.uiutil.AnimLevel` (historical ColorOS 15) | `NewSoundRecorder.apk` (`com.coloros.soundrecorder`, API 35, spec §5.2) | Enum constants `HIGN_END=1`, `MID_END=2`, `LOW_END=3`, `ULTRA_LOW_END=4` | Historical reference; identical 1–4 ordering to ColorOS 17 `ANIMATION_LEVEL_A_PLUS..B` | `COSMETIC` | `VERIFIED` (spec §5.2) |
| 5 | `UIUtil.getAnimLevelVersion()` / `UIUtil.confirmLevelAnim()` | `NewSoundRecorder.apk` (spec §5.2) | Cached `persist.sys.oplus.anim_level`, threshold `<=`, excludes `-1` | Historical reference; `ANIM_LEVEL_SUPPORT_BLUR_MIN` referenced `MID_END` (`2`) | `COSMETIC` | `VERIFIED` (spec §5.2) |
| 6 | `UXDesign` `r0.h(Context)` | `UXDesign.apk` (`com.oplus.uxdesign`) | `com.oplus.blur.support_upgrade_anim_material_blur`, `persist.sys.oplus.anim_level` | Feature undeclared → `false`; `1`/`2` still `true` via OR | `COSMETIC`, `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| 7 | `AppBarBlurHelper`, `COUISegmentButtonLayout`, `ProgressiveBlurOverlay` | `SystemUI`, COUI apps | `OplusViewBackgroundRenderEffect` → `RenderNode.setBackgroundRenderEffect()` | Short-circuited at `3`/`4`; enabled at `1`/`2` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |

---

## Detailed Consumer Records

### `L-CON-CU-01` — `COUIMaterialStateManager` (Partial Activation at Level 1/2)
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.5-01`, `ws3.5-overlays-config.md` §2, `ws3.6-reconciliation.md` R3)
- **Key Revision (WS 3.6 R3):** The predicate is **NOT** a single conjunction. `MATERIAL_BLUR_ENABLE` and `MATERIAL_FEATURE_ENABLE` are independent flags:
  - `IS_THEME_ENABLE = coui_blur_enable (true) && !is_immersive_theme (false)` → `true` (not overridden by `com.android.systemui.oplus.res.overlay`).
  - `isLowAnimationLevel()` = `!(1 <= animLevel && animLevel < 3)` → early return (`"Material effect disabled."`) at `3`/`4`.
  - `MATERIAL_STROKE_ENABLE = !z && Settings.System("system_material_stroke_enable", 0) == 1` → **`false`** (RMX3943 runtime value `0`).
  - `MATERIAL_BLUR_ENABLE = !z && Settings.System("system_material_blur_enable", 0) == 1` → **`true`** at `1`/`2` (RMX3943 runtime value `1`).
  - `MATERIAL_FEATURE_ENABLE = AppFeatureProviderUtils.getBoolean(cr, "com.oplus.appcompat.texture_effect.Enable", false)` → **`false`** (undeclared across all 304 partition configs + `pm_features.txt` + Phase 04 `content query`).
  - `WINDOW_BACKGROUND_BLUR_ENABLE` → **`true`** at `1`/`2`, `false` at `3`/`4`.
  - **Spotlight effect** (`MATERIAL_BLUR_ENABLE && MATERIAL_FEATURE_ENABLE`) → **`false`** at all tiers.
  - **Caustic shadow** (`MATERIAL_STROKE_ENABLE && MATERIAL_FEATURE_ENABLE`) → **`false`** at all tiers.
- **Bundled Copies Verified (different call signatures across APKs!):**
  - `SystemUI`: `COUIMaterialStateManager.java:33` (`AppFeatureProviderUtils.getBoolean(..., false)`)
  - `SystemUIPlugin`: `com/coui/appcompat/a.java:202` (`AbstractC0324kl.u(cr, "com.oplus.appcompat.texture_effect.Enable", "boolean")`, default `null→false`)
  - `ColorfulEngine`: `COUIMaterialStateManager.java:186` (`AppFeatureProviderUtils.c(cr, ..., false)`)
  - `UXDesign`: `COUIMaterialStateManager.java:394` (`AppFeatureProviderUtils.c(cr, ..., false)`)
  - `OplusLauncher`: `COUIMaterialStateManager.java:344` (`AppFeatureProviderUtils.getBoolean(cr, ..., false)`)
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`, `IMPLEMENTATION_DEPENDENT`

### `L-CON-CU-02` — `COUIMaterialEffect` & Material Ecosystem Nomenclature
- **Evidence Level:** `VERIFIED` (Phase 03 `ws3.1-systemui.md` §4.4, `ws3.4-material-graphics.md` §2.1/§2.4)
- **Finding:** No `Acrylic`, `LiquidAcrylic`, or `OplusControlCenter` class exists in `SystemUI.apk` (0 hits for `acrylic`). The shipped implementation is the COUI material state machine: `COUIMaterialEffect`, `COUIMaterialBlurEffect`, `COUIMaterialStrokeEffect`, `COUIMaterialThemeBlurEffect` + `com.oplusos.systemui.common.blurability.*` (`BlurConfig`, `AutoBlurDrawable`).
- **Downstream consumers of `FeatureOption.getEnableMaterialFeature()` in SystemUI:** only 3 — `VolumeMaterialCapability`, `OplusQsBaseMediaPanelView`, and `OplusMediaViewPagerAdapter`.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-CU-03` — Cross-Version Comparison: ColorOS 15 (`NewSoundRecorder.apk`) vs ColorOS 17

| Dimension | ColorOS 15 (`RMX3943_15.0.0.1011(EX01)`, `NewSoundRecorder.apk`, spec §5.2) | ColorOS 17 (`RMX3943_17.0.0.110(EX01)`, Phase 03) |
|---|---|---|
| **Enum / Tier Names** | `com.coui.appcompat.uiutil.AnimLevel`: `HIGN_END=1`, `MID_END=2`, `LOW_END=3`, `ULTRA_LOW_END=4` (`0x35feec`) | `UXDesign` `r0.java`: `ANIMATION_LEVEL_A_PLUS=1`, `ANIMATION_LEVEL_A=2`, `ANIMATION_LEVEL_B_PLUS=3`, `ANIMATION_LEVEL_B=4` |
| **Blur Threshold** | `UIUtil.confirmLevelAnim()` (`0x361620`): `cached <= threshold`, excludes `-1`; `ANIM_LEVEL_SUPPORT_BLUR_MIN` = `MID_END` (`2`) | `COUIMaterialStateManager.isLowAnimationLevel()`: `!(1 <= level < 3)` (i.e. `1`/`2` eligible, `3`/`4` disabled) |
| **Smooth Round Corner Formula** | `versionSupported && (animLevel < 3 \|\| upgradeAnimLevel < 3) && (defaultSmoothWeight / 100.0 != 2.0)` (`0x30fda0`) | `RoundCornerUtil.isSmoothRoundRectOn()` & `OplusSmoothRoundedManager.<clinit>`: identical `(ANIM_LEVEL < 3 \|\| UPGRADE_ANIM_LEVEL < 3) && (DEFAULT_G1_WEIGHT != 2.0f)` |
| **Property Defaults** | `persist.sys.oplus.anim_level=3`, `upgrade_anim_level=3`, `default_smooth_weight=170` | Same defaults (`3`, `3`, `170`) |
| **Version Gate** | `SDK_INT > 31 && COUI OS version code >= 34` (`0x30ff18`) | Not separately re-checked in Phase 03 summary (`UNKNOWN` whether exact subversion guard changed) |
| **Caching** | Static cached | Static cached (`sIsSmoothOn` / `sCurrentAnimLevel`) |
| **Evidence Level** | `VERIFIED` (spec §5.2 SHA-256 `c7fd300649ba...`) | `VERIFIED` (Phase 03 `F-3.1-09`, `F-3.3-06`, `F-3.5-01`) |

### `L-CON-CU-04` — `UXDesign` `r0.h(Context)` & `com.oplus.blur.support_upgrade_anim_material_blur`
- **Evidence Level:** `VERIFIED` (Phase 03 `ws3.4-material-graphics.md` §2.4, `feature-gate-precedence.md`)
- **Expression:** `AppFeature("com.oplus.blur.support_upgrade_anim_material_blur", false) || (anim_level in {1, 2})`.
- **RMX3943 State:** Feature is undeclared (`false`), so `1`/`2` return `true` solely via the `OR` branch; `3`/`4` return `false`.
- **Settings Writers (`UXDesign`):** `a9/p.java` (`MaterialBlurFragment`) and `c9/a.java` read/write `system_material_blur_enable`, `system_material_stroke_enable`, `animationBlurrySwitch`, and `system_material_blur_changed_by_user`.
- **Taxonomy:** `COSMETIC`, `IMPLEMENTATION_DEPENDENT`

## Unresolved Gaps
- `com.coui.appcompat.uiutil.AnimLevel` enum class name itself was **not** specifically recorded as checked in Phase 03 ColorOS 17 APKs (`UNKNOWN` whether `HIGN_END` spelling persists in ColorOS 17's bundled COUI copies or was replaced by `UXDesign` `r0.java`).
- `RoundCornerUtil.isVersionSupport()` exact `SDK_INT` / COUI OS version thresholds in ColorOS 17 were not printed in Phase 03 summaries (`UNKNOWN`).
- Exact bytecode/line differences between `SystemUI`, `UXDesign`, `ColorfulEngine`, and `OplusLauncher` copies of `COUIMaterialStateManager` beyond the `texture_effect.Enable` lookup call sites are not enumerated in the repo.
