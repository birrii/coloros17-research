# Evidence log — runtime session (2026-12-30)

Every step, trimmed output, and what it proved. Steps marked **[change]** modified the device.

## S0.1 — baseline properties (read-only)

```
[persist.sys.oplus.anim_level]: [3]      [ro.oplus.gaussianlevel]: [1]
[ro.oplus.lightos]: [true]               [ro.oplus.os_type]: [light_low]
[ro.oplus.display.disable.volume_blur]: [1]
[debug.renderengine.graphite]: [false]
[persist.sys.unirender.composeuni.enable]: [false]
[sys.unirender.composeuni.boot]: [0]     [sys.unirender.com.android.launcher.enable]: [0]
[sys.oplus.anim_level]: [1]              [sys.oplus.blur.level]: [3]
[sys.oplus.blur_enable]: [1]             [sys.oplus.live_blur]: [1]     [sys.oplus.support_blur]: [1]
[ro.surface_flinger.supports_background_blur]: [1]
```
`ro.oplus.animationlevel`, `debug.systemui.gaussblur_level`, `debug.systemui.anim_level` are
**absent**. Settings: `system_material_blur_enable=1`, `system_material_stroke_enable=0`,
`animationBlurrySwitch=1`, `disable_window_blurs=0`. Root: `uid=0(root) context=u:r:ksu:s0`.

**Proves:** platform animation level = 1 via lightos fallback (F-3.3-01 at runtime);
ComposeUni reset already happened (F-3.3-14 at runtime); no debug tier override is active.

## S0.2 — SurfaceFlinger, processes, providers (read-only)

```
dumpsys SurfaceFlinger | grep -i blur
  EarlyWakeupInfo{... trace: com.android.systemui.statusbar.BlurUtils::setPersistentEarlyWakeup, isStartRequest: true}
  ... backgroundBlurRadius=0   (every layer, 160 occurrences)
ps -A | grep -iE 'blur|uxdesign|colorful|systemui'
  u0_a269  7381  ... S com.android.systemui
dumpsys activity providers | grep -i appfeature
  ContentProviderRecord{... android/com.oplus.customize.appfeature.configprovider.AppFeatureProvider}
  authority=com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider
```
**Proves:** zero blur compositing; no BlurService process; app features are served by
system_server through a ContentProvider (not by a flat file read at each call).

## S0.2b — animation scales, overlays, feature rows (read-only)

```
settings get global animator_duration_scale|window_animation_scale|transition_animation_scale -> 1.0 1.0 1.0
cmd overlay list | grep -c '\[x\]'   -> 56
content query ... --where "featurename='com.android.systemui.gauss_blur_disabled'"
  Row: 0 _id=50, featurename=com.android.systemui.gauss_blur_disabled, parameters=NULL, lists=NULL
content query ... --where "featurename='com.android.systemui.pan_view_gauss_blur_disabled'"
  Row: 0 _id=231, ..., parameters=NULL, lists=NULL
content query ... --where "featurename='com.oplus.appcompat.texture_effect.Enable'"
  No result found.
su -c "find /data -name config_feature.db"  -> /data/system/config_feature.db
```
**Proves:** feature flags are DB rows; `texture_effect.Enable` is genuinely undeclared;
`parameters=NULL` means row-existence semantics is what matters.

## S1a — backup [change: none]

```
su -c "cp /data/system/config_feature.db /sdcard/config_feature.db.bak"   -> pulled, 212992 bytes
```

## S1b — delete `gauss_blur_disabled` row [change]

```
content delete ... (as shell)  -> SecurityException: requires oplus.permission.OPLUS_COMPONENT_SAFE (uid=2000)
content delete ... --where _id=50 (as root, single-quoted)  -> (no output)
content query ... gauss_blur_disabled  -> No result found.
```
Notes: quoting `--where "featurename='…'"` inside `su -c "…"` silently matched 0 rows;
`--where _id=50` with the command single-quoted works. Root (uid 0) passes the
`OPLUS_COMPONENT_SAFE` check.

## S1c — restart SystemUI [change]

