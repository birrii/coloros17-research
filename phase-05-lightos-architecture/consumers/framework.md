# Consumers — Framework (`framework.jar` / `oplus-framework.jar`)

> **Scope & Provenance:** Read-only Phase 05.1 synthesis of verified static reverse-engineering outputs from Phase 03 (`ws3.3-framework.md`, `ws3.5-overlays-config.md`, `research.db`, `property-consumers.md`, `feature-gate-precedence.md`) and Phase 04 runtime logs (`findings.md`, `evidence-log.md`). Raw RMX3943 APKs/JARs are not checked into this repository; every line/offset cited below originates from the Phase 03 decompiled/baksmali ledger for `RMX3943_17.0.0.110(EX01)` (`RE6092`, ColorOS 17 / Android 17 / API 37, `GDPR_realme-Light`).

## Summary Table

| # | Consumer Class & Method | Artifact | Gate / Identifier(s) | Caching | Effective State on RMX3943 | Section 14 Taxonomy | Evidence Level |
|---|---|---|---|---|---|---|---|
| 1 | `OplusBlurViewUtils.isSupportBlur()` | `oplus-services.jar` (framework blur helper) | `ro.oplus.gaussianlevel`, `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` | `<clinit>` + per-call | `false` at all `anim_level` (1–4) | `COSMETIC`, `PERFORMANCE`, `HARDWARE_DEPENDENT` | `VERIFIED` |
| 2 | `OplusPlatformLevelUtils` (`getPlatformAnimationLevel()`, `getPlatformGaussianLevel()`) | `oplus-framework.jar` | `ro.oplus.lightos`, `ro.oplus.animationlevel`, `ro.oplus.gaussianlevel` | `<clinit>` (once per process) | Anim=`1` (`LEVEL_LOW`), Gauss=`1` | `COSMETIC`, `PERFORMANCE`, `HARDWARE_DEPENDENT` | `VERIFIED` |
| 3 | `OplusAnimationUtils.getPlatformAnimation()` | `oplus-framework.jar` | `OplusPlatformLevelUtils.getPlatformAnimationLevel()`, `oplus.software.windowanimaiton.low.end.config` | Per call (reads cached platform level) | Always returns `_low` res IDs (`201982011`–`201982014`) | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 4 | `OplusSmoothRoundedManager` (`SMOOTH_ON`) | `oplus-framework.jar` | `persist.sys.oplus.anim_level`, `persist.sys.oplus.upgrade_anim_level`, `persist.sys.oplus.default_smooth_weight` | `<clinit>` | `false` at `3`/`4`; **`true`** at `1`/`2` | `COSMETIC` | `VERIFIED` |
| 5 | `RoundCornerUtil.isSmoothRoundRectOn()` | COUI lib (bundled in SystemUI/SystemUIPlugin/apps) | `persist.sys.oplus.anim_level`, `persist.sys.oplus.upgrade_anim_level`, `persist.sys.oplus.default_smooth_weight` | Static cached | `false` at `3`/`4`; **`true`** at `1`/`2` | `COSMETIC` | `VERIFIED` |
| 6 | `SpringScrollHelper` | `oplus-framework.jar` | `persist.sys.oplus.anim_level` | `<clinit>` | Stiffness `2300.0d` (`3`/`4`) vs `1500.0d` (`1`/`2`) | `COSMETIC` | `VERIFIED` |
| 7 | `InternalPopupWindowExtImpl.shouldUseSmoothCorner()` | `oplus-framework.jar` | `persist.sys.oplus.anim_level` | Dynamic per call | **`true` only at `4`**; `false` at `1`/`2`/`3` | `COSMETIC`, `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| 8 | `GlobalUniRenderRUSHelper` | `oplus-services.jar` | `AdaptiveSmoothAnimUtils.S_ANIMATION_LEVEL`, `sys_global_uni_render_list.xml` | Boot + RUS update | Forces ComposeUni props to `false`/`0` (XML absent) | `IMPLEMENTATION_DEPENDENT`, `PERFORMANCE` | `VERIFIED` |
| 9 | `OplusViewCacheRusHelper.isDeviceEnableViewCache()` | `oplus-services.jar` | `persist.sys.oplus.anim_level` | `<clinit>` | Enabled at `2`/`3`/`4`; **disabled at `1`** | `PERFORMANCE` | `VERIFIED` |
| 10 | `RenderNode.setBackgroundRenderEffect()` | `framework.jar` | `persist.sys.oplus.anim_level` | Dynamic per call | Rejects `> 2` (`3`/`4`); unlocks `1`/`2` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 11 | `LocalFloatingToolbarPopupExtImpl` | `oplus-framework.jar` | `persist.sys.oplus.anim_level` | `<clinit>` | Material blur params enabled only at `1`/`2` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 12 | `TransitionAnimationExtImpl` | `oplus-framework.jar` | `oplus.software.windowanimaiton.light` | Static feature read | Disables rounded corners on XML window anims | `COSMETIC` | `VERIFIED` |

---

## Detailed Consumer Records

### `L-CON-FW-01` — `OplusBlurViewUtils.isSupportBlur()`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-07`, `ws3.3-framework.md` §3.7)
- **Firmware / Device:** `RMX3943_17.0.0.110(EX01)` / `RMX3943` (`RE6092`)
- **Package / Artifact:** `oplus-services.jar` (`com.android.server.wm.floathandle.OplusBlurViewUtils`)
- **Configuration Mechanism:** `ro.oplus.gaussianlevel` via `OplusPlatformLevelUtils.getPlatformGaussianLevel()` + `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL`
- **Source Class / Method:** `com.android.server.wm.floathandle.OplusBlurViewUtils.isSupportBlur()` / `getGaussianLevelSupport()`
- **Technical Explanation:** Combines `S_ANIMATION_LEVEL` (`LIGHT_OS_ANIM_LEVEL = ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION && (3 || 4)`) with `getGaussianLevelSupport()`, which checks `OplusPlatformLevelUtils.getPlatformGaussianLevel() != 1`. Because `ro.oplus.gaussianlevel=1` on RMX3943, `getGaussianLevelSupport()` is unconditionally `false`, pinning `isSupportBlur()` to `false` across all `persist.sys.oplus.anim_level` values (1–4).
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`, `HARDWARE_DEPENDENT`
- **Relevance to RMX3943 / Blurnie:** Direct conflict with Launcher's `ui.gdg.gdi()` (which flips `true` at `anim_level=1`). Blurnie must treat framework `OplusBlurViewUtils.isSupportBlur()` as an independent hard deny from `persist.sys.oplus.anim_level`.

### `L-CON-FW-02` — `OplusPlatformLevelUtils`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-02`, `F-3.3-03`, `ws3.3-framework.md` §3.2)
- **Firmware / Device:** `RMX3943_17.0.0.110(EX01)` / `RMX3943`
- **Package / Artifact:** `oplus-framework.jar` (`classes.dex`, SHA-256 `2a28d4afc87b...`)
- **Source Class / Method:** `com.oplus.util.OplusPlatformLevelUtils` (`<clinit>`, `getPlatformAnimationLevel()`, `getPlatformGaussianLevel()`)
- **Line / Offset:** `OplusPlatformLevelUtils.java:28-32, 187-208`; smali `896-984`
- **Minimal Excerpt / Logic:**
  - `<clinit>` reads `IS_LIGHT_OS = getBoolean("ro.oplus.lightos", false)` (`true`), `ANIMATION_LEVEL = getInt("ro.oplus.animationlevel", 0)` (`0`), `GAUSSIAN_LEVEL = getInt("ro.oplus.gaussianlevel", 0)` (`1`).
  - `getPlatformAnimationLevel()`: returns `ANIMATION_LEVEL` if in `[1..3]`; else if `IS_LIGHT_OS` returns `1`; else `sGpuLevel` (`2` or `3`), fallback `3`.
  - `getPlatformGaussianLevel()`: returns `GAUSSIAN_LEVEL` if in `[1..3]`; else `sGpuLevel` if `!= -1`, fallback `3`.
