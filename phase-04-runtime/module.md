# Module: `coloros17-blur-enable` v1.0

Source: `modules/coloros17-blur-enable/`
Archive: `modules/coloros17-blur-enable-v1.zip` (2 962 bytes)

```
sha256 c9d153197caf782feda7062126d53f0d79dc35d60aac029a5de864ddcc8b146a
```

## Design

The module does **not** ship a hand-edited copy of the SKU list (transcription risk, and it
would go stale after an OTA). At `post-fs-data` — i.e. before PackageManagerService scans
`/system_ext/priv-app` — it:

1. waits for `/my_stock/etc/config/app_v2.xml`
2. exits if the `com.oplus.blur` entry is already absent (idempotent)
3. `sed '/pkg="com\.oplus\.blur"/d'` the live file into `$MODDIR/app_v2.xml`
4. `chcon u:object_r:system_file:s0` so system_server can read it
5. `mount --bind` the copy over the original
6. logs the result to logcat tag `blurmod`

Nothing else is modified. The original file is never written to; a reboot removes the mount.

`customize.sh` aborts the install if the target file does not exist, so the module cannot be
applied to a different device by accident.

`service.sh` is a placeholder holding the later levers, all commented out:

```sh
# resetprop ro.oplus.gaussianlevel 3
# resetprop ro.oplus.animationlevel 3
# content delete --uri content://com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider/app_feature --where _id=50
```

## Install

```bash
adb push coloros17-blur-enable-v1.zip /sdcard/
adb shell su -c "ksud module install /sdcard/coloros17-blur-enable-v1.zip"
adb reboot
```

Manual fallback: unzip into `/data/adb/modules/coloros17-blur-enable/` (scripts `0755`), reboot.

## Verify

```bash
adb shell "logcat -d | grep blurmod"                    # "OK app_v2.xml patched"
adb shell "pm path com.oplus.blur"                      # /system_ext/priv-app/BlurService/BlurService.apk
adb shell "pm query-services -a com.oplus.BlurService"  # exported=true
```

Then re-delete the feature row (the provider re-imports XML at boot) and restart SystemUI:

```bash
adb shell "su -c 'content delete --uri content://com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider/app_feature --where _id=50'"
adb shell su -c "killall com.android.systemui"
adb shell "logcat -d -v time | grep -i 'BlurApp' | tail -20"
adb shell "ps -A | grep -iE 'blur'"
```

Success criteria: `[bindService] success=true` and a running `com.oplus.blur` process.

## Rollback

```bash
adb shell su -c "ksud module remove coloros17-blur-enable"
adb reboot
```

Also restore the feature DB if needed:

```bash
adb shell su -c "cp /sdcard/config_feature.db.bak /data/system/config_feature.db"
```
(only as a last resort — prefer `content insert … --bind featurename:s:com.android.systemui.gauss_blur_disabled`)
