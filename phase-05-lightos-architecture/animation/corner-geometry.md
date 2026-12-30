# Corner Geometry Authorities & Smooth-Corner Divergence

**Target Environment:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`  
**Phase:** 05.1 — LightOS Architecture & Capability Classification (read-only analysis)  
**Evidence Base:** `ws3.1-systemui.md`, `ws3.2-launcher.md`, `ws3.3-framework.md`, `ws3.5-overlays-config.md`, `evidence.jsonl` (`F-3.1-09`, `F-3.1-13`, `F-3.3-06`, `F-3.3-08`), historical `RMX3943_15.0.0.1011(EX01)` (`NewSoundRecorder.apk`).

> [!IMPORTANT]
> ColorOS 17 has **no single corner-geometry authority**. Smooth rounded corners (G2 / superellipse), window transition corner radii, popup smooth corners, and QS tile deformation outlines are each governed by **separate classes reading separate inputs** — leading to contradictory geometry in the same frame when `persist.sys.oplus.anim_level = 1`.

---

## 1. Complete Inventory of Corner Authorities on `RMX3943`

| Authority (`Artifact`) | Governing Input(s) | Caching | `anim_level = 1` / `2` | `anim_level = 3` | `anim_level = 4` | Evidence Level |
|---|---|---|---|---|---|---|
| **`OplusSmoothRoundedManager.SMOOTH_ON`** (`oplus-framework.jar`) | `persist.sys.oplus.anim_level` (def `3`), `persist.sys.oplus.upgrade_anim_level` (def `3`), `DEFAULT_G1_WEIGHT` | `<clinit>` static | **`true`** (G2 smooth on) | `false` | `false` | **VERIFIED** (`F-3.3-06`) |
| **`RoundCornerUtil.isSmoothRoundRectOn()`** (`SystemUI.apk`; clone `Hc.s()` in `SystemUIPlugin.apk`) | Same as above (+ `SDK_INT > 31`, COUI version check in historical build) | `<clinit>` static (`sIsSmoothOn`) | **`true`** (G2 smooth on) | `false` | `false` | **VERIFIED** (`F-3.1-09`) |
| **`OplusWindowAnimationManager.getWindowCornerRadius()`** (`oplus-services.jar`) | **`oplus.software.windowanimaiton.light`** (`true` on `RMX3943`) | Feature flag check | **`0.0f`** (square / disabled) | **`0.0f`** | **`0.0f`** | **VERIFIED** (`F-3.3-08`) |
| **`TransitionAnimationExtImpl`** (`oplus-framework.jar`) | **`oplus.software.windowanimaiton.light`** (`true` on `RMX3943`) | Feature flag check | `oplus_rounded_corners_anim_*` **disabled** | disabled | disabled | **VERIFIED** (`ws3.3-framework.md` §3.8) |
| **`InternalPopupWindowExtImpl.shouldUseSmoothCorner()`** (`oplus-framework.jar`) | `persist.sys.oplus.anim_level` (def `-1`) | **Dynamic** per call | **`false`** (`<= 3`) | **`false`** (`<= 3`) | **`true`** (`> 3`) | **VERIFIED** (`ws3.3-framework.md` §3.7) |
| **`ViewSeamlessSpringConfigFactory`** (`oplus-framework.jar`) | `persist.sys.oplus.anim_level` | Dynamic | `1`: smooth corners **`weight=2.7f, type=1`**; `2`: no A+ corners | no A+ corners | Disabled | **VERIFIED** (`ws3.3-framework.md` §3.6) |
| **`ui.gdc.gde()`** (Launcher swipe/open/close corner radius, `OplusLauncher.apk`) | `ui.gdc.gdd()` (`adaptive_smooth_animation && gdf(4)`) & project ID filter | Derived from `ui.gdg` | Non-zero radius (`false`) | Non-zero radius (`false`) | **`0.0f`** (`true`) | **VERIFIED** (`F-3.2-03`) |
| **`TileDeformOutlineProvider`** (`SystemUI.apk`) | Injected geometry + `AutoBlurDrawable.getViewBlurProxy().getBlurConfig()` | Per view | **Unconditional** (no tier/feature read) | Unconditional | Unconditional | **VERIFIED** (`F-3.1-13`) |
| **`CornerOutlineProvider`** (`SystemUI.apk`) | Resources (`OplusQSResizeableTileView` / `SepQSResPool`) | Per view | **Unconditional** (no tier/feature read) | Unconditional | Unconditional | **VERIFIED** (`F-3.1-13`) |

*(Exact OEM spelling preserved: `oplus.software.windowanimaiton.light`.)*

---

## 2. Exact Bytecode Logic & `default_smooth_weight`

### 2.1 `OplusSmoothRoundedManager.<clinit>` (`oplus-framework.jar`)
Smali verified (`OplusSmoothRoundedManager.smali:39-99`):
```java
ANIM_LEVEL         = SystemProperties.getInt("persist.sys.oplus.anim_level", 3);
UPGRADE_ANIM_LEVEL = SystemProperties.getInt("persist.sys.oplus.upgrade_anim_level", 3);
SMOOTH_ON = (ANIM_LEVEL < 3 || UPGRADE_ANIM_LEVEL < 3) && (DEFAULT_G1_WEIGHT != 2.0f);
```
- **Historical comparison (`RMX3943_15.0.0.1011`, `NewSoundRecorder.apk` `RoundCornerUtil.isSmoothRoundRectOn` at `0x30fda0`):**
  ```java
  versionSupported // SDK_INT > 31 && COUI OS version code >= 34
      && (animLevel < 3 || upgradeAnimLevel < 3)
      && (defaultSmoothWeight / 100.0 != 2.0)
  ```
  Historical call-site defaults:
  - `persist.sys.oplus.anim_level = 3`
  - `persist.sys.oplus.upgrade_anim_level = 3`
  - `persist.sys.oplus.default_smooth_weight = 170` (`170 / 100.0 = 1.7 != 2.0`)
- **ColorOS 17 nuance:** Whether `OplusSmoothRoundedManager.DEFAULT_G1_WEIGHT` still uses the literal `170` fallback integer from `persist.sys.oplus.default_smooth_weight` was not printed in the Phase 03 smali slice (`UNKNOWN`), though the `!= 2.0f` (`0x40000000`) comparison is verified directly.

### 2.2 Inverted Popup Corner Rule (`InternalPopupWindowExtImpl`)
Surprisingly, `InternalPopupWindowExtImpl.shouldUseSmoothCorner()` (`oplus-framework.jar`, smali `:233-265`) has the **opposite threshold direction** compared to `OplusSmoothRoundedManager`:
- `if (SystemProperties.getInt("persist.sys.oplus.anim_level", -1) > 3) return true;`
- At `anim_level = 1, 2, 3`, it returns **`false`**. Only at `anim_level = 4` (or `> 4`) does it return **`true`**.
- **Purpose:** **`UNKNOWN`** (potentially a fallback style specifically for ultra-low tier popups, or an inverted comparison bug in OEM code).

### 2.3 Fixed Feature Gate: `oplus.software.windowanimaiton.light`
Declared in `my_product/etc/extension/com.oplus.oplus-feature.xml:39`. Consumed by:
- **`OplusWindowAnimationManager`** (`oplus-services.jar`):
  - `getWindowCornerRadius()` → returns **`0.0f`** unconditionally (`:362`).
  - `loadOplusStyleAnimation()` → disables rounded corners (`:535`, `!isLightOS`).
  - Rotation animations → disables rounded corners (`:739-740`), calls `getLightScreenRotationAnimations()` (`:648`), skips back-color (`:758`), `useOplusCustomScreenRotateAnimation()` returns `false` (`:896`).
- **`TransitionAnimationExtImpl`** (`oplus-framework.jar`):
  - Disables rounded corners on XML window animations (`oplus_rounded_corners_anim_*`).

### 2.4 QS Tile Deformation & Decoy Feature (`com.android.systemui.qs_deform_enable`)
- `com.android.systemui.qs_deform_enable` is declared `true` in `my_product/etc/extension/com.oplus.app-features.xml:17`, but **never queried** in `SystemUI.apk` or `SystemUIPlugin.apk` (`R5`, `F-3.1-13`).
- `TileDeformOutlineProvider` and `CornerOutlineProvider` apply rounded/deformed geometry unconditionally, adapting stroke parameters via `autoBlurDrawable.getViewBlurProxy().getBlurConfig()` — completely independent of `anim_level` and `COUIMaterialStateManager`.

---

## 3. Contradiction Summary at `anim_level = 1`

At `anim_level = 1`, **four corner authorities simultaneously disagree**:
1. **App/SystemUI views** (`OplusSmoothRoundedManager`, `RoundCornerUtil`): G2 smooth rounded corners **ON**.
2. **WindowManager transitions & rotation** (`OplusWindowAnimationManager`, `TransitionAnimationExtImpl`): corner radius **`0.0f` (square)** because of `oplus.software.windowanimaiton.light`.
3. **Seamless transition config** (`ViewSeamlessSpringConfigFactory`): requests smooth corners with **`weight=2.7f, type=1`**.
4. **Popup windows** (`InternalPopupWindowExtImpl`): **`shouldUseSmoothCorner() == false`** (only `true` at `anim_level > 3`).

---

## 4. Relevance to Blurnie

1. Turning on `persist.sys.oplus.anim_level = 1` alone **cannot** make window transition corners match app G2 smooth corners because `oplus.software.windowanimaiton.light` overrides `OplusWindowAnimationManager`.
2. Smooth corner geometry (`OplusSmoothRoundedManager`) is **decoupled** from COUI material lighting (`texture_effect.Enable`) and blur (`gauss_blur_disabled`), so changing corner smoothness does not require enabling GPU-heavy live blur.
