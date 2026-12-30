# Root-Cause Analysis — Mixed-Mode Failure & LightOS Gating on `RMX3943`

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification  
> **Target:** `RMX3943_17.0.0.110(EX01)` (`GDPR_realme-Light`, `MT6835` / Dimensity 6300, ColorOS 17 / Android 17 / API 37)  
> **Builds On:** [phase-03-static-reverse-engineering/root-cause-report.md](../../phase-03-static-reverse-engineering/root-cause-report.md), [phase-04-runtime/findings.md](../../phase-04-runtime/findings.md), [../animation/mixed-mode-analysis.md](../animation/mixed-mode-analysis.md), and [../dependencies/conflicts.md](../dependencies/conflicts.md).

---

## 1. The Complete Causal Chain (Bottom-Up, Verified)

Phase 05.1 unites Phase 03.2 static reverse engineering and Phase 04 runtime evidence into a single bottom-up causal chain explaining why forcing `persist.sys.oplus.anim_level=1` breaks visual coherence on `RMX3943` while levels `3` and `4` remain stable:

```mermaid
flowchart TD
    A["SKU Policy: /my_stock/etc/config/app_v2.xml\n(disable com.oplus.blur, memory=4,6,8)"] --> B["com.oplus.blur absent from PMS\n(APK exists on disk, not installed)"]
    C["my_product XML:\ncom.android.systemui.gauss_blur_disabled"] --> D["OplusBlurStartable skips Blur.initBlur()\nPlatformBlurManagerImpl.pauseBlur()"]
    B --> E["ServiceConnector.bindService() fails\n(backgroundBlurRadius = 0 on 160/160 layers)"]
    D --> E
    F["ro.oplus.gaussianlevel = 1"] --> G["OplusBlurViewUtils.isSupportBlur() = false\n(all tiers)"]
    H["ro.oplus.lightos = true\nro.oplus.animationlevel unset"] --> I["getPlatformAnimationLevel() = 1\nOplusAnimationUtils -> _low (283/162/183 ms)"]
    J["oplus.software.windowanimaiton.light"] --> K["OplusWindowAnimationManager\ngetWindowCornerRadius() = 0.0f"]
    L["com.oplus.appcompat.texture_effect.Enable\nUNDECLARED (default false)"] --> M["MATERIAL_FEATURE_ENABLE = false\n(spotlight & caustic always off)"]

    P["persist.sys.oplus.anim_level = 1"] --> Q["MaterialColorManager: fills = 0 (transparent)"]
    P --> R["ScrimControllerExImp: drops WallpaperBlurDrawable\n-> AutoBlurDrawable + BlurTypeNon"]
    P --> S["Launcher: ta.gdx springs (d=0.84)\nui.gdg.gdi() = true (drops OplusStaticBlurView)"]
    P --> T["OplusSmoothRoundedManager.SMOOTH_ON = true\nRoundCornerUtil.isSmoothRoundRectOn() = true"]
    P --> U["COUIMaterialStateManager:\nMATERIAL_BLUR_ENABLE = true (partial)"]
    P --> V["Regressions: ViewCache OFF (1 only)\nNMS UX boost OFF (1,2)\nDimmerExtImpl dim skip OFF (1,2)"]

    Q -. "C1: orphan transparency" .-> E
    R -. "C1: BlurTypeNon" .-> D
    S -. "C2: SF blur request vs deny" .-> G
    S -. "C5: static blur dropped" .-> E
    S -. "C4: ta.gdx on _low" .-> I
    T -. "C3: smooth app vs 0.0f WM" .-> K
    U -. "C6: base blur w/o texture" .-> M
```

---

## 2. The Six Verified Cross-Subsystem Conflicts (`C1`–`C6`)

