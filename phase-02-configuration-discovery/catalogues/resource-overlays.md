# Runtime Resource Overlays (RRO) Catalogue

Indexed `290` overlay APK paths from `all_files.txt` (`PMX110`, `CPH2767`, `OPLUS_OSSI`) and `cn2global`. Local `oplus_dump` for `RMX3943` contains only `etc/extension/` (`0` `/overlay/` APKs dumped), so `RMX3943`'s overlay set is listed as **UNKNOWN** pending root/ADB inspection of `/my_product/overlay/` and `/my_stock/overlay/`.

## 1. Overlay Distribution Across Inspected Builds

| Build | `my_product` | `my_stock` | `odm` | `product` | `system_ext` | `vendor` | Total |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `PMX110_C17_CN` (ColorOS 17 Flagship) | `30` | `0` | `2` | `12` | `10` | `12` | `66` |
| `CPH2767_OOS16_IN` (OxygenOS 16 Flagship) | `97` | `3` | `1` | `33` | `12` | `9` | `155` |
| `OPLUS_OSSI_C15_LIGHT` (realme C15 LightOS) | `18` | `2` | `0` | `18` | `12` | `9` | `59` |
| `MOD_ECOSYSTEM_REF` (`cn2global`) | — | — | — | — | — | — | `4` (+1 in repo? DB count `4`: `GmsConfigOverlayComms`, `ASI_Features`, `CommonEx`, `GSA`) |

*(Note: Minor count discrepancy `66` vs `67` in `_meta.json` arises because `_meta.json` matched non-APK overlay paths or sub-entries while `overlays.jsonl` strictly indexes `.apk` files.)*

## 2. Key UI / Framework / SystemUI / Fingerprint Overlays (`PMX110` ColorOS 17)

Observed verbatim in `PMX110/all_files.txt`:
- **Core UI Resource Overlays (`my_product/overlay/`):**
  - `com.android.SystemUIResOverlay.26015.apk` — Device-specific ColorOS 17 SystemUI RRO (`26015` = `PMX110` project ID; sets dimens, blur radii, corner radii, StatusBar padding)
  - `android_framework_res_overlay.display.product.26015.apk` — Display/framework resource overlay
  - `com.android.wallpaper.livepicker.overlay.26015.apk` (+ `_old.apk`) — Live wallpaper picker RRO
  - `aon.frameworkres.overlay.product.apk`, `NewCallOverlay.apk`, `OplusConfigOverlayComms.apk`, `CarrierConfigOverlay.26205.apk`
- **New ColorOS 17 Optical/Ultrasonic Fingerprint Animation Packs (`22` APKs):**
  - `SystemUIFingerprintRes_17_0_New_{FY,HY,Halo,JD,JJ,LY,MelodicStream,NONE,QY,SW,XW,ZF}_{Icon,Press}.apk` (`12` icon/press packs vs `7` legacy packs in `OPLUS_OSSI` Android 15!)

## 3. Structural Comparison (`CPH2767` & `OPLUS_OSSI` vs `PMX110`)

- **`OPLUS_OSSI` (LightOS realme `24700`)** ships:
  - `my_product/overlay/oplus_framework_res_rro_realme.apk`
  - `my_product/overlay/SystemUIWmShellResOverlay.24700.apk`
  - `my_stock/overlay/OplusFwkResOverlay/OplusFwkResOverlay.apk`
  - `my_stock/overlay/OplusSystemuiResOverlay/OplusSystemuiResOverlay.apk`
  - `vendor/overlay/FrameworkResOverlay.apk`, `FrameworkResOverlayExt.apk`, `SystemUIResOverlay.apk`
- **`CPH2767` (OnePlus Global)** adds regional GMS & telephony overlays under `my_product/cust/<REGION>/overlay/` (`EUEX`, `EU-EEA-Double`, `IN`, `RU`, `TR`, `JP`, `BR`, `MEA`, `APC`, `ROW`) plus `oplus_framework_res_rro_oneplus.apk` and `android_framework_res_rro_export_oneplus.apk`, and **already ships `SystemUIFingerprintRes_17_0_*` packages on OxygenOS 16.0.10**!

## 4. Relevance & Limitations for `RMX3943` Modding

1. **Non-root `cmd overlay fabricate` blocked:** Confirmed in `Matte/README.md` (`Non-root shell cannot fabricate overlays` since Android 16/17). KernelSU-Next root mount or privileged `overlay` commands are required for RRO injection.
2. **Project-ID Tied Overlay Names:** `my_product/overlay/` APKs carry the hardware project ID (`26015`, `24877`, `24700`). Therefore `RMX3943` almost certainly carries `*.24723.apk` RROs and `my_stock/overlay/OplusSystemuiResOverlay` (**INFERRED**; requires on-device read of `/my_product/overlay/` and `/my_stock/overlay/`).
3. **`OVERLAY_DISABLED` Flag:** `RMX3943` declares `com.android.launcher.OVERLAY_DISABLED` in `my_stock/etc/extension/com.oplus.app-features.xml`, making Launcher RROs or Launcher internal overlay styling inactive unless cleared.
