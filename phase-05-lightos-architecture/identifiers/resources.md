# Resources & Runtime Resource Overlays (RROs)

**Target firmware:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.

---

## 1. Verified Boolean Resources (Group C — `F-3.5-02`)

| # | Resource Identifier | Artifact & File Path | Base Value | Overlay Override? | Effective Value | Consumer / Impact | Evidence Level |
|---|---|---|---|---|---|---|---|
| 1 | `coui_blur_enable` | `SystemUI.apk` → `res/values/bools.xml:114` | `true` | None (`OplusSystemuiResOverlay` overrides only `qs_footer_date_search_width` & QS tile strings) | `true` | Base COUI blur capability resource inside SystemUI | `VERIFIED` (`F-3.5-02`) |
| 2 | `is_immersive_theme` | `SystemUI.apk` → `res/values/bools.xml:143` | `false` | None | `false` | Immersive theme flag inside SystemUI | `VERIFIED` (`F-3.5-02`) |

---

## 2. Verified Framework Animation Resources (`F-3.5-03`)

`oplus-framework.jar` → `com.oplus.util.OplusAnimationUtils.getPlatformAnimation()` remaps four standard slide animation resource IDs to their `*_low` variants whenever `OplusPlatformLevelUtils.getPlatformAnimationLevel() == 1` (permanently `true` on RMX3943 due to `ro.oplus.lightos=true` and unset `ro.oplus.animationlevel`):

| Standard Resource ID | Mapped `_low` Resource ID | Resource Name Pattern | Verified `_low` Behavior | Evidence Level |
|---|---|---|---|---|
| `201981966` | `201982011` | `oplus_open_slide_*` → `*_low` | Duration `350 ms` → `283/162/183 ms`, travel `100%` → `25%`, `-30%` → `-6.5%`, exit `100%` → `50%` linear, open alpha `100 ms` `0→1` fade | `VERIFIED` (`F-3.5-03`) |
| `201981969` | `201982012` | `oplus_open_slide_*` → `*_low` | Same `_low` mapping | `VERIFIED` (`F-3.5-03`) |
| `201981972` | `201982013` | `oplus_close_slide_*` → `*_low` | Same `_low` mapping | `VERIFIED` (`F-3.5-03`) |
| `201981973` | `201982014` | `oplus_close_slide_*` → `*_low` | Same `_low` mapping | `VERIFIED` (`F-3.5-03`) |

---

## 3. Historical vs. ColorOS 17 Overlay Packages (`overlays.md`, `F-4.06`)

| Overlay Package | Target Package | Priority | Static | RMX3943 State | APK / Partition | Key Resources | Evidence Level |
|---|---|---|---|---|---|---|---|
| `com.android.systemui.oplus.res.overlay` | `com.android.systemui` | `100` | `True` | `ENABLED` | `my_stock/OplusSystemuiResOverlay.apk` | `qs_footer_date_search_width`, QS tile strings (`quick_settings_tiles_default`, `quick_settings_tiles_light_os_default`, `quick_settings_tiles_stock`, `stat_sys_tool_gt_mode` in historical C15: 36 vs 21 entries) | `VERIFIED` (`overlays.md`, `F-3.5-02`) |
| `com.oplus.framework.res.overlay` | `oplus` | `100` | `True` | `ENABLED` | `my_stock/OplusFwkResOverlay.apk` | Historical C15: `splash_screen_black_*`, `task_snapshot_black_packages`, `icon_mask_*`, `oplus_uxicon_common_style_path_exp` | `VERIFIED` (`overlays.md`) |
| `com.oplus.framework.rro.realme` | `oplus` | `1000` | `True` | `ENABLED` | `my_product/oplus_framework_res_rro_realme.apk` | Realme brand framework overrides | `VERIFIED` (`overlays.md`) |
| `com.oplus.framework.rro.devicecase` | `oplus` | `1000` | `True` | **`NOT_INSTALLED`** | `my_product/oplus_framework_res_rro_devicecase_24723.apk` | Device-case resources (cannot affect live device) | `VERIFIED` (`overlays.md`, `findings-index.md`) |
| `android.frameworkres.overlay.android.product` | `android` | `700` | `True` | `ENABLED` | `my_product/...24723.apk` | Product-specific (`24723`) Android framework resources | `VERIFIED` (`overlays.md`) |
| `android.frameworkres.overlay.display.product` | `android` | `700` | `True` | `ENABLED` | `my_product/...24723.apk` | Product-specific (`24723`) display resources | `VERIFIED` (`overlays.md`) |
| `com.oplus.overlay.comms` | `android` | `1` | `True` | `UNLISTED` | `my_product/OplusConfigOverlayCommsEx.apk` | Comms overlay | `VERIFIED` (`overlays.md`) |

### Runtime Overlay Count Reconciliation (`F-4.06`)
- `cmd overlay list | grep -c '[x]'` at runtime on RMX3943 = **56 enabled overlays**.
- Phase 03.5 static catalogue (`overlays.md`) lists **60 total APKs** (including 26 fingerprint animation overlays, 24 disabled / 2 enabled), with **22 OPlus-relevant enabled** overlays in the static summary.
- The delta (56 vs 22) reflects Google/MTK mainline overlays and the 3 dynamic theme overlays (`com.android.systemui:{neutral,accent,dynamic}`), not missing LightOS overlays.
- **Evidence level:** `VERIFIED` (measurement) / `HYPOTHESIS` (exact delta breakdown pending full `cmd overlay list` dump).

---

## 4. Historical vs. C17 Notes
- `quick_settings_tiles_default` (36 tiles) vs `quick_settings_tiles_light_os_default` (21 tiles) were directly verified in historical `RMX3943_15.0.0.1011(EX01)` `OplusSystemuiResOverlay.apk`.
- On C17 `RMX3943_17.0.0.110(EX01)`, `F-3.5-02` confirms the enabled `OplusSystemuiResOverlay` overrides only `qs_footer_date_search_width` and QS tile strings; exact tile counts inside the C17 APK require raw APK verification (`UNKNOWN`).
