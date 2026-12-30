# Motion Architecture — ColorOS 17 Animation System

## 1. Evolution: ColorOS 15 → 16 → 17

| Version | Core Animation Engine | Architectural Change | Evidence |
|---|---|---|---|
| **ColorOS 15** | Aurora Engine (极光引擎) v1 | Introduced parallel drawing framework (`Parallel Drawing`) to replace serial Android view drawing, enabling interruptible concurrent app-launch/exit animations. | **Strong evidence** ([coloros.com](https://www.coloros.com/), [csdn.net](https://www.csdn.net/)) |
| **ColorOS 16** | Aurora Engine v2 ("Seamless Architecture") + Star Compiler | Full-scene seamless expansion/collapse ("where it comes from, where it goes") across Launcher, Quickstep, and select 3rd-party apps; `ZuyqaWindowTilt` / `ZuyqaAnimationTuning` added in later builds (`16.6.20`+). | **Strong evidence** ([oppo.com](https://www.oppo.com/), [What-Color-OS](https://github.com/AYwlilwYA/What-Color-OS)) |
| **ColorOS 17** | **Living Flow Design** + **Luminous Rendering Engine** / **Aurora Engine (Fusion Rendering)** | Moves orchestration from the *drawing layer* down into the **system rendering/compositor layer** (*Fusion / Unified Rendering Architecture*), adding *Fluid Motion*, *Flexible Feedback* (elastic UI deformation), and unified Fluid Cloud/lockscreen-to-desktop morphing. | **Strong evidence** ([oppo.com](https://www.oppo.com/), [coloros.com](https://www.coloros.com/), [ithome.com](https://www.ithome.com/)) |

> **Terminology Note:** Global OPPO materials refer to **Living Flow Design** and **Luminous Rendering Engine** / **Laminar Flow Engine**, while Chinese ColorOS 17 documentation uses **流体设计** (Fluid Design), **极光引擎 · 融合渲染架构** (Aurora Engine Fusion Rendering), and **潮汐引擎** (Tidal Engine). Also note: "Quantum Animation Engine" (量子动画引擎) is **vivo OriginOS**, not ColorOS (**Verified** — [coloros.com](https://www.coloros.com/)).

---

## 2. Core Motion Components (Verified in Source)

### 2.1 Launcher & Quickstep Motion Stack (`com.android.launcher`)
Inspected directly in `What-Color-OS` (`LauncherAnimHook.kt`), `ColorOS-FoldMotion` (`FoldHook.java`, `ParallelLaunchUnlocker.java`), and `ColorOS17HomeToolkit` (`LauncherSymbols.java`):

- **Window / Icon Spring Transitions:** `com.android.quickstep.util.animation.CustomRectFSpringAnim` drives 4-axis spring physics (`CenterX`, `RectY`, `Width`, `Radio`/Height) keyed by `AnimType`.
- **Content Fade & Scale:** `com.oplus.quickstep.anim.LauncherContentAnimManager` (`getLauncherViewAnimParam(AnimType)`) coordinates background/icon fade stiffness via `AbsAnimation.getScaledStiffness(float)`.
- **Multi-Property Spring Runner:** `com.android.quickstep.util.animation.MultiDynamicAnimation` (`doAnimationFrame(long)`) and AndroidX `DynamicAnimation` step spring physics frame-by-frame.
- **ValueAnimator Wrappers:** `com.android.launcher3.OplusLauncherAppTransitionValueAnimator` (`getAppLaunchAnimDuration`, `getAppLaunchContentAnimDuration`, `getAppLaunchDepthAnimDuration`) and `com.oplus.quickstep.taskviewremoteanim.common.AppTransitionValueAnimator`.
- **Surface Transform & Clipping:** `com.android.quickstep.util.animation.RectTransformHelper`, `IconLayerUpdater` (`mIsOpenTypeAnim`), `OplusClipIconView`, and `OplusDepthController` (wallpaper zoom-out via `syncSurfaceTransaction` / `setZoomOut`).
- **Parallel App Launch:** `RemoteToRecentsTransitionHelper` and `MultiOpenPreStartHelper` enforce concurrent app-launch limits (by default capped at ~2 parallel launches on stock; `ColorOS-FoldMotion` patches a 16-slot `MultiOpenGate` + 16-slot `IconSurfacePool` + ref-counted `LAYER_TYPE_HARDWARE`).

### 2.2 Elastic UI & Flexible Feedback
- **Marketing & User-Facing Behavior:** Buttons, toggles, search bars, and notification/Control Center cards deform (stretch, compress, rebound) proportionally to touch/swipe velocity, coupled with linear-motor haptics (**Strong evidence** — [coloros.com](https://www.coloros.com/), [ithome.com](https://www.ithome.com/)).
- **SystemUI / Lockscreen Transitions:** `com.oplus.systemui.keyguard.anim.transition.OplusMultiLayerBlurManager.applyBlur` and `VariUIEngine` (`com.oplus.uiengine`) coordinate lockscreen-to-desktop blur and clock continuity (**Verified** — `ONextBox`, `ThemeEnhancer`).
- **Known Community Gaps in ColorOS 17:** Coolapk/Chinese early reviewers report that while flagship lockscreen-to-home and control center transitions are fluid, some secondary sub-menus and cloned apps (`com.oplus.multiapp`) still exhibit abrupt cuts (**Community reported** — [sohu.com](https://www.sohu.com/)).

### 2.3 Continuity & Interruptibility
- Interruptibility relies on spring physics retaining current position and velocity when `CustomRectFSpringAnim` or `MultiDynamicAnimation` is retargeted mid-flight, combined with `SurfaceControl.Transaction` leashes (`RemoteAnimationTargets`).
- When 3rd-party launchers are active, ColorOS routes gestures through `FallbackSwipeHandler` + `RecentsActivity` instead of `Launcher`, breaking continuity unless patched (`ColorOS17HomeToolkit` / `HomeSnap`).

---

## 3. Relevance to `RMX3943_17.0.0.110(EX01)`

- `RMX3943` runs the unified ColorOS 17 Quickstep/SystemUI stack, meaning the `CustomRectFSpringAnim` / `MultiDynamicAnimation` / `OplusLauncherAppTransitionValueAnimator` architecture applies if `com.android.launcher` matches ColorOS 17 builds.
- However, budget tiering (`persist.sys.oplus.anim_level`) and `/my_product/etc/extension/` flags commonly disable parallel animations, folder/launch blur, and high-tier transition physics on Dimensity 6300 devices.