- **Critical Scale Inversion:** Here `1 = LEVEL_LOW`, `2 = LEVEL_MIDDLE`, `3 = LEVEL_HIGH`. In `persist.sys.oplus.anim_level`, `1 = A+ (highest)`, `4 = B (lowest)`. **Never assume a shared numeric ordering.**
- **Dependencies:** `ro.oplus.lightos`, `ro.oplus.animationlevel`, `ro.oplus.gaussianlevel`. Does **not** read `persist.sys.oplus.anim_level` or `sys.oplus.*`.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`, `HARDWARE_DEPENDENT`
- **Relevance to RMX3943 / Blurnie:** Central immutable platform tier anchor. On RMX3943 it always returns `(1, 1)`, pinning every downstream platform-level consumer to Light/Low regardless of `persist.sys.oplus.anim_level`.

### `L-CON-FW-03` — `OplusAnimationUtils.getPlatformAnimation()`
- **Evidence Level:** `VERIFIED` (Phase 03 `ws3.3-framework.md` §3.8, `ws3.5-overlays-config.md` §4, `F-3.5-03`)
- **Firmware / Device:** `RMX3943_17.0.0.110(EX01)` / `RMX3943`
- **Package / Artifact:** `oplus-framework.jar` & `oplus-framework-res`
- **Source Class / Method:** `com.oplus.util.OplusAnimationUtils.getPlatformAnimation()`
- **Condition:** `OplusPlatformLevelUtils.getPlatformAnimationLevel() == 1 || hasFeature("oplus.software.windowanimaiton.low.end.config")` (exact OEM spelling preserved; undeclared on RMX3943).
- **Effective Substitution (`res/anim/`):**
  - `oplus_open_slide_enter` (`201981966`) → `oplus_open_slide_enter_low` (`201982011`): 283 ms, `25%→0%`, fade-in 100 ms `0.0→1.0`
  - `oplus_open_slide_exit` (`201981969`) → `oplus_open_slide_exit_low` (`201982012`): 283 ms, `0%→-6.5%`, alpha `1.0→0.7`
  - `oplus_close_slide_enter` (`201981972`) → `oplus_close_slide_enter_low` (`201982013`): 162 ms, `-6.5%→0%`, alpha `0.7→1.0`
  - `oplus_close_slide_exit` (`201981973`) → `oplus_close_slide_exit_low` (`201982014`): 183 ms, `0%→50%` linear, alpha 105 ms `1.0→0.0` (`startOffset=78ms`)
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`
- **Relevance to RMX3943 / Blurnie:** Major source of mixed-mode mismatch at `anim_level=1`: window slides stay in the 162–283 ms `_low` vocabulary even when Launcher switches to flagship `ta.gdx` springs.