```
adb logcat -c; su -c "killall com.android.systemui"
ps -A | grep systemui  -> u0_a269  4694 ... (pid changed from 7381)
```

## S1d — result

```
logcat -d | grep BlurApp
  W/BlurApp_1.0.49-ServiceConnector: [bindService] wait for retry   (x2)
  I/BlurApp_1.0.49-ServiceConnector: [bindService] success=false
dumpsys activity services | grep -i blur  -> (empty)
ps -A | grep -iE 'blur'                   -> (empty)
dumpsys SurfaceFlinger | grep -oE 'backgroundBlurRadius=[0-9]+' | sort | uniq -c
  160 backgroundBlurRadius=0
```
**Proves:** the startable gate opened (`OplusBlurStartable.start()` reached
`Blur.initBlur()`), the engine bind **failed**, and nothing composites blur.

## S1f/S1g — why the bind fails

```
pm path com.oplus.blur                 -> (empty)
dumpsys package com.oplus.blur         -> Unable to find package: com.oplus.blur
pm list packages [-u] | grep -i blur   -> (empty)
ls -d /system_ext/priv-app/*Blur*      -> /system_ext/priv-app/BlurService
ls -l /system_ext/priv-app/BlurService -> BlurService.apk 1221953 bytes + oat/
cmd package list packages -f | grep -c system_ext -> 119
logcat -b all: W ActivityManager: Unable to start service Intent { act=com.oplus.BlurService
               xflg=0x4 pkg=com.oplus.blur mCallingUid=10269 } U=0: not found
```
**Proves:** the APK is present and intact, 119 other system_ext packages are installed, but
`com.oplus.blur` was never installed.

## S1h/S1i — the gate

```
grep -rl "com.oplus.blur" /system_ext/etc /system/etc /my_product/etc /my_stock/etc /my_region/etc
  -> /system_ext/etc/sys_osense_scene_event_config.xml
  -> /my_stock/etc/config/app_v2.xml
su -c "grep -n -B6 -A14 com.oplus.blur /my_stock/etc/config/app_v2.xml"
  20:  <disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>
```
SELinux label of the apk is the normal `u:object_r:system_file:s0`, so the exclusion is
config-driven, not a label problem.

## S1j — manifest truth (offline AXML parse of the dump copy)

```
manifest  versionCode=170000007  versionName=17.0.7  package=com.oplus.blur
uses-sdk  minSdkVersion=33  targetSdkVersion=37
service   com.oplus.blur.BlurService  exported=True  singleUser=True  directBootAware=True
          permission=oplus.permission.OPLUS_COMPONENT_SAFE
action    com.oplus.BlurService
meta-data AppCode=140101
signing   APK Sig Block 42 present (v2/v3); no META-INF/MANIFEST.MF (no v1)
```

## S1k — test install as data app [change, later reverted]

```
su -c "pm install -r /system_ext/priv-app/BlurService/BlurService.apk"  -> Success
pm path com.oplus.blur -> /data/app/~~EMZnKzxwWfWi0VlRKYR9_Q==/com.oplus.blur-.../base.apk
pm query-services -a com.oplus.BlurService
  name=com.oplus.blur.BlurService  enabled=true  exported=false
  permission=oplus.permission.OPLUS_COMPONENT_SAFE  flags=0x40000000 (singleUser)
  ApplicationInfo: seinfo=platform:targetSdkVersion=37  uid=10382  versionCode=170000007
```

## S1l — result of the data-app install

```
killall com.android.systemui (pid -> 9718)
logcat -d | grep BlurApp
  E/BlurApp_1.0.49-ServiceConnector: [bindService] device isn't supported
  java.lang.SecurityException: Not allowed to bind to service Intent { act=com.oplus.BlurService xflg=0x4 pkg=com.oplus.blur }
ps -A | grep -i blur -> (empty)
```
**Proves:** even platform-signed, a **data-app** copy of the service is forced
`exported=false` by the platform/OEM policy, so SystemUI cannot bind. The engine is only
usable as a **priv-app**, i.e. only if it is installed by PackageManagerService from
`/system_ext/priv-app` — which the SKU list prevents.
