# Phase 04 — Runtime validation on device (RMX3943)

Status: **in progress — blocked on one reboot** (priv-app install of `com.oplus.blur`).

Phase 03.2 finished static reverse engineering with 7 open questions that could only be
answered at runtime. This phase runs controlled, reversible experiments on the live device
(KernelSU-Next root, `u:r:ksu:s0`) to confirm or refute those conclusions.

## Environment (captured at session start)

| Item | Value |
|---|---|
| Firmware | `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37) |
| `persist.sys.oplus.anim_level` | **3** (stock `build.prop` ships 4) |
| `ro.oplus.animationlevel` | **unset** → `getPlatformAnimationLevel()` falls back to `ro.oplus.lightos=true` → **1** |
| `ro.oplus.gaussianlevel` | **1** → `isSupportBlur()` false everywhere |
| `ro.oplus.lightos` / `ro.oplus.os_type` | `true` / `light_low` |
| `debug.systemui.gaussblur_level` | unset (no DEBUG_LEVEL override) |
| `debug.systemui.anim_level` | unset |
| `sys.oplus.anim_level` / `sys.oplus.blur.level` | `1` / `3` — inert, zero consumers (confirmed again) |
| `sys.oplus.blur_enable` / `live_blur` / `support_blur` | `1` / `1` / `1` — observed only, no consumer found in decompiled trees |
| `persist.sys.unirender.composeuni.enable` | `false` (written by `GlobalUniRenderRUSHelper.resetOldProp()`) |
| `sys.unirender.composeuni.boot` | `0` |
| `sys.unirender.com.android.launcher.enable` | `0` |
| `ro.surface_flinger.supports_background_blur` | `1` |
| `settings system_material_blur_enable` | `1` |
| `settings system_material_stroke_enable` | `0` |
| `settings global disable_window_blurs` | `0` |
| animator / window / transition scale | `1.0` / `1.0` / `1.0` |
| enabled RRO overlays | **56** (static catalogue counted 22 OPlus-only — see F-4.06) |

## Headline result

The device does not merely *flag* blur off — it **does not install the blur engine at all**:

```
/my_stock/etc/config/app_v2.xml
  <disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>
```

`com.oplus.blur` (the platform-signed blur engine shipped at
`/system_ext/priv-app/BlurService/BlurService.apk`) is therefore absent from PackageManager,
SystemUI's `ServiceConnector` cannot bind, and the entire blur/material stack is dead by
design. Every "flagship" visual feature that needs a backdrop is consequently a dead branch,
which is exactly why `anim_level=1` on this device produces transparent surfaces with nothing
behind them.

## Files

| File | Content |
|---|---|
| `evidence-log.md` | Chronological lab notebook: every command, trimmed output, interpretation |
| `findings.md` | F-4.01 … F-4.07, each with evidence and implications |
| `experiment-plan.md` | Staged plan (0 → 5), current status, decision gates |
| `module.md` | The `coloros17-blur-enable` Magisk module: design, checksum, install/verify/rollback |
| `modules/` | Module source + `coloros17-blur-enable-v1.zip` |

## Safety model

- No partition is ever written. The only persistent changes so far: one row deleted from
  `/data/system/config_feature.db` (backed up to `/sdcard/config_feature.db.bak`) and one
  test install (`pm install`, reverted with `pm uninstall`).
- Everything else is `setprop`/`killall` and read-only `dumpsys`/`getprop`.
- The module bind-mounts a generated file; removing the module and rebooting restores the
  original SKU list untouched.
