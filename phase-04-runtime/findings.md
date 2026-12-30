# Findings — Phase 04 (runtime)

Evidence levels follow the Phase 01 convention: **Verified** (directly inspectable code,
device state, or reproducible measurement), **Strong** (multiple consistent signals),
**Community**, **Hypothesis**, **Unknown**.

---

## F-4.01 — The SKU capability switchboard is `/my_stock/etc/config/app_v2.xml`

**Evidence: Verified** (file read from the device, cross-checked against PackageManager state)

```xml
<!-- /my_stock/etc/config/app_v2.xml — 31 lines, 1608 bytes -->
<app version="1.0">
  <disable pkg="com.android.contacts" priority="10"/>
  ...
  <del_disable pkg="com.heytap.wallet" priority="10" name="GlobalWallet.apk"/>
  ...
  <disable pkg="com.oplus.beaconlink" priority="10" memory="4"/>
  ...
  <disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>
  ...
</app>
```

`com.oplus.blur` is listed with `memory="4,6,8"`, i.e. disabled on 4, 6 and 8 GB devices.
This device (RMX3943, 6 GB class) falls inside that set, and the package is indeed absent
from PackageManager while 119 other `/system_ext` packages are installed normally.

Packages disabled on this SKU by the same file (partial list, all verified in the file):

