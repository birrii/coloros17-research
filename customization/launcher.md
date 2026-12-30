# Launcher & Quickstep Customization (`com.android.launcher`)

## 1. Dual Role of `OplusLauncher` (`com.android.launcher`)

Even when a user installs a third-party launcher (Nova, Niagara, Smart Launcher), `com.android.launcher` remains **active as the system's Quickstep / Recents / Gesture Transition provider** (`RecentsActivity`, `FallbackSwipeHandler`) (**Verified** — `ColorOS17HomeToolkit`, `Launcher Lag Guard`). Disabling or freezing `com.android.launcher` breaks gesture navigation and Recents.

---

## 2. Verified Hook Surfaces in `com.android.launcher` (ColorOS 16/17)

### 2.1 Blur & Liquid Glass (`SoftLightLauncherPass`, `ColorOS-Enhance`, `Cos17Contract`)
- **Stock Blur Classes (`com.android.launcher3.uioverrides.states.blurdrawable.*`):**
  - `LayerBlurDrawable` (holds `mBlurDrawable` -> `com.oplus.posteffect.agsl.DrawableShader` / `b`)
  - `RenderEffectDrawable` (holds `mUniRenderDrawable`)
  - `mIsFolder` (`boolean`) and `type`/`mType` (`int`: `3` = Workspace Bar, `4` = Dock/Hotseat, `5`/`6`/`8` = Card, `7` = Widget).
- **17.3.12+ Obfuscated Inline Drawable (`Cos17Contract.Launcher17`):**
  - `com.oplus.posteffect.drawable.b` (`M`: blur shader `Paint`, `f`: `Paint`, `h`: `RenderNode`, `i`: `Path`, `F`: alpha `int`, `a`: enable blur `boolean`, `c`: `CornerType`).
- **Experimental Status on ColorOS 17 (`ColorOS-Enhance` v1.34.4–1.34.6):**
  - Desktop & Dock Liquid Glass works on ColorOS 17 portrait mode (`OplusLauncher 17.6.3`, `17.6.4` pending verification), and adds noticeable power draw / potential frame drops (**Verified**).

### 2.2 Animations, Springs & Parallel Launches
- `CustomRectFSpringAnim` (`mCenterX*`, `mRectY*`, `mWidth*`, `mRadio*`) — per-axis stiffness & damping (**Verified** — `What-Color-OS`).
- `LauncherContentAnimManager` (`getLauncherViewAnimParam`) + `AbsAnimation.getScaledStiffness` — icon/workspace fade stiffness (**Verified** — `What-Color-OS`).
- `MultiDynamicAnimation.doAnimationFrame` & `OplusLauncherAppTransitionValueAnimator` — global animation rate scaling (**Verified** — `ColorOS-FoldMotion`).
- `ParallelLaunchUnlocker` targets (**Verified** — `ColorOS-FoldMotion`):
  - `OplusWorkspace` & `OplusDragLayer` (`LAYER_TYPE_HARDWARE` ref-counting).
  - `OplusDepthController` (`syncSurfaceTransaction`, `setZoomOut`).
  - `IconSurfaceProvider.clearSurfaceWhenHidden` (skips redundant EGL swaps via 16-slot holder pool).
  - `RemoteToRecentsTransitionHelper` & `MultiOpenPreStartHelper` (removes stock 2-app parallel ceiling).

### 2.3 Telemetry & UI-Thread Overhead Removal (`OplusLauncherPerfHooks.java`)
Verified UI-thread overhead hooks in `com.android.launcher` from `ColorOS-FoldMotion`:
- `com.oplus.uifirst.OplusUIFirstManager.setBinderThreadUxFlag` (reportedly fails `Linux_access` on `/proc/...` in Launcher sandbox, causing `ErrnoException` + `WalkStack`).
- `android.view.ChoreographerExtImpl.recordSkippedFrames` / `traceFrameInfo` (statsd socket writev + synchronous Binder IPC on UI thread).
- `com.android.common.util.TransitionJankTracker` (`isTransitionJankEnable`, `handleDoFrame`, `taskAnimationBegin`/`End`).
- `com.android.common.util.AppLaunchRespondTracker`.
- `com.oplus.basecommon.log.OplusFileLog` (`/data/persist_log` disk I/O).
- `com.android.common.debug.DebugLogPUtils` & `OplusBaseAppLaunchAnimationRunner.sendStartDurationEvent`.

### 2.4 Layout, Dock, Icons & Recents
- Covered across `ColorOS-Enhance`, `OShin`, `LuckyTool`, `ONextBox`, and `ColorOS17HomeToolkit`:
  - Custom grid rows/columns, Dock icon count, folder name limits, icon corner radius, badge removal, stacked vs flat recents (`RecentsStackHook`), and 3rd-party launcher gesture fixes (`ColorOS17HomeToolkit`).

---

## 3. Obfuscation Maintenance Challenge

Between `OplusLauncher 17.5.5` (`170050005`) and `17.6.4` (`170060004`), R8 renames internal Quickstep/Blur classes (`u29` -> `t59`, `io7` -> `er7`, `wq7` -> `ot7`). For `RMX3943_17.0.0.110(EX01)`, any Launcher hook MUST extract the exact `OplusLauncher` `versionCode` and symbols in Phase 2 rather than hardcoding 17.5.5/17.6.4 obfuscated names (**Verified**).
