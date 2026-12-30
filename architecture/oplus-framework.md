# OPlus Framework & Extension Architecture

## 1. Decoupled OEM Framework Design

Rather than embedding all vendor hooks directly inside AOSP's `framework.jar` and `services.jar`, OPlus decouples proprietary APIs, window management policies, power/freeze controllers, and UI utilities into dedicated extension layers (**Strong evidence** — [github.com](https://github.com/), [ColorOS17HomeToolkit](https://github.com/raj601822-debug/ColorOS17HomeToolkit), [ONextBox](https://github.com/MiToverG422/ONextBox)):

- **Extension JARs:** `oplus-framework.jar` and `oplus-services.jar` (and resource package `oplus-framework-res` / `framework-oplus-res`) sit on the boot/system-server classpath alongside AOSP `framework.jar` and `services.jar` (**Strong evidence** — [github.com](https://github.com/), [ONextBox](https://github.com/MiToverG422/ONextBox) notes boot-classpath residency of `OplusBaseFile` / `OplusThemeResources`).
- **`*ExtImpl` Pattern:** OPlus hooks AOSP classes via composition/extension delegates suffixed `ExtImpl` (e.g., `ChoreographerExtImpl`, `DisplayContentExtImpl`, `IResourcesImplExt`, `IBlurUtilsExt`) (**Verified** — [ColorOS-FoldMotion](https://github.com/RakhaShi-0/ColorOS-FoldMotion), [ColorOS17HomeToolkit](https://github.com/raj601822-debug/ColorOS17HomeToolkit), [ONextBox](https://github.com/MiToverG422/ONextBox), [What-Color-OS](https://github.com/AYwlilwYA/What-Color-OS)).

---

## 2. Core Framework Subsystems (Verified)

### 2.1 Feature Configuration (`OplusFeatureConfigManager`)
- **Class:** `com.oplus.content.OplusFeatureConfigManager` (**Verified** — [oppomobile.com](https://open.oppomobile.com/), [github.com](https://github.com/)).
- **Mechanism:** Queries `.hasFeature("oplus.software....")` against parsed XML registries loaded from `/my_product/etc/extension/com.oplus.oplus-feature.xml`, `/my_region/etc/extension/com.oplus.oplus-feature.xml`, and app-level `com.oplus.app-features.xml` (**Verified** — [ColorFeatureEnhance](https://github.com/Itosang/ColorFeatureEnhance)).
- **Modding Implication:** Because system apps query `OplusFeatureConfigManager` (and Settings/Launcher feature utilities) at boot or runtime, modifying XMLs via KernelSU bind-mount alters feature availability globally without patching APKs.

### 2.2 Post-Effect & AGSL Material Pipeline (`com.oplus.posteffect`)
Discovered directly in ColorOS 17 hook implementations (`ONextBox`, `What-Color-OS`, `ThemeEnhancer`) (**Verified**):
- **`com.oplus.posteffect.BlurDrawable`:** Native ColorOS blur drawable accepting `panelBlurRadius` and blending parameters; falls back to AOSP `com.android.internal.graphics.drawable.BackgroundBlurDrawable` when unavailable.
- **`com.oplus.posteffect.agsl.DrawableShader`** (obfuscated `com.oplus.posteffect.agsl.b` in some builds) and **`com.oplus.posteffect.agsl.BlurDrawableShaderBaseStringKt`** (`com.oplus.posteffect.agsl.a`): Dynamically assemble AGSL `RuntimeShader` source strings containing `uniform shader uniBDFBitmap;`, `uniform float u_commonArray[8];`, and `ShapeResult shapeResult = ...`, with `updateShaderBlendParams(boolean)` updating uniforms.
- **`com.oplus.posteffect.drawable.b`** (observed in `OplusLauncher` 17.3.12 via `Cos17Contract.kt`): Inline `Drawable` subclass holding `Paint` (`M`, `f`), `RenderNode` (`h`), `Path` (`i`), `CornerType` (`c`), and blur toggle `a` (`boolean`).
- **`com.oplus.graphics.OplusRenderEffect`:** Exposes `createGradientBlurEffect(float startRadius, float endRadius, ..., int mixColor, RenderEffect)` (8 parameters) used for gradient/progressive blur on panels and keyguard transitions.

### 2.3 Window Manager & Multi-Window (`system_server`)
- **`com.android.server.wm.FlexibleTaskController`:** Governs ColorOS flexible windows (floating/zoom windows, split-screen pairing, and fixed-rotation transitions such as `isFixRotationLandScapeRecentToFlexible`, `shouldApplyFixedRotationForNonTopVisibleActivity`, `applyFixedRotationIfNeeded`) (**Verified** — `ColorOS17HomeToolkit`).
- **`DisplayContentExtImpl`:** `isLauncherActivity()` checks whether a window belongs to the stock or third-party Home task for fixed-rotation transform continuity (**Verified** — `ColorOS17HomeToolkit`).
- **`OplusZoomWindowManager` / `OplusWindowManager`:** Manages zoom/freeform window scaling and binder extensions to `WindowManagerService` (**Strong evidence** — `ColorOS-FoldMotion`, [github.com](https://github.com/)).
- **`com.android.server.wm.FloatHandleController` & `FloatHandleView`:** Controls the floating-window top handle bar in `system_server` (paired with `com.oplus.zoom.ui.floathandle.FloatHandleView` in SystemUI) (**Verified** — `ONextBox` `SmallWindowHooker.kt`).
- **`OplusAppStartConfirmManager`:** `checkStartActivityForConfirm()` intercepts cross-app launches ("App A wants to open App B") (**Verified** — `ColorOS17HomeToolkit`).

### 2.4 Theme & Resource Resolution
- **`android.content.res.OplusBaseFile`:** `rejectTheme(IResourcesImplExt, String)` controls whether third-party/theme resources are rejected (e.g., on dark-mode switches or version checks) (**Verified** — `ONextBox` `ThemeNightResourcesHook.kt`).
- **`android.content.res.OplusThemeResources`:** `checkUpdate()` handles runtime theme resource reloads.
- **`com.oplus.theme.OplusThirdPartUtil`:** `getDefaultTheme(int userId)` identifies whether the default theme is active.

### 2.5 Scheduling, Frame Pacing & Background Enforcement
- **`com.oplus.uifirst.OplusUIFirstManager`:** Sets UX thread priority (`setBinderThreadUxFlag`) (**Verified** — `ColorOS-FoldMotion`).
- **`android.view.ChoreographerExtImpl`:** Intercepts frame callbacks for `recordSkippedFrames` and `traceFrameInfo` (**Verified** — `ColorOS-FoldMotion`).
- **`com.oplus.athena` (`Athena`):** Dedicated package (`versionCode 700` on ColorOS 17) parsing `sys_athena_config_list.xml` to execute swipe-up force-stop/clear and background process killing (`ProcDetailInfo`, `swipeup_forcestop_clear`) (**Verified** — `ONextBox` `AthenaPolicyHooker.kt`).
- **`Hans` / `OFreezer` / `oiface`:** Cgroup freezer (`cgroup.freeze`) and native resource daemon (`init.svc.oiface`) (**Strong evidence** — [github.com](https://github.com/), [xdaforums.com](https://xdaforums.com/)).

---

## 3. Target Device Caveats (`RMX3943_17.0.0.110(EX01)`)

- **Obfuscation Variance:** `system_server` (`android` scope) OPlus classes (`FlexibleTaskController`, `DisplayContentExtImpl`, `OplusAppStartConfirmManager`) are **unobfuscated**, giving mods high stability across OTA updates. By contrast, `com.android.launcher` and `com.oplus.athena` are **heavily R8-obfuscated** (`u0.a`, `er7`, `com.oplus.posteffect.agsl.b`), requiring exact version tables or structural reflection checks in Phase 2 (**Verified** — `ColorOS17HomeToolkit`, `ONextBox`, `What-Color-OS`).
- **Build-Specific Verification:** Exact presence of `com.oplus.posteffect.agsl.*` classes and `OplusRenderEffect` on budget `RMX3943` ColorOS 17 must be confirmed in Phase 2.
