# Runtime Refresh & Persistence Behavior

**Target firmware:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.

This document summarizes what can change at runtime, what resets at boot, and what requires a process restart or reboot — strictly based on verified Phase 03/04 evidence (read-only observational phase; no live experiments performed).

---

## 1. Persistence & Refresh Matrix by Mechanism

| Mechanism | Examples | Runtime Mutable? | Persists Across Reboot? | How Change Takes Effect | Verified Evidence |
|---|---|---|---|---|---|
| **`ro.*` read-only properties** | `ro.oplus.lightos`, `ro.oplus.gaussianlevel`, `ro.oplus.os_type`, `ro.oplus.animationlevel` | No (immutable after `init`) | Baked in partition `build.prop` | N/A at runtime | `VERIFIED` (`property-consumers.md`) |
| **`app_v2.xml` package disable policy** | `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` | No (evaluated during PMS scan) | Baked in `/my_stock/etc/config/app_v2.xml` | Cannot be bypassed via `pm install` into `/data/app` (`exported=false`, `SecurityException`, `F-4.04`) | `VERIFIED` (`F-4.01`, `F-4.04`) |
| **`AppFeatureProvider` (`/data/system/config_feature.db`)** | `gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `texture_effect.Enable` | Yes (requires `oplus.permission.OPLUS_COMPONENT_SAFE`; root uid 0 passes, shell uid 2000 denied) | **No** — `ConfigManager.execAppFeatureInit()` re-imports XML every boot (`F-4.03`) | Cached readers (`NotificationFeatureOption`, `FeatureOption`, `COUIMaterialStateManager`) require **target process restart** (e.g. `killall com.android.systemui`, observed in `evidence-log.md` S1c) | `VERIFIED` (`F-4.02`, `F-4.03`, S1b–S1d) |
| **`oplus-feature.xml` (`OplusFeatureConfigManager`)** | `oplus.software.windowanimaiton.light`, `adaptive_smooth_animation` | No (loaded by `system_server`) | Baked in `my_product`/`my_stock` XML | Static caches in `system_server` / Launcher | `VERIFIED` (`F-3.3-04`, `F-3.3-08`) |
| **`persist.sys.oplus.anim_level`** | `3` (live snapshot) vs `4` (`build.prop:250`) | Yes (property persists in `/data/property`) | Yes (persistent prop) | Dynamic readers (`RenderNode`, `OplusViewSeamlessTransition`, `InternalPopupWindowExtImpl`) see changes immediately; static readers require `SystemUI` / `Launcher` / `system_server` restart (full reboot for `system_server`) | `VERIFIED` (`property-consumers.md`, `F-3.3-01/04/05/09/10`) |
| **`Settings.System` toggles** | `system_material_blur_enable`, `system_material_stroke_enable`, `animationBlurrySwitch` | Yes | Yes (Settings DB) | Evaluated when `COUIMaterialStateManager.updateState` or Launcher blur check executes; gated behind `anim_level` 1/2 | `VERIFIED` (`F-3.2-02`, `F-3.5-01`) |
| **`GlobalUniRenderRUSHelper` props** | `persist.sys.unirender.composeuni.enable`, `sys.unirender.composeuni.boot`, `sys.unirender.com.android.launcher.enable` | Overwritten at boot & RUS update | No — `resetOldProp()` forces `false`/`0` whenever `sys_global_uni_render_list.xml` is absent | Boot + RUS update cycle | `VERIFIED` (`F-3.3-14`, `F-4.07`) |
| **Static RROs** | `OplusSystemuiResOverlay`, `OplusFwkResOverlay` | Static (`isStatic=true`) | Baked in partition | Loaded at boot / PMS scan | `VERIFIED` (`overlays.md`, `F-4.06`) |

---

## 2. Verified Runtime Observation of `AppFeatureProvider` Refresh (`S1b`–`S1d`)

During Phase 04 (`phase-04-runtime/evidence-log.md`):
1. Deleting row `_id=50` (`com.android.systemui.gauss_blur_disabled`) succeeded under root (`uid=0`) and immediately removed it from `content query`.
2. Already-running `com.android.systemui` kept its cached `NotificationFeatureOption` value until killed (`pid 7381 → 4694`).
3. On restart, `OplusBlurStartable.start()` re-read the DB, saw the row absent, opened the gate, invoked `Blur.initBlur()`, and attempted `ServiceConnector.bindService(com.oplus.BlurService)` — proving that **process restart refreshes `AppFeature` caches**, while `com.oplus.blur` remaining uninstalled prevents the bind from succeeding.
4. No automatic live observer / push invalidation was observed for `NotificationFeatureOption` or `COUIMaterialStateManager` in acquired artifacts (`UNKNOWN` whether a `ContentObserver` exists for `system_material_blur_enable` without raw APK inspection).
