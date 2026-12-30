# Experiment plan — staged, single-variable, revertible

Rule for the whole phase: change **one** thing, measure, keep or revert. Never enable two
levers in the same boot unless the step explicitly says so.

| Stage | Change | Needs reboot | Status | Outcome |
|---|---|---|---|---|
| **0** | Baseline capture (props, settings, overlays, SF blur radius, processes, video) | no | **done** | `backgroundBlurRadius=0` on all 160 layers; no blur process; 56 overlays; scales 1.0 |
| **1a** | Delete `gauss_blur_disabled` row (`_id=50`) | no | **done** | row gone, verified by `content query` |
| **1b** | `killall com.android.systemui` | no | **done** | gate opened: `OplusBlurStartable` reached `Blur.initBlur()` |
| **1c** | Measure bind | no | **done** | `[bindService] success=false` — engine package not installed |
| **1d** | Diagnose | no | **done** | `com.oplus.blur` absent from PMS; APK present; 119 other system_ext packages installed |
| **1e** | Find the gate | no | **done** | `/my_stock/etc/config/app_v2.xml` → `<disable pkg="com.oplus.blur" memory="4,6,8"/>` |
| **1f** | Probe: install as data-app | no | **done (reverted)** | installs, platform-signed, but `exported=false` → `SecurityException`, bind still fails |
| **1g** | Install module + reboot → priv-app | **yes** | **next** | decision gate: does `pm path` show `/system_ext/priv-app/…` and `exported=true`? |
| **1h** | Re-delete feature row, restart SystemUI, measure bind | no | pending | gate: `[bindService] success=true` + process `com.oplus.blur` |
| **1i** | Measure blur while shade is open | no | pending | gate: any `backgroundBlurRadius>0`, or a wallpaper-blur drawable with real content |
| **2** | `resetprop ro.oplus.gaussianlevel 3` | yes | blocked by 1g | makes `isSupportBlur()` true for framework/launcher paths |
| **3** | `anim_level=1` + engine alive | no | blocked by 1h | the "coherent flagship" state: transparency *with* backdrop |
| **4** | Create `texture_effect.Enable=true` + `system_material_stroke_enable=1` | no | blocked by 3 | spotlight/caustic (`checkOPlusViewSubSDK(40,12)` already passes: SDK 40 / sub 23) |
| **5** | Remove `light_weight_os` / `windowanimaiton.light`, `resetprop ro.oplus.animationlevel 3` | yes | blocked by 4 | launcher/WM flagship motion; highest bootloop risk, do last |

## Decision gates

- **Gate A (stage 1g):** if after the module + reboot `pm path com.oplus.blur` still does not
  point at `/system_ext/priv-app`, the bind mount did not take effect (SELinux or timing).
  Then: inspect `logcat -d | grep blurmod`, `ls -Z /my_stock/etc/config/app_v2.xml`,
  and try `service.sh` (late_start) instead of `post-fs-data.sh`.
- **Gate B (stage 1h):** if the package is priv-app and `exported=true` but the bind still
  fails, the remaining suspect is `READ_FRAME_BUFFER`/`OPLUS_COMPONENT_SAFE` enforcement —
  check `dumpsys package com.oplus.blur | grep -A2 'install permissions'`.
- **Gate C (stage 1i):** if the engine binds but no blur appears, the RenderEngine/native side
  (`librenderkit.so`) is the limit on MT6835 — then "real blur" is impossible and the only
  coherent state is Set B (`anim_level=3/4`, opaque, no material).

## Known unavoidable conflicts (cannot be engineered away)

- Material/blur code paths only exist at `anim_level ≤ 2` (`COUIMaterialStateManager
  .isLowAnimationLevel()` returns early at ≥ 3), while `anim_level ≤ 2` simultaneously turns
  **off** `OplusViewCacheRusHelper` view caching and the UX-boost path. Enabling material
  therefore always costs those two regressions.
- `anim_level ≤ 2` also selects `BlurTypeBlendWallpaper` for the shade and the 2-element QS
  panel animation; those are only *coherent* if the engine is alive.

## Risks

| Risk | Mitigation |
|---|---|
| Bootloop from a bad bind mount | Module only touches one XML; if it breaks, remove module from KernelSU safe mode or `magisk --remove-modules` / `ksud module remove` via recovery |
| OEM disable list restored by OTA | Module regenerates the patch from the live file at each boot |
| Frame drops / jank on 4–8 GB tier | This is exactly why OPlus disabled it; measure before keeping |
| Feature row re-imported at boot | `service.sh` has the ready-made `content delete … --where _id=50` line (commented) |
