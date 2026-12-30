# Animation Level Scales & Cross-Subsystem Reconciliation

**Target Environment:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`, SoC `MT6835` (Dimensity 6300)  
**Phase:** 05.1 — LightOS Architecture & Capability Classification (read-only analysis)  
**Evidence Base:** Phase 03 static reverse engineering (`ws3.1`–`ws3.6`, `property-consumers.md`, `evidence.jsonl`), Phase 04 runtime findings (`findings.md`), and Phase 02 historical firmware comparison (`RMX3943_15.0.0.1011(EX01)`).

> [!IMPORTANT]
> ColorOS 17 does **not** use a single universal numeric ordering for animation or blur levels. A value of `1` means **highest/flagship** in `persist.sys.oplus.anim_level` and historical COUI `AnimLevel`, while `1` means **lowest/LightOS** in `ro.oplus.animationlevel` / `getPlatformAnimationLevel()` and `ro.oplus.gaussianlevel` / `getPlatformGaussianLevel()`. Never assume numeric equivalence across subsystems.

---

## 1. Master Scale Comparison Matrix

| Identifier / API | Direction (`1` = ?) | Observed / Stock Value (`RMX3943`) | Default When Unset | Accepted Values | Cache / Read Timing | Evidence Level |
|---|---|---|---|---|---|---|
| `persist.sys.oplus.anim_level` | **Descending quality** (`1` = A+ flagship, `4` = B LightOS low) | Stock `my_product/build.prop:250` = `4`; live `getprop.txt:1489` = `3` | Varies by reader: `-1`, `0`, or `3` (see §3) | `1, 2, 3, 4` | Mixed: `<clinit>` static cache in most classes; dynamic per call in `RenderNode`, `OplusViewSeamlessTransition`, `InternalPopupWindowExtImpl`, `ViewSeamlessSpringConfigFactory` | **VERIFIED** (`F-3.1-01`..`F-3.3-10`, `property-consumers.md`) |
| `ro.oplus.animationlevel` → `OplusPlatformLevelUtils.getPlatformAnimationLevel()` | **Ascending quality** (`1` = `LEVEL_LOW`, `3` = `LEVEL_HIGH`) | Property **unset** (`0`) → `ro.oplus.lightos=true` forces return `1` (`LEVEL_LOW`) | `0` → `IS_LIGHT_OS` branch (`1`) else `sGpuLevel` (`2`/`3`), fallback `3` | `1, 2, 3` | Static `<clinit>` in `OplusPlatformLevelUtils` (`oplus-framework.jar`) | **VERIFIED** (`F-3.3-02`, `ws3.3-framework.md` §3.2) |
| `ro.oplus.gaussianlevel` → `OplusPlatformLevelUtils.getPlatformGaussianLevel()` | **Ascending quality** (`1` = low / unsupported, `3` = high) | `my_product/build.prop:105,130` = `1` | `0` → `sGpuLevel` if `!= -1`, fallback `3` | `1, 2, 3` | Static `<clinit>` in `OplusPlatformLevelUtils` (`oplus-framework.jar`) | **VERIFIED** (`F-3.3-03`, `ws3.3-framework.md` §3.2) |
| `persist.sys.oplus.upgrade_anim_level` | **Descending quality** (matches `anim_level`) | Not pinned in inspected `RMX3943` XML/build.prop; fallback `3` | `3` in `OplusSmoothRoundedManager` & `RoundCornerUtil` | `1, 2, 3, 4` (compared `< 3`) | Static `<clinit>` | **VERIFIED** (`F-3.1-09`, `ws3.3-framework.md` §3.5) |
| `persist.sys.oplus.default_smooth_weight` | Weight ratio (`value / 100.0`; `200` → `2.0f` disables smooth corners) | Historical call-site fallback `170` (`RMX3943_15.0.0.1011`) | `170` (historical); ColorOS 17 `DEFAULT_G1_WEIGHT` checked `!= 2.0f` | Float/int weight (`!= 2.0f` enables) | Static `<clinit>` | **VERIFIED** (`ws3.3-framework.md` §3.5; historical spec §5.2) |
| `debug.systemui.gaussblur_level` | **Descending quality** (overrides `anim_level` inside `ScrimUtil`) | Unset (`-1`) on stock baseline | `-1` (defers to `persist.sys.oplus.anim_level`) | `1`–`4` (community also documents `5` light solid, `6` broken shade) | Static `<clinit>` in `ScrimUtil` (`SystemUI.apk`) | **VERIFIED** (`F-3.1-01`, `ws3.1-systemui.md` §1) |
| `debug.systemui.anim_level` | **Descending quality** (overrides `anim_level` inside `SystemUIPlugin` Capsule) | Unset (`-1`) on stock baseline | `-1` (defers to `persist.sys.oplus.anim_level`) | `1` (`blurRadius` anim), `<=2` (smooth icons) | Static `<clinit>` in `com.oplus.systemui.plugins.common.util.a` | **VERIFIED** (`F-3.1-10`, `ws3.1-systemui.md` §1) |
| `com.coui.appcompat.uiutil.AnimLevel` (historical RMX3943 Android 15) | **Descending quality** (`HIGN_END=1`, `MID_END=2`, `LOW_END=3`, `ULTRA_LOW_END=4`) | Bundled inside `NewSoundRecorder.apk` (`com.coloros.soundrecorder`) | `-1` excluded by `confirmLevelAnim()` | `1, 2, 3, 4` | Cached statically in `UIUtil` | **VERIFIED** (historical Phase 02 spec §5.2) |
| `sys.oplus.anim_level` | *No active scale* | `getprop.txt:3142` = `1` | N/A | N/A | **0 consumers, 0 producers** in acquired firmware | **VERIFIED** (inert; `ws3.3-framework.md` §2.1, `F-4.07`) |

---

## 2. Detailed Scale Reconciliation

### 2.1 `persist.sys.oplus.anim_level` (Primary UI Stack Scale)
- **Finding ID:** `ANIM-LVL-01` | **Evidence:** `VERIFIED`
- **Semantics across OPlus UI stack:**
  - `1` = **A+** (flagship / highest fidelity; COUI `HIGN_END`)
  - `2` = **A** (mid-high / balanced; COUI `MID_END`)
  - `3` = **B+** (LightOS high; COUI `LOW_END`; **live snapshot value** on `RMX3943`)
  - `4` = **B** (LightOS low; COUI `ULTRA_LOW_END`; **stock `my_product/build.prop:250` value** on `RMX3943`)
- **Stock vs live discrepancy:** `my_product/build.prop:250` ships `4`, whereas the captured runtime `getprop.txt:1489` holds `3`. No static producer explaining the `4 → 3` shift was found in the acquired firmware XMLs (may be written by a boot-time service, OTA migration, or user/tooling test).
- **Relevance to RMX3943:** This is the **only** tier property with widespread active consumers (18 `property_consumers` rows across 9 packages / 21 direct reader symbols).

### 2.2 Inverted Platform Scales (`ro.oplus.animationlevel` and `ro.oplus.gaussianlevel`)
- **Finding ID:** `ANIM-LVL-02` | **Evidence:** `VERIFIED` (`F-3.3-02`, `F-3.3-03`)
- **Source:** `oplus-framework.jar`, `com.oplus.util.OplusPlatformLevelUtils` (`classes.dex`, Java `:28-32, 187-208`; smali `:896-984`).
- **Critical inversion:** `OplusPlatformLevelUtils` **never reads `persist.sys.oplus.anim_level`**. Its numeric ordering is **strictly inverted**:

| `getPlatformAnimationLevel()` | Meaning | Equivalent `persist.sys.oplus.anim_level` | `getPlatformGaussianLevel()` | Meaning in `ScrimUtil` Fallback |
|---|---|---|---|---|
| `1` | `LEVEL_LOW` (LightOS) | `3` or `4` (coarse) | `1` | `isLowGaussianLevel()` (`>= 3`) |
| `2` | `LEVEL_MIDDLE` | `2` | `2` | `isMiddleGaussianLevel()` (`== 2`) |
| `3` | `LEVEL_HIGH` | `1` | `3` | `isHighGaussianLevel()` (`== 1`) |

- **Exact `getPlatformAnimationLevel()` branch logic:**
  1. Read `ANIMATION_LEVEL = SystemProperties.getInt("ro.oplus.animationlevel", 0)` (`0` on `RMX3943`).
  2. Read `IS_LIGHT_OS = SystemProperties.getBoolean("ro.oplus.lightos", false)` (`true` on `RMX3943`).
  3. If `ANIMATION_LEVEL ∈ [1, 3]` → return `ANIMATION_LEVEL`.
  4. Else if `IS_LIGHT_OS == true` → return `1` (`const/4 v2, 0x1`).
  5. Else return `sGpuLevel` (`2` or `3`), fallback `3`.
- **Exact `getPlatformGaussianLevel()` branch logic:**
  1. Read `GAUSSIAN_LEVEL = SystemProperties.getInt("ro.oplus.gaussianlevel", 0)` (`1` on `RMX3943`).
  2. If `GAUSSIAN_LEVEL ∈ [1, 3]` → return `GAUSSIAN_LEVEL` (`1` on `RMX3943`).
  3. Else return `sGpuLevel` if `!= -1`, fallback `3`.
- **Effect of `MT6835` contradiction:** Although `MT6835` (Dimensity 6300) is classified as middle CPU/GPU in `oplus-framework-res` (`persist.sys.oplus.platformlevel=c:2,g:2`), `ro.oplus.lightos=true` and `ro.oplus.gaussianlevel=1` override `sGpuLevel` and pin both platform helpers to `1` (`LEVEL_LOW`) across all values of `persist.sys.oplus.anim_level`.

### 2.3 Companion & Override Properties
- **`persist.sys.oplus.upgrade_anim_level`** (`ANIM-LVL-03`, `VERIFIED`):
  - Read in `<clinit>` by `OplusSmoothRoundedManager` (`oplus-framework.jar`, default `3`) and `RoundCornerUtil.isSmoothRoundRectOn()` (`SystemUI.apk` / `SystemUIPlugin.apk`, default `3`).
  - Expression: `(ANIM_LEVEL < 3 || UPGRADE_ANIM_LEVEL < 3) && (DEFAULT_G1_WEIGHT != 2.0f)`.
  - Notice the logical **`OR`**: setting `upgrade_anim_level < 3` can turn on smooth corners even if `anim_level` stays `>= 3`, provided `DEFAULT_G1_WEIGHT != 2.0f`.
- **`persist.sys.oplus.default_smooth_weight`** (`ANIM-LVL-04`, `VERIFIED` historical / `INFERRED` current mapping):
  - In historical `RMX3943_15.0.0.1011` (`NewSoundRecorder.apk`, `RoundCornerUtil.isSmoothRoundRectOn()` at `0x30fda0`), fallback is `170`, and smooth corners require `(defaultSmoothWeight / 100.0 != 2.0)`.
  - In ColorOS 17 `OplusSmoothRoundedManager.<clinit>`, the field is named `DEFAULT_G1_WEIGHT` and compared with `2.0f` (`cmpl-float`). The exact fallback integer literal in ColorOS 17 `OplusSmoothRoundedManager` was not recorded in Phase 03 excerpts (`UNKNOWN` whether changed from `170`).
- **`debug.systemui.gaussblur_level`** (`ANIM-LVL-05`, `VERIFIED`):
  - Read once at SystemUI boot in `ScrimUtil.<clinit>` (`SystemUI.apk`, default `-1`).
  - Precedence: `DEBUG_LEVEL != -1` overrides `persist.sys.oplus.anim_level`; if both are `-1`, falls back to `OplusPlatformLevelUtils.getPlatformGaussianLevel()`.
  - Because `ScrimUtil` caches statically, changing this property requires restarting `com.android.systemui`.
- **`debug.systemui.anim_level`** (`ANIM-LVL-06`, `VERIFIED`):
  - Read once in `com.oplus.systemui.plugins.common.util.a.<clinit>` (`SystemUIPlugin.apk`, default `-1`).
  - Overrides `persist.sys.oplus.anim_level` specifically for LiveAlert / Capsule (`a()` checks `== 1` for blurRadius animation in `C0805n`; `b()` checks `<= 2` for smooth icon drawables in `CapsuleView`).
  - Does **not** affect `ScrimUtil`, `OplusLauncher`, or framework consumers.

### 2.4 Historical COUI `AnimLevel` (Android 15 Baseline Comparison)
- **Finding ID:** `ANIM-LVL-07` | **Evidence:** `VERIFIED` (historical `RMX3943_15.0.0.1011(EX01)`, not assumed identical to ColorOS 17)
- **Artifact:** `/my_stock/app/NewSoundRecorder/NewSoundRecorder.apk` (`com.coloros.soundrecorder`, `SHA-256: c7fd300649ba8b3373fe38e1236c3b65901e3866d0ed14c412629430a862dd27`).
- **Enum (`com.coui.appcompat.uiutil.AnimLevel`, exact OEM spelling preserved):**
  ```java
  HIGN_END      = 1   // note OEM typo: HIGN_END (preserved verbatim)
  MID_END       = 2
  LOW_END       = 3
  ULTRA_LOW_END = 4
  ```
- **Key DEX `code_item` offsets (Android 15):**
  - `AnimLevel.<clinit>`: `0x35feec`
  - `UIUtil.getAnimLevelVersion()`: `0x361884`
  - `UIUtil.confirmLevelAnim()`: `0x361620` (accepts `cachedLevel <= threshold`, excluding fallback `-1`)
  - `RoundCornerUtil.isVersionSupport()`: `0x30ff18` (checks `SDK_INT > 31 && COUI OS version code >= 34`)
  - `RoundCornerUtil.isSmoothRoundRectOn()`: `0x30fda0`
  - `RoundCornerUtil.getSystemProp()`: `0x30ffd0`
- **Comparison with ColorOS 17:** The 1..4 descending enum semantics persist directly into ColorOS 17 (`COUIMaterialStateManager.getAnimLevelVersion()`, `OplusShellStartingWindowUtils`, `ViewSeamlessSpringConfigFactory`), where `1` = A+ (`HIGN_END`), `2` = A (`MID_END`), `3` = B+ (`LOW_END`), `4` = B (`ULTRA_LOW_END`). In ColorOS 17, `ANIM_LEVEL_SUPPORT_BLUR_MIN` / `isLowAnimationLevel()` similarly cuts between `2` and `3` (`1 <= l && l < 3`).

### 2.5 Divergent Unset Defaults (Why "Missing" Is Non-Uniform)
Because every reader supplies its own default argument to `SystemProperties.getInt("persist.sys.oplus.anim_level", default)`, an unset or invalid property does **not** put the system into a single fallback tier:

| Default Passed | Consumers | Resulting Tier When Property Missing/Invalid |
|---|---|---|
| `-1` | `ScrimUtil`, `RenderNode`, `NotificationManagerService`, `OplusViewSeamlessTransition`, `InternalPopupWindowExtImpl`, `ui.gdg`, `QSPanelAnimatorManager`, `COUIMaterialStateManager` | Diverges! `RenderNode` **allows** HWUI blur (`-1 <= 2`); `OplusViewSeamlessTransition` **enables** (`-1 <= 3`); `NMS` sets `IS_LOW_ANIM_LEVEL=false` (loses UX boost); `ScrimUtil` falls back to `getPlatformGaussianLevel()` (`1` → low!); `ui.gdg.gdg()` marks invalid (`false`) |
| `0` | `AdaptiveSmoothAnimUtils`, `OplusViewCacheRusHelper`, `ActivityOptionsExtImpl` | `LIGHT_OS_ANIM_LEVEL=false`, `HIGH_PERFORMANCE_ANIM_LEVEL=false`, `ENABLE_SPRING_SLIDE_ANIM=true`, **ViewCache disabled** (`0` not in `{2,3,4}`), `ENABLE_SHORTCUT_CONTINUOUS=false` |
| `3` | `OplusSmoothRoundedManager`, `RoundCornerUtil` | Treated as B+ (`3`): `SMOOTH_ON=false` (unless `upgrade_anim_level < 3`) |

---

## 3. Inert / Obsolete Properties Often Confused With Animation Levels

| Property | Live Snapshot | Status | Evidence |
|---|---|---|---|
| `sys.oplus.anim_level` | `1` | **0 consumers, 0 producers** in acquired firmware | `VERIFIED` (`ws3.3-framework.md` §2.1, `F-4.07`) |
| `sys.oplus.blur.level` | `3` | **0 consumers, 0 producers** | `VERIFIED` (`property-consumers.md`) |
| `sys.oplus.device_level` | `3` | **0 consumers, 0 producers** | `VERIFIED` (`property-consumers.md`) |
| `sys.oplus.high_end_device` | `true` | **0 consumers, 0 producers** | `VERIFIED` (`property-consumers.md`) |
| `ro.oplus.display.disable.volume_blur` | `1` | Dangling producer (constant only in `VolumeFeatureOption.java:22`, 0 read sites) | `UNKNOWN` (possible unacquired package) |
| `ro.oplus.fusionlight` | `true` | Display/ambient-light sensor stats only (`OplusEventTracker`, `SensorServiceExtImpl`); **not** an animation gate | `VERIFIED` (`F-3.3-11`) |
| `ro.oplus.os_type` | `light_low` | Compared only against `"light_base"` in inspected code → all comparisons `false` on `RMX3943` | `VERIFIED` (`F-3.3-12`) |
| `ro.oplus.ltw.ability_level` | `light` | Cross-device continuity (`CrossDeviceService`) only; **not** an animation gate | `VERIFIED` (`F-3.3-13`) |
| `ro.oplus.4gb_device` | `false` | Memory class (`ScrimUtil.IS_4GB_DEVICE` + Theia screen monitor) | `VERIFIED` (`ws3.3-framework.md` §5.4) |

---

## 4. Relevance to Blurnie

1. **No single knob exists:** Any customization tool that writes only `persist.sys.oplus.anim_level=1` creates a split-brain state because `OplusPlatformLevelUtils` still reports `1` (`LEVEL_LOW`) on both inverted platform scales.
2. **Preserve exact defaults per process:** Missing/invalid values behave inconsistently across processes (`-1` vs `0` vs `3`), so Blurnie should never unset or clear `persist.sys.oplus.anim_level` expecting a uniform fallback.
