# System Overview — ColorOS 17 & Android 17 (API 37) Architecture

## 1. Platform Convergence: OPPO, OnePlus, and realme

- **Unified Codebase:** OPPO, OnePlus, and realme share the **OPlus** software architecture (historically ColorOS, OxygenOS, and realme UI). Starting with the **Android 17 (API 37)** generation, OPPO consolidated software R&D further, transitioning eligible realme devices (including global/EU units) onto **ColorOS 17** rather than maintaining a divergent realme UI branch (**Strong evidence** — [realme.com](https://www.realme.com/), [vgtimes.com](https://www.vgtimes.com/), [gadgetbytenepal.com](https://www.gadgetbytenepal.com/), 2026).
- **Target Device Identification:**
  - Model `RMX3943` corresponds to **realme 14x 5G** (marketed in some regions as **realme C75 5G**), built on the **MediaTek Dimensity 6300 (`MT6835`)** SoC (**Verified** — [deviceinfohw.ru](https://www.deviceinfohw.ru/), [deviceatlas.com](https://www.deviceatlas.com/)).
  - Target firmware string `RMX3943_17.0.0.110(EX01)` indicates ColorOS 17 (`17.0.0.110`) on the global/international `EX01` branch (EU SKU).
  - Note: Despite brand convergence, `ONextBox` (`SettingsRealmeFeatures.kt`, `SettingsRealmeDependencies.kt`) confirms that realme-specific packages (`com.realme.wellbeing`) and Settings controllers (`TopLevelLaboratoryPreferenceController`, `LaboratorySettingsFragment`) remain present inside ColorOS 17 Settings structures (**Verified** — [ONextBox](https://github.com/MiToverG422/ONextBox)).

---

## 2. ColorOS 17 Architectural Pillars

ColorOS 17 was officially announced on **2026-09-17** ([ithome.com](https://www.ithome.com/), [coloros.com](https://www.coloros.com/)). Its architecture rests on three official pillars:

1. **Living Flow Design (Fluid Design / 流体设计):**
   - **Luminous Effect (凝光视效) / Liquid Acrylic:** Translucent, frosted acrylic surfaces with soft contour highlights and adaptive dimming designed for legibility and lower GPU overhead than full refractive glass (**Strong evidence** — [oppo.com](https://www.oppo.com/), [sspai.com](https://www.sspai.com/)).
   - **Fluid Motion (流体动效):** Continuous morphological transitions (e.g., lockscreen clock-to-desktop flow, Fluid Cloud expansion) powered by a unified rendering pipeline.
   - **Flexible Feedback (柔性反馈):** Gesture-velocity-coupled elastic stretch, compression, and rebound tied to haptic feedback (**Strong evidence** — [coloros.com](https://www.coloros.com/), [ithome.com](https://www.ithome.com/)).
2. **Luminous Rendering Engine / Aurora Engine (极光引擎 — Fusion / Unified Rendering Architecture):**
   - Evolved from parallel drawing (ColorOS 15/16) into the **render/compositor layer** in ColorOS 17 to orchestrate floating overlays, Fluid Cloud, and transitions in a unified pipeline (**Strong evidence** — [oppo.com](https://www.oppo.com/), [oneplus.com](https://www.oneplus.com/)).
   - Built atop Android 17 SurfaceFlinger + Skia RenderEngine + AGSL `RuntimeShader` (`com.oplus.posteffect`) (**Verified** — [ONextBox](https://github.com/MiToverG422/ONextBox), [What-Color-OS](https://github.com/AYwlilwYA/What-Color-OS)).
3. **Laminar Flow Engine / Tidal Engine (潮汐引擎 — Adaptive Scheduling Architecture):**
   - Coordinates CPU/GPU/cache scheduling and introduces **Memory Background (记忆后台)** for intent-aware background retention (**Strong evidence** — [oppo.com](https://www.oppo.com/), [ithome.com](https://www.ithome.com/)).
   - User-space background enforcement remains anchored by `com.oplus.athena` (`versionCode 700` on ColorOS 17) alongside `Hans` / `OFreezer` (**Verified** — [ONextBox](https://github.com/MiToverG422/ONextBox)).

---

## 3. Android 17 (API 37) Upstream Platform Changes

ColorOS 17 runs on Android 17 (API 37), introducing several AOSP changes that directly affect system architecture and modding:

- **SurfaceFlinger & Window Blur Changes:** In Android 17 QPR2, `ro.surface_flinger.supports_background_blur` was deprecated/removed as SurfaceFlinger supports window blur across compatible devices by default, with dynamic runtime throttling under thermal/GPU pressure. Android 17 QPR2 also introduced `RenderNode.setBackdropRenderEffect()` for sampling content behind a `RenderNode` (**Verified** — [developer.android.com](https://developer.android.com/)).
- **RenderEngine Skia Backends:** AOSP RenderEngine includes `SkiaGLRenderEngine`, `GaneshVkRenderEngine`, and `GraphiteVkRenderEngine` (`GRAPHITE_RENDERENGINE`) (**Verified** — [android.googlesource.com](https://android.googlesource.com/)).
- **WindowManager & WM Shell:** Android 17 enforces mandatory resizability and orientation overrides on screens $\ge 600\text{dp}$ and includes lock-free `MessageQueue` refactoring to reduce UI/WMS jank (**Verified** — [developer.android.com](https://developer.android.com/), [googleblog.com](https://android-developers.googleblog.com/)).
- **App Archiving (`ArchiveToOpen`):** Android 17 introduces native app archiving; ColorOS 17 branches its UI by region via `CustomizeFeatureUtils.isExpVersion()` (showing "Archive" on `EX01`/Global vs "Auto free up space" on `CN01`) (**Verified** — [ColorOS-Archive-To-Open](https://github.com/Rove24/ColorOS-Archive-To-Open)).
- **Security & Dynamic Code Loading:** Android 17 expands Dynamic Code Loading (DCL) restrictions to native libraries (**Verified** — [developer.android.com](https://developer.android.com/)), requiring modern `libxposed` API 101/102 frameworks (`LSPosed 2.2.0+` / `LSPosed Irena` / `ReLSPosed`) and updated Zygisk injectors (`Zygisk Next` / `ReZygisk`).

---

## 4. Partition & Overlay Layout (OPlus Dynamic Partitions)

OPlus firmware separates base AOSP/system binaries from OEM, brand, and regional customizations across logical `my_*` partitions (**Verified** — [ColorFeatureEnhance](https://github.com/Itosang/ColorFeatureEnhance), [ONextBox](https://github.com/MiToverG422/ONextBox)):

| Partition / Directory | Role | Modding Relevance |
|---|---|---|
| `/system_ext/` | Extended system apps, `oplus-framework` / `oplus-services`, `lib64/oplusex/`, `media/themeInner/` | Hosts core OPlus framework extensions & native display libraries (`libdisplayppex.so`). |
| `/product/` | Standard Android product apps, RROs, SystemUI/Launcher overlays | Standard AOSP product layer. |
| `/my_product/` | Device/brand-specific configs, `etc/extension/com.oplus.app-features.xml`, `com.oplus.oplus-feature.xml`, `feature_*.xml`, `overlay/` | **Primary capability gate:** controls blur switches, LightOS flags, launcher/display flags |
| `/my_stock/` | Stock brand-layer configs (`GDPR_realme-Light` on `RMX3943`), `etc/extension/com.oplus.app-features.xml`, `sys_osense_*` | **Verified in `oplus_dump`:** hosts `com.android.launcher.light_weight_os`, `OVERLAY_DISABLED`, `support_keyguard_widget=false`, and OSense configs |
| `/my_region/` | Regional `EX01` / `EUEX` / `CN01` overrides (`etc/extension/`, `overlay/`) | Controls regional dialer, Breeno vs Google, archiving UI, carrier configs |
| `/my_heytap/` | HeyTap / OPPO Internet Services (`empty` stub on `RMX3943` `EUEX`!) | Theme Store / HeyTap stubbed on GDPR EU build (`ro.oplus.image.my_heytap.type=empty`) |
| `/odm/etc/precache/` | Per-package Vulkan/shader precache configs (`oplus_precache_configs.json`) | Referenced by `SoftLightGlassHooker.kt` for SystemUI pipeline cache |

---

## 5. Target Device Baseline (`RMX3943_17.0.0.110(EX01)`, Verified via `prop.txt` & `oplus_dump`)

1. **Partition & Identity Profile:** `ro.oplus.components.list=base,my_product,my_heytap,my_stock,my_region,my_carrier,my_bigball,my_manifest` (`my_heytap`, `my_carrier`, `my_bigball`, and `my_company` are `empty` stubs); `ro.build.version.oplusrom=V17.0.0`, `ro.build.version.oplus.api=40` (`sub_api=23`), `ro.oplus.ocompiler.version=17.00.0001`, `ro.oplus.theme.version=17000`, `ro.oplus.memory.size=8`, `720x1604`.
2. **LightOS Tiering:** `RMX3943` is explicitly flagged as **`GDPR_realme-Light` / `light_low` / `C_series`** (`ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.vendor.oplus.config.go=true`, `persist.sys.oplus.anim_level=3`, `sys.oplus.device_level=3`, `persist.sys.oplus.platformlevel=c:2,g:2`).
3. **Why Features Are Disabled:** Rather than lacking SurfaceFlinger support (`ro.surface_flinger.supports_background_blur=1`, `sys.oplus.support_blur=1`, `ro.oplus.gaussianlevel=1` are `1`), `my_product` and `my_stock` XMLs inject `gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `disable_volume_blur`, `home_gesture_light_animation`, `windowanimaiton.light`, `light_weight_os`, and `OVERLAY_DISABLED`.