| Conflict | Symptom | Tier `1` State | Tier `3` / `4` State | Independent Root Lock |
|---|---|---|---|---|
| **C1** | Transparent notification/shade surfaces without blurred backdrop | `MaterialColorManager` zeroes fills; `AutoBlurDrawable` → `BlurTypeNon` | `3`: backed by `WallpaperBlurDrawable`; `4`: opaque fills | `app_v2.xml` (`com.oplus.blur` absent) + `gauss_blur_disabled` |
| **C2** | Launcher requests realtime SF blur that framework denies | `ui.gdg.gdi()=true` → `OplusBlurManager.setBackgroundBlurRadius` | `ui.gdg.gdi()=false` | `ro.oplus.gaussianlevel=1` → `isSupportBlur()=false` |
| **C3** | G2 smooth app corners abut square window frames | `SMOOTH_ON=true`, `ViewSeamless` `weight=2.7f` | `SMOOTH_ON=false` (matches `0.0f`) | `oplus.software.windowanimaiton.light` |
| **C4** | Mismatched, twitchy/cut-off Launcher gesture & app transitions | `ta.gdx` (close `160/250`, damping `0.84`, alpha delay `110–140 ms`) on `_low` (`283/162/183 ms`, `linear` exit) | `ta.gdc` (damping `1.0`, delay `20/85 ms`) matched to `_low` | `ro.oplus.lightos=true` + `ro.oplus.animationlevel` unset |
| **C5** | Static blur fallback dropped exactly where live blur is absent | `OplusDepthController` stops fading `OplusStaticBlurView` | `OplusStaticBlurView` active | `gauss_blur_disabled` + `com.oplus.blur` absent |
| **C6** | Half-enabled COUI material stack | `MATERIAL_BLUR_ENABLE=true`, `MATERIAL_FEATURE_ENABLE=false`, `stroke=0` | Material blur never computed | `com.oplus.appcompat.texture_effect.Enable` undeclared |

*(See [../animation/mixed-mode-analysis.md](../animation/mixed-mode-analysis.md) for the full 7-scenario `M1`–`M7` breakdown, including `InternalPopupWindowExtImpl.shouldUseSmoothCorner()` inverted `> 3` logic.)*

---

## 3. Why This Is *Not* Primarily a GPU Performance Bug

- Every link in `C1`–`C6` is a **deterministic boolean or enum branch in shipped code**, not a dropped frame or GPU timeout.
- A rendering defect (`C1`–`C6`) occurs even if every frame finishes comfortably inside its VSync deadline.
- Separately, `anim_level = 1` **does** introduce non-visual performance regressions (`OplusViewCacheRusHelper` ViewCache off uniquely at `1`, `NotificationManagerService` UX binder boost dropped at `1`/`2`, `DimmerExtImpl` dim skip off at `1`/`2`).
- Whether `MT6835` (Mali-G57 MC2) can sustain **real** live blur once `com.oplus.blur` is bound remains **`UNKNOWN`** until Phase 04 Stage 1g–1i completes (`UQ-01`–`UQ-03`).

---

## 4. Critical Nuance: Why `anim_level = 2` Differs From `1`

Unlike `anim_level = 1`, `anim_level = 2`:
- Keeps **`OplusViewCacheRusHelper` (ViewCache) enabled**.
- Keeps **`ui.gdg.gdi() = false`** (preventing `C2` and `C5` in Launcher).
- Uses `OplusViewSeamlessTransition` **A config (`dim 0.5`)** rather than A+ blur+corners.

Remaining shared issues at `2`: `C1` (still needs valid blur backdrop), `C3`, `C4`, `C6`, and `NMS` UX boost / `DimmerExtImpl` regressions.

---

## 5. Evidence Confidence & Limitations

- **Individual gates (`C1`–`C6`):** **`VERIFIED`** from Phase 03.2 (`research.db`, `evidence.jsonl`) and Phase 04 (`F-4.01`–`F-4.07`).
- **Combined defect attribution:** **`STRONG EVIDENCE`** — uniquely explains all observed symptoms, with final runtime discrimination (`anim_level=2` vs `1` vs `3` + Stage 1g–1i) queued for [phase-05-2-proposal.md](phase-05-2-proposal.md).
- **Important scope note:** Raw `RMX3943` APKs are not checked into this repository; `app_v2.xml`'s Java parser class and the exact PM class downgrading `/data/app` `BlurService.apk` to `exported=false` (`F-4.04`) are marked **`UNKNOWN`** pending raw `services.jar`/`oplus-services.jar` inspection.