| Package | Note |
|---|---|
| `com.oplus.blur` | blur engine (this phase's target) |
| `com.oplus.aipaint`, `com.oplus.aiwidgets` | AI paint / AI widgets |
| `com.oplus.leftscreen` | left-screen (Shelf/Assist) |
| `com.oplus.beaconlink` | `memory="4"` only |
| `com.oplus.nearcomm`, `com.oplus.dfs`, `com.oplus.qualityprotect` | OPlus services |
| `com.oplus.rsmcsatellite`, `com.oplus.ttsatellite` | satellite messaging |
| `com.heytap.wallet` | `del_disable` (delete) |
| `com.taboola.scoop`, `ru.yandex.androidkeyboard` | preload apps |
| `com.android.contacts`, `com.android.incallui`, `com.android.mms` | replaced by OPlus variants |

**Implication.** "Enable every flagship/pro feature" is not a flag problem. The OEM gates
capability here, per RAM tier, before the package is even installed. Any plan that only flips
system properties or app features is incomplete by construction.

---

## F-4.02 — Why the whole blur/material stack is dead (end-to-end chain, now verified)

**Evidence: Verified** — every link observed at runtime or read in code.

```
/my_stock/etc/config/app_v2.xml  <disable pkg="com.oplus.blur" memory="4,6,8"/>
        │
        ▼
PackageManagerService never installs com.oplus.blur
   pm path com.oplus.blur        -> empty
   dumpsys package com.oplus.blur-> Unable to find package
        │
        ▼
SystemUI OplusBlurStartable.start()
   if (isGaussBlurDisabled || (isLowGaussianLevel && !isLightOsGaussianLevel)) return;
   Blur.initBlur(context);                       ← gate OPENS once the feature row is deleted
        │
        ▼
BlurDrawableManager.init() → ServiceConnector.bindService()
   Intent { act=com.oplus.BlurService pkg=com.oplus.blur }
        │
        ▼
[bindService] success=false   /   "Unable to start service ... : not found"
        │
        ▼
No blur engine, no RenderEngine sessions
        │
        ▼
MaterialColorManager / NotificationMaterialColorModeController still write
transparent fill colours at anim_level ≤ 2  →  transparent surface, nothing behind it
```

Measured at the same time:

- `dumpsys SurfaceFlinger | grep backgroundBlurRadius` → **160/160 layers = 0**
- `ps -A | grep -i blur` → empty (no `com.oplus.blur` process)
- `dumpsys activity services | grep -i blur` → empty
- `dumpsys SurfaceFlinger` still shows
  `EarlyWakeupInfo{... BlurUtils::setPersistentEarlyWakeup, isStartRequest: true}`
  i.e. SystemUI *asks* for blur wakeups that can never be serviced.

**Implication.** The "transparent without backdrop" artefact at `anim_level=1` is not a bug
in the scrim code; it is the predictable result of enabling a transparency branch whose
renderer is not installed. This also explains why OPlus sets
`com.android.systemui.gauss_blur_disabled=true` and `ro.oplus.gaussianlevel=1`: they are
*consequences* of the SKU decision, not independent policy choices.

---

## F-4.03 — App features are SQLite rows served by system_server, mutable at runtime

**Evidence: Verified** (provider record, DB path, schema, read path, and a successful write)

```
authority : com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider
process   : android (system_server)
db        : /data/system/config_feature.db
table     : app_feature(_id INTEGER PRIMARY KEY, featurename TEXT, parameters TEXT, lists TEXT)
            (+ app_feature_first / app_feature_second for dual-SIM slots)
read path : ContentResolver.query(uri, "featurename=?", [key])
            AppFeatureProviderUtils.isFeatureSupport(key) == (row exists)
            AppFeatureProviderUtils.getBoolean(...) parses "parameters" as "type:value"
```

Observed rows: `_id=50 com.android.systemui.gauss_blur_disabled` (`parameters=NULL`),
`_id=231 com.android.systemui.pan_view_gauss_blur_disabled` (`parameters=NULL`),
`com.oplus.appcompat.texture_effect.Enable` → **absent**.

Write permissions: the provider requires `oplus.permission.OPLUS_COMPONENT_SAFE`;
`adb shell` (uid 2000) is rejected, **root (uid 0) passes**.

Working incantation (note: `--where "featurename='…'"` nested inside `su -c "…"` silently
matches 0 rows — use `_id` or single-quote the whole command):

```
adb shell "su -c 'content delete --uri content://com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider/app_feature --where _id=50'"
```

**Implication.** Feature flags can be tested without reflashing, and `texture_effect.Enable`
can be *created* (not just toggled) because `isFeatureSupport`/`getBoolean` only need a row.
Caveat: `ConfigManager.execAppFeatureInit()` re-imports the XML at every boot, so runtime
deletions are not persistent.

---

## F-4.04 — A data-app copy of a system service is forced `exported=false`

**Evidence: Verified** (manifest vs PackageManager state vs bind result)

| Source | `exported` |
|---|---|
| APK manifest (AXML parse) | `true` |
| `pm query-services` after `pm install` into `/data/app` | **`false`** |
| Result | `SecurityException: Not allowed to bind to service` |

The copy is genuinely platform-signed (`seinfo=platform:targetSdkVersion=37`), so this is not
a signature-trust downgrade — it is a component-exposure policy applied to non-privileged
installs.

**Implication.** The engine is usable only as a **priv-app**, i.e. only when
PackageManagerService installs it from `/system_ext/priv-app`, i.e. only when the SKU disable
list stops excluding it. There is no flag, appop or `pm` command that can promote a data-app
service to exported.

---

## F-4.05 — BlurService package facts (for future work)

**Evidence: Verified** (AXML parse + device `dumpsys`)

| Field | Value |
|---|---|
| package | `com.oplus.blur` |
| version | `170000007` / `17.0.7` |
| minSdk / targetSdk | `33` / `37` |
| service | `com.oplus.blur.BlurService` (`exported=true`, `singleUser=true`, `directBootAware=true`) |
| service permission | `oplus.permission.OPLUS_COMPONENT_SAFE` |
| action | `com.oplus.BlurService` |
| app meta-data | `AppCode=140101` |
| requested permissions | incl. `android.permission.READ_FRAME_BUFFER`, `oplus.permission.OPLUS_COMPONENT_SAFE`, `com.oplus.permission.safe.{PROTECT,POWER,APP_MANAGER}`, `INTERACT_ACROSS_USERS_FULL` |
| signing | APK Signature Scheme v2/v3 (`APK Sig Block 42`), no v1 (`META-INF/MANIFEST.MF` absent) |
| APK path / size | `/system_ext/priv-app/BlurService/BlurService.apk`, 1 221 953 bytes |

**Implication.** `READ_FRAME_BUFFER` is a signature|privileged permission; the platform
signature plus priv-app placement is what makes the engine able to capture the screen at all.

---

## F-4.06 — Overlay count: 56 enabled at runtime vs 22 in the static catalogue

**Evidence: Verified** (measurement) / **Hypothesis** (explanation)

`cmd overlay list | grep -c '[x]'` → **56**. The Phase 03.5 catalogue recorded 22 enabled
overlays, which matches only the OPlus-specific RROs; the runtime set additionally contains
Google/MTK mainline overlays and the three `com.android.systemui:{neutral,accent,dynamic}`
theme overlays.

**Implication.** Catalogue counts must be read as "OPlus overlays", not "all enabled
overlays". No behavioural impact on this phase, but the report numbers should not be compared
naively.

---

## F-4.07 — Runtime confirmations of Phase 03 findings

| Phase 03 finding | Runtime observation | Verdict |
|---|---|---|
| F-3.3-14 UniRender/ComposeUni forced off | `persist.sys.unirender.composeuni.enable=false`, `sys.unirender.composeuni.boot=0`, `sys.unirender.com.android.launcher.enable=0` | confirmed |
| F-3.3-01 platform animation level = 1 | `ro.oplus.animationlevel` absent, `ro.oplus.lightos=true` | confirmed |
| `sys.oplus.*` are inert | present (`anim_level=1`, `blur.level=3`) with no consumer | consistent |
| `texture_effect.Enable` undeclared | `content query` → `No result found.` | confirmed |
| `gauss_blur_disabled` declared | `_id=50` row present | confirmed |
| `Blur.initBlur` is SystemUI-only | gate opened in SystemUI after the row was deleted | confirmed |

Additional observation, **Unknown** classification: `sys.oplus.blur_enable=1`,
`sys.oplus.live_blur=1`, `sys.oplus.support_blur=1` exist at runtime but no consumer was found
in the decompiled trees. They may be read by native code or by an APK outside the acquired
set.