### `L-CON-FW-04` — `OplusSmoothRoundedManager` (`SMOOTH_ON`)
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-06`, `ws3.3-framework.md` §3.5)
- **Package / Artifact:** `oplus-framework.jar` (`classes.dex`)
- **Source Class / Method:** `com.oplus.view.OplusSmoothRoundedManager.<clinit>` (`:21-28`; smali `:39-99`)
- **Condition:** `SMOOTH_ON = (ANIM_LEVEL < 3 || UPGRADE_ANIM_LEVEL < 3) && (DEFAULT_G1_WEIGHT != 2.0f)` with property fallbacks `persist.sys.oplus.anim_level=3`, `persist.sys.oplus.upgrade_anim_level=3`.
- **Caching:** Static `<clinit>` (once per process).
- **Effective State:** `false` at `3`/`4`; flips `true` at `1`/`2`.
- **Taxonomy:** `COSMETIC`
- **Relevance to RMX3943 / Blurnie:** Creates a corner-geometry split against `OplusWindowAnimationManager.getWindowCornerRadius() = 0.0f` (`oplus.software.windowanimaiton.light`) and `InternalPopupWindowExtImpl`.

### `L-CON-FW-05` — `RoundCornerUtil.isSmoothRoundRectOn()`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.1-09`, `ws3.1-systemui.md` §3)
- **Package / Artifact:** Bundled COUI library (`SystemUI.apk`, `SystemUIPlugin.apk` clone `Hc.s()`, and other COUI apps)
- **Source Class / Method:** `com.coui.appcompat.roundcorner.RoundCornerUtil.isSmoothRoundRectOn()`
- **Condition:** Same formula as `OplusSmoothRoundedManager`: reads `persist.sys.oplus.anim_level` (default `3`), `persist.sys.oplus.upgrade_anim_level` (default `3`), and `persist.sys.oplus.default_smooth_weight` (`170`). Flips `sIsSmoothOn` from `false` (`3`/`4`) → `true` (`1`/`2`).
- **Note:** See [coui.md](file:///home/antigravity/birrii/coloros17-research/phase-05-lightos-architecture/consumers/coui.md) for cross-version comparison with ColorOS 15 `NewSoundRecorder.apk`.
- **Taxonomy:** `COSMETIC`

### `L-CON-FW-06` — `SpringScrollHelper`
- **Evidence Level:** `VERIFIED` (Phase 03 `ws3.3-framework.md` §3.7)
- **Package / Artifact:** `oplus-framework.jar`
- **Source Class / Method:** `SpringScrollHelper` (`<clinit>`, `:154-164`)
- **Condition:** `isLowPerformanceLevel() = (ANIMATION_LEVEL == 3 || ANIMATION_LEVEL == 4)`. Stiffness = `2300.0d` (`3`/`4`) vs `1500.0d` (`1`/`2`).
- **Taxonomy:** `COSMETIC`

### `L-CON-FW-07` — `InternalPopupWindowExtImpl.shouldUseSmoothCorner()`
- **Evidence Level:** `VERIFIED` (Phase 03 `ws3.3-framework.md` §3.7)
- **Package / Artifact:** `oplus-framework.jar`
- **Source Class / Method:** `com.android.internal.policy.InternalPopupWindowExtImpl.shouldUseSmoothCorner()` (smali `:233-265`)
- **Condition:** Dynamically reads `persist.sys.oplus.anim_level` (default `-1`); returns **`true` ONLY when `animLevel > 3` (`4`)**. Returns `false` at `1`, `2`, `3`.
- **Taxonomy:** `COSMETIC`, `IMPLEMENTATION_DEPENDENT`
- **Contradictory / Surprising Detail:** Inverted relative to `OplusSmoothRoundedManager` / `RoundCornerUtil`, which enable smooth corners at `< 3` (`1`/`2`).

### `L-CON-FW-08` — `GlobalUniRenderRUSHelper`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-14`, `ws3.3-framework.md` §2.7/§3.7; Phase 04 `F-4.07`)
- **Package / Artifact:** `oplus-services.jar`
- **Source Class / Method:** `com.android.server.wm.GlobalUniRenderRUSHelper` (`init`/`resetOldProp`/`updateUniRenderFunSwitch`)
- **Condition:** Reads `AdaptiveSmoothAnimUtils.S_ANIMATION_LEVEL` and checks RUS XML `sys_global_uni_render_list.xml` (`<item support_anim_level="..."/>`). Because the XML is absent on RMX3943, `resetOldProp()` forces:
  - `persist.sys.unirender.composeuni.enable=false`
  - `sys.unirender.composeuni.boot=0`
  - `sys.unirender.com.android.launcher.enable=0`
- **Runtime Confirmation:** All three values confirmed at runtime in Phase 04 `S0.1` (`evidence-log.md:12-13`).
- **Taxonomy:** `IMPLEMENTATION_DEPENDENT`, `PERFORMANCE`

### `L-CON-FW-09` — `OplusViewCacheRusHelper.isDeviceEnableViewCache()`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-09`, `ws3.3-framework.md` §3.7)
- **Package / Artifact:** `oplus-services.jar`
- **Source Class / Method:** `com.android.server.wm.viewcache.OplusViewCacheRusHelper.isDeviceEnableViewCache()` (`<clinit>`, `:280`)
- **Condition:** `sDebugViewCache && (sAnimationLevel == 2 || sAnimationLevel == 3 || sAnimationLevel == 4)`.
- **Performance Impact:** **Disabled at `anim_level = 1`**, enabled at `2`/`3`/`4`. Regresses ViewCache reuse (CPU/inflation/memory-churn trade-off) uniquely when forced to level `1`.
- **Taxonomy:** `PERFORMANCE`

### `L-CON-FW-10` — `android.graphics.RenderNode.setBackgroundRenderEffect()`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-01`, `ws3.3-framework.md` §3.1)
- **Package / Artifact:** `framework.jar` (`classes2.dex`, `RenderNode.java:748-756`, smali `:1825-1869`)
- **Condition:** Dynamic per-call `SystemProperties.getInt("persist.sys.oplus.anim_level", -1)`. If `> 2` (`3` or `4`), logs `"setBackgroundRenderEffect() is only available for anim_level 1 or 2, but current anim_level is ..."` and returns `false`.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`
- **Relevance to RMX3943 / Blurnie:** Hard framework gate for Path A HWUI backdrop `RenderEffect` shaders across SystemUI, SystemUIPlugin, COUI, and Launcher.

## Unresolved Gaps
- `OplusViewCacheRusHelper`'s exact runtime `sDebugViewCache` value on RMX3943 was not separately dumped in Phase 04.
- `framework-graphics.jar` on RMX3943 is a 4,073 B empty stub (`ws3.3-framework.md` §1); no consumers exist there.
- Exact `OplusAnimationUtils` bytecode line numbers for `oplus.software.windowanimaiton.low.end.config` vs `getPlatformAnimationLevel()` should be re-checked if raw `oplus-framework.jar` is later inspected.
