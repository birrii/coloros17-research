# Missing Evidence & Specific Phase 03 Data Requests

While autonomous research + local `oplus_dump` / `prop.txt` resolved `my_stock/etc/extension`, `my_product/etc/extension`, runtime properties, flagship ColorOS 17 (`PMX110`), and ColorOS 17 SystemUI `ScrimUtil`/`BlurDrawable` architecture, the following gaps cannot be resolved from public sources alone.

## 1. Specific `RMX3943` Directories / Files Needed Next (If Phase 03 Proceeds)

*(No device writes required—read-only static pull/dump of stock partitions or APKs only):*

| Exact Device Path (`RMX3943`) | Unresolved Question It Answers |
| :--- | :--- |
| `/my_product/etc/permissions/*.xml` & `/my_stock/etc/permissions/*.xml` | Confirms whether the ~110 `oplus.software.*` capabilities absent in `etc/extension/` are disabled at permission level or simply split into `etc/permissions/` (as seen in `PMX110` & `OPLUS_OSSI`). |
| `/my_region/etc/extension/*.xml` & `/my_region/build.prop` | Reveals EUEX-specific SystemUI/Launcher/Google/GDPR overrides not present in `my_product` or `my_stock` (note `prop.txt` confirms `my_region.type=EUEX_all`). |
| `/my_manifest/build.prop`, `/my_product/build.prop`, `/my_stock/build.prop`, `/vendor/build.prop`, `/system_ext/etc/build.prop` | Pinpoints **which partition sets** `persist.sys.oplus.anim_level=3` vs why `sys.oplus.anim_level=1`, `ro.oplus.gaussianlevel=1`, and `persist.sys.oplus.platformlevel=c:2,g:2`. |
| `/my_product/overlay/*.apk` & `/my_stock/overlay/*.apk` (especially `SystemUIResOverlay*.apk`, `OplusSystemuiResOverlay.apk`, `OplusFwkResOverlay.apk`) | Reveals whether `RMX3943` RROs override `dimens.xml` / `bools.xml` (blur radii, corner radii, animation durations) statically underneath LightOS flags! |
| `OplusSystemUI.apk` (`/system_ext/priv-app/SystemUI/`), `Launcher` (`/system_ext/priv-app/Launcher/` or `OplusLauncher`), and `framework.jar` / `oplus-framework.jar` | Exact `smali`/Java verification of: (a) how `ScrimUtil` evaluates `anim_level` + `gauss_blur_disabled` + `debug.systemui.gaussblur_level` + `system_material_blur_enable`, (b) what `com.android.systemui.enable_soa_vfx_in_light_os` and `apply_light_os_qs_tile=false` control, (c) why `sys.oplus.anim_level=1` appears alongside `persist.sys.oplus.anim_level=3`. |

## 2. Unresolved Technical Questions (`UNKNOWN` Items)

1. **`sys.oplus.anim_level=1` vs `persist.sys.oplus.anim_level=3` Origin:** Did `RMX3943` boot scripts or an earlier shell session set `sys.oplus.anim_level=1`, or does ColorOS 17 write `1` to `sys.oplus.anim_level` at runtime while keeping `persist.sys.oplus.anim_level=3`? Checking `/system_ext/etc/init/` and `/vendor/etc/init/` rc scripts on `RMX3943` will verify this immediately.
2. **Completeness of Live Blur Shaders in `RMX3943` SystemUI:** `PMX110` ships `FULL_WEIGHT` and `c17-statusbar` shows `BlurDrawable` / `BlurDrawableShaderBaseStringKt` AGSL shaders in flagship `SystemUI`. Inspecting `RMX3943`'s `SystemUI.apk` and `libposteffect*.so` / `liboplus*` will verify whether AGSL blur shaders are compiled into `RMX3943`'s build or stripped by `ro.oplus.lightos=true`.
3. **Actual `Settings.System` & `Settings.Secure` Runtime Values on `RMX3943`:** Whether `system_material_blur_enable`, `animationBlurrySwitch`, or `system_material_stroke_enable` exist in `RMX3943`'s `SettingsProvider` database out of the box.
4. **RRO Contents of `PMX110/my_product/overlay/com.android.SystemUIResOverlay.26015.apk`:** Publicly available in the `PMX110` GitLab repo, not yet binary-decoded (`apktool`/`aapt2` deferred outside static text/XML scope).
