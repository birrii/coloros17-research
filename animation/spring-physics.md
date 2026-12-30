# Spring Physics & Interpolation Internals

## 1. Verified OPlus Spring Physics Architecture

Direct inspection of `What-Color-OS` (`LauncherAnimHook.kt`) and `ColorOS-FoldMotion` (`FoldHook.java`) exposes the exact spring physics classes inside `OplusLauncher` (`com.android.launcher`) on ColorOS 16/17 (**Verified**):

### 1.1 `CustomRectFSpringAnim` (Window / Icon Bounds Spring)
- **Class:** `com.android.quickstep.util.animation.CustomRectFSpringAnim`
- **Enum:** `com.android.quickstep.util.animation.CustomRectFSpringAnim$AnimType`
- **Lifecycle:**
  1. `setAnimParamByType(AnimType, boolean)` (`public final`) populates 8 spring configuration fields (`setSpringHolderParamByType`) and scales stiffness via `getRateStiffness()`.
  2. `start()` invokes `initAllAnimations()` (`private final`), which reads those 8 fields to construct `SpringForce` instances.
- **Verified Spring Fields:**

| Axis / Property | Damping Ratio Field | Stiffness Field |
|---|---|---|
| Center X | `mCenterXDamping` | `mCenterXStiffness` |
| Rect Y | `mRectYDamping` | `mRectYStiffness` |
| Width | `mWidthDamping` | `mWidthStiffness` |
| Height / Aspect Ratio | `mRadioDamping` | `mRadioStiffness` |

> **Hook Timing Discovery (`LauncherAnimHook.kt`):** Overriding after `setAnimParamByType` *and* before `initAllAnimations` ensures the `SpringForce` objects read the custom stiffness/damping values before instantiation, whereas patching at the end of `initAllAnimations` is too late for the current launch (**Verified**).

### 1.2 `LauncherContentAnimManager` & `AbsAnimation` (Fade / Scale Stiffness)
- **Class:** `com.oplus.quickstep.anim.LauncherContentAnimManager`
- **Method:** `getLauncherViewAnimParam(AnimType)` (`private final`, returns `float[]`)
- **Scaling Chain:** Calls `com.android.quickstep.util.animation.AbsAnimation.getScaledStiffness(float)` on `param[0]`.
- **Duration-to-Stiffness Formula (Verified in `LauncherAnimHook.kt`):**
  $$\text{stiffness} = \left(\frac{6283.185}{\text{durationMs}}\right)^2$$
  Allows converting a desired icon/content fade duration (in ms) into an equivalent spring stiffness passed into `getScaledStiffness()`.

### 1.3 `MultiDynamicAnimation` & `DynamicAnimation` (Frame-Level Spring Stepping)
- **Class:** `com.android.quickstep.util.animation.MultiDynamicAnimation` (`doAnimationFrame(long frameTimeMs)`)
- **AndroidX Base:** `androidx.dynamicanimation.animation.DynamicAnimation` (may be R8-minified to `androidx.dynamicanimation.animation.e` in some builds) (`doAnimationFrame(long)`).
- **Rate-Control Technique (`FoldHook.java`):** Intercepting `doAnimationFrame(long)` and feeding a scaled virtual timestamp (`nativeStepSpringClock(identityHashCode, realMs, rate)`) adjusts animation speed smoothly across *all* spring animations without distorting physics curves or breaking velocity continuity (**Verified**).
- **Animator Durations:** Non-spring interpolations in launch sequences use `OplusLauncherAppTransitionValueAnimator` (`getAppLaunchAnimDuration`, `getAppLaunchContentAnimDuration`, `getAppLaunchDepthAnimDuration`) and `com.oplus.quickstep.taskviewremoteanim.common.AppTransitionValueAnimator` (`mAnimator`).

---

## 2. COUI & Jetpack Compose Spring Primitives

- In ColorOS application UI (`com.coui` / `COUI-Kit`), motion uses physics helpers (`COUISpring`, `COUISpringAnimation`, `COUIPhysicalAnimationUtil`, `COUIMoveEaseInterpolator`, `OplusBezierInterpolator`) (**Strong evidence** — [github.com/ItosEO/COUI-Kit](https://github.com/ItosEO/COUI-Kit)).
- Modern COUI spring implementations synchronize frame callbacks (`withFrameNanos`) for 120Hz consistency and bind touch tracking (`COUITouchMotion`, `COUIPressMotion`) to spring equilibrium return (**Strong evidence**).

---

## 3. Implications for `RMX3943` Modding

1. **Precision Tuning Without Changing `anim_level`:** Because `CustomRectFSpringAnim` separates X, Y, Width, and Height stiffness/damping, an LSPosed module can make app open/close/interrupt animations feel snappier or bouncier *without* triggering heavy GPU blur (`gaussblur_level`).
2. **Smooth Global Speed Control:** Scaling timestamps in `MultiDynamicAnimation.doAnimationFrame` preserves spring overshoot/damping physics better than Android Developer Options' linear `animator_duration_scale` (which often causes abrupt cuts on spring-driven transitions).
3. **Phase 2 Check:** Verify exact class names / R8 obfuscation status of `CustomRectFSpringAnim`, `MultiDynamicAnimation`, and `LauncherContentAnimManager` inside `RMX3943_17.0.0.110`'s `OplusLauncher.apk`.
