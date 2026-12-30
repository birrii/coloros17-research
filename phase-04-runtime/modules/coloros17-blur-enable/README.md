# coloros17-blur-enable (RMX3943 / ColorOS 17)

## What it does
`/my_stock/etc/config/app_v2.xml` contains the per-SKU disable list:

```xml
<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>
```

Because of that line, `com.oplus.blur` (the platform-signed blur engine, shipped at
`/system_ext/priv-app/BlurService/BlurService.apk`) is never installed, so SystemUI's
`ServiceConnector` fails with `bindService success=false` and the whole blur/material
stack is dead by design.

This module generates a copy of that XML with the single `com.oplus.blur` line removed
and bind-mounts it over the original in `post-fs-data`, i.e. before PackageManagerService
scans `/system_ext/priv-app`. Nothing else is touched.

## Install
```
adb push coloros17-blur-enable-v1.zip /sdcard/
adb shell su -c "ksud module install /sdcard/coloros17-blur-enable-v1.zip"
adb reboot
```

## Verify after boot
```
adb shell "pm path com.oplus.blur"                      # expect /system_ext/priv-app/...
adb shell "pm query-services -a com.oplus.BlurService"   # expect exported=true
adb shell "logcat -d | grep blurmod"                     # expect "OK app_v2.xml patched"
```

## Rollback
Remove the module (KernelSU app or `ksud module remove coloros17-blur-enable`) and reboot.
The bind mount disappears with the reboot; the original file is never written to.

## Known limits
- The engine must still get `READ_FRAME_BUFFER`; it is platform-signed (`seinfo=platform`),
  so this should be granted as priv-app.
- `com.android.systemui.gauss_blur_disabled` must be deleted from `config_feature.db`
  again after every boot (the provider re-imports XML at boot). See `service.sh`.
- Enabling the engine on a 4/6/8 GB device is exactly what the OEM disabled; expect
  frame drops. This module only proves/denies feasibility.
