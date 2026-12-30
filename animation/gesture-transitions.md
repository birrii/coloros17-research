# Gesture Transitions, Quickstep & Window Management Shell

## 1. Gesture & Recents Architecture in ColorOS 17

ColorOS builds Quickstep (Recents, gesture navigation, app launch/exit transitions) directly inside the stock system launcher (`com.android.launcher` / `OplusLauncher`) in coordination with `system_server` (`WindowManagerService` + OPlus extensions) and `com.android.wm.shell` (**Verified** — [ColorOS17HomeToolkit](https://github.com/raj601822-debug/ColorOS17HomeToolkit), [Launcher Lag Guard](https://github.com/fabien0008/launcher-lag-guard), [ONextBox](https://github.com/MiToverG422/ONextBox)).

### Verified Key Classes
- **In `com.android.launcher`:**
  - `com.oplus.quickstep.gesture.OplusBaseSwipeUpHandler` & `FallbackSwipeHandler` — handle swipe-up-to-home and recents tracking (**Verified** — `ColorOS17HomeToolkit`, `OOSHomeDelayFix`).
  - `RecentsActivity` / `RecentsDragLayer` / `FallbackRecentsView` — fallback overview host used when a third-party launcher owns the `HOME` role (**Verified** — `ColorOS17HomeToolkit`).
  - `MultiTriggerPanelView` (`rapid_multi_trigger_panel_stub`) — ColorOS swipe-up-and-hold floating window / split-screen trigger bar (**Verified** — `ColorOS17HomeToolkit`).
  - `OplusTaskView` / `OplusRecentsView` — customized TaskView and Recents overview (**Strong evidence** — OnePlus/Oplus crash traces & Quickstep logs).
  - `RemoteToRecentsTransitionHelper` / `MultiOpenPreStartHelper` — concurrent launch & recents transition gating (**Verified** — `ColorOS-FoldMotion`).
- **In `android` (`system_server`):**
  - `com.android.server.wm.FlexibleTaskController` — manages ColorOS flexible windows (split-screen + zoom/floating windows) and fixed-rotation handoffs (`isFixRotationLandScapeRecentToFlexible`, `shouldApplyFixedRotationForNonTopVisibleActivity`, `applyFixedRotationIfNeeded`) (**Verified** — `ColorOS17HomeToolkit`).
  - `DisplayContentExtImpl` (`isLauncherActivity`) — identifies Home tasks for seamless `FixedRotationTransform` (**Verified** — `ColorOS17HomeToolkit`).
  - `OplusZoomWindowManager` — freeform/floating window scaling and lifecycle (**Strong evidence**).
- **In `com.android.systemui`:**
  - `com.oplus.systemui.navigationbar.gesture.sidegesture.SideGestureDetector`, `SideGestureViewManager`, `SideGestureConfiguration`, `SideGestureNavView`, `VibrationHelper` — side back-gesture detection, trigger height/width, indicator rendering, and haptics (**Verified** — `ONextBox` `BackGestureHooker.kt`).
  - `com.oplus.zoom.ui.floathandle.FloatHandleView` (SystemUI) + `com.android.server.wm.floathandle.FloatHandleController` (`system_server`) — floating window top drag handle (**Verified** — `ONextBox` `SmallWindowHooker.kt`).

---

## 2. Documented Gesture & Transition Bugs & Fixes (ColorOS 17)

1. **Third-Party Launcher Return-to-Home Delay (~1s Freeze / Wallpaper Flash):**
   - *Cause:* ColorOS holds the third-party Home surface invisible/unresponsive until its own closing transition completes (`OplusBaseSwipeUpHandler` / `FallbackSwipeHandler.setHomeScaleAndAlpha` / `StartingSurface` alpha & snapshot caching) (**Verified** — `ColorOS17HomeToolkit`, `HomeSnap`, `Home_Visibility_Fix`).
   - *Fixes:*
     - Rootless (`HomeSnap` via Shizuku): ends the internal wait early (trades off truncated closing animation).
     - Xposed (`ColorOS17HomeToolkit`): hooks `FallbackSwipeHandler` surface visibility (`setShow`), `RectTransformHelper` HOME-target exclusion, `system_server` starting-surface alpha/bitmap guards, and wallpaper visibility preservation.
2. **Missing Floating Window / Split-Screen Swipe-Up Panel on 3rd-Party Launchers:**
   - *Cause:* ColorOS 17 only inflates `MultiTriggerPanelView` in `Launcher`, skipping it in `RecentsActivity` + `FallbackSwipeHandler` (**Verified** — `ColorOS17HomeToolkit`).
   - *Fix:* Inject `rapid_multi_trigger_panel_stub` into `RecentsDragLayer` and bind `SwipeUpHandler` + `FallbackRecentsView`.
3. **Landscape-to-Floating-Window Fracture & Flicker:**
   - *Cause:* `RecentsActivity` lacks `SCREEN_ORIENTATION_NOSENSOR` + virtual rotation flag, and `FallbackSwipeHandler` launches portrait 3rd-party Home at `T = 0ms`, while `FlexibleTaskController` rejects 3rd-party Home from ColorOS's `32768` fixed-rotation fade-in (**Verified** — `ColorOS17HomeToolkit`).
   - *Fix:* Defer Home launch by `420ms` until landscape fade-out completes + hook `FlexibleTaskController` & `DisplayContentExtImpl` in `system_server`.
4. **Stacked Recents Gating (`RecentsStackHook.java`):**
   - *Finding:* ColorOS 17's `OplusLauncher` (`17.5.5` -> `wq7.c`, `17.6.4` -> `ot7.c`) checks a static boolean capability method + `Settings.Secure` key (`RecentsStyle.KEY`) before enabling iOS-style stacked recent task cards (**Verified** — `ColorOS17HomeToolkit`).

---

## 3. R8 Obfuscation Warning for `com.android.launcher`

Unlike `system_server`, `OplusLauncher` is **heavily R8-obfuscated** on ColorOS 17 (`17.5.5` vs `17.6.4` renamed `u29.s1` -> `t59.s1`, `io7.K2` -> `er7.L2`, `wq7.c` -> `ot7.c`). Any Phase 2 launcher gesture/transition mod targeting `RMX3943_17.0.0.110(EX01)` MUST either:
- Generate a build-specific symbol table offline using `androguard` (the `ColorOS17HomeToolkit` `find_launcher_symbols.py` approach), or
- Use runtime DexKit/structural signature matching cached per `versionCode` + APK SHA-256 (`ONextBox` `DexTargetCache` / `OShin` approach) (**Verified**).
