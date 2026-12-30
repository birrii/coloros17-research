# Cross-Version Comparison: ColorOS 15 → OxygenOS 16 → ColorOS 17

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification
> **Builds Compared:**
> - Historical `RMX3943_15.0.0.1011(EX01)` (spec §5.1–5.4; Android 15 / API 35 — **not checked into repo**, cited from Phase 02 prompt context)
> - `oplus_ossi_dump` (`RE607CL1`, ColorOS 15 / realme UI 6 / API 35 / `oplus.api=34`, `sub_api=17` — in `external_dumps/`)
> - `CPH2767` (`OP612DL1`, OxygenOS 16 / V16.1.0 / API 36 / `oplus.api=38`, `sub_api=49` — in `external_dumps/`)
> - `RMX3943_17.0.0.110(EX01)` (`RE6092`, ColorOS 17 / V17.0.0 / API 37 / `oplus.api=40`, `sub_api=23` — Phase 02–04 verified records)

---

## 1. Evolution of LightOS & Configuration Architecture

| Dimension | `RMX3943_15.0.0.1011(EX01)` (Spec §5.1–5.4) | `oplus_ossi_dump` (C15, Repo) | `CPH2767` (OOS 16, Repo) | `RMX3943_17.0.0.110(EX01)` (C17, Repo) |
|---|---|---|---|---|
| **Android / API / OPlus API** | Android 15 / API 35 | Android 15 / API 35 / `oplus.api=34` | Android 16 / API 36 / `oplus.api=38` | Android 17 / API 37 / `oplus.api=40` (`sub_api=23`) |
| **`ro.oplus.image.my_stock.type`** | `GDPR_realme-Light` | `export_realme-Light` | `export_OnePlus` | `GDPR_realme-Light` |
| **`ro.oplus.lightos`** | *(not quoted in §5.1)* | `true` (`my_product/build.prop`) | Absent | `true` (`my_product` & `my_stock`) |
| **`ro.oplus.os_type`** | *(not quoted in §5.1)* | Absent in inspected props | `full` | `light_low` (`my_stock/build.prop:22`) |
| **`persist.sys.oplus.anim_level`** | *(not quoted in §5.1)* | `4` (`my_product/build.prop`) | `1` (`my_product/build.prop`) | `4` (stock `my_product:250`), `3` (live) |
| **Icon Shape (`icon_config`)** | Absent in `my_stock` inspected XML (ref) | Absent | `smooth_corner=30`, `smooth_weight=0.99` | Adds G2: `smooth_corner_g2=53.57143`, `smooth_weight_g2=3.0` |
| **Extension Layout** | Legacy `realme_product_rom_*` XMLs | Legacy + `/<part>/etc/extension/` | Modular `feature_*.xml` | Modular `feature_*.xml` + `trigger_manifest.xml` (`countrySwitch`) |
| **Blur / Scrim Layer** | `wallpaper_blur=int:0` | `gauss_blur_disabled`, `pan_view_gauss_blur_disabled`, `wallpaper_blur=0` | Flagship blur (no C17 `gaussblur_level`) | Adds `debug.systemui.gaussblur_level`, AGSL `DrawableShader`, `system_material_*`, `app_v2.xml` `com.oplus.blur` disable |
| **QS Tile Deformation** | Not declared (`apply_light_os_qs_tile`) | Not declared | Not declared | `qs_deform_enable=true` (unread decoy; `TileDeformOutlineProvider` unconditional) |
| **UniRender / ComposeUni** | Not seen | Not seen | `compile.re.cache.miss=1` | `GlobalUniRenderRUSHelper` resets ComposeUni props to `false`/`0` (XML absent) |

---

## 2. Historical `RMX3943_15.0.0.1011(EX01)` vs. ColorOS 17 `RMX3943` (Spec §5.1)

Verified `my_stock` SHA-256 of historical C15 dump (from spec §5.1): `9b689a58b14bfdf3affb52ad85ffbfc573a2f221b6b9187272991b937836e1f7` (1,898,676,224 bytes, EROFS).

| Declaration (Spec §5.1, C15 `RMX3943`) | Historical C15 Value | ColorOS 17 `RMX3943` (`research.db:occurrences`) | Status |
|---|---|---|---|
| `ro.oplus.image.my_stock.type` | `GDPR_realme-Light` | `GDPR_realme-Light` | **Persists unchanged** |
| `com.android.launcher.light_weight_os` | Declared | Declared (`my_stock`) | **Persists** (active consumer `jj.gdd.gde()`) |
| `com.android.launcher.OVERLAY_DISABLED` | Declared | Declared (`my_stock`) | **Persists** |
| `com.android.systemui.light_os` | Declared | Declared (`my_product`) | **Persists** |
| `com.android.systemui.device_rm` | Declared | `UNKNOWN` (not returned in `light` query; check `identifiers/app-features.md`) | Verify separately |
| `com.android.launcher.device_rm` | Declared | Declared (`my_stock`, `isRLMDevice()`) | **Persists** |
| `com.android.launcher.LAUNCH_APP_QUICK_SPEED` / `com.oppo.launcher.LAUNCH_APP_QUICK_SPEED` | Declared | Not verified in this classification pass | See `identifiers/app-features.md` |
| `com.android.systemui.keep_auto_brightness` | Declared | Not verified in this classification pass | See `identifiers/app-features.md` |
| `com.oplus.wallpapers.wallpaper_blur` | `int:0` | `int:0` (`my_product` & `my_stock`) | **Persists unchanged** |
| `com.oplus.ai.magicstudio.light_os.level` | `int:2` | `int:2` (`my_stock`) | **Persists unchanged** |
| `com.oplus.oassist.light_os_level` | `int:2` | `int:2` (`my_stock`) | **Persists unchanged** |
| `com.oplus.weather.light_os` | `boolean:true` | `boolean:true` (`my_stock`) | **Persists unchanged** |
| `com.oplus.smartsidebar.light_os` | `int:2` | `int:2` (`my_stock`) | **Persists unchanged** |
| `oplus.ptc.light_os_level` | `int:2` | `int:2` (`my_stock`) | **Persists unchanged** |
| `os.graphic.gallery.light_os_level` | `int:2` | `int:2` (`my_stock`) | **Persists unchanged** |
| `com.oplus.permission.light_os_level` | `int:2` | `int:2` (`my_stock`) | **Persists unchanged** |
| `com.oplus.deepthinker.lightweight.flag` | `int:1` | `int:1` (`my_stock`) | **Persists unchanged** |
| `com.oplus.screenshot.light` | `boolean:true` | `boolean:true` (`my_stock`) | **Persists unchanged** |
| `os.personalization.theme.inspiration_aod.disable` | `boolean:true` | LCD AOD exclusion continues | See `identifiers/app-features.md` |
| `athena.boot.optimize.delay.ms` | `long:210000` | Not verified in this classification pass | See `identifiers/app-features.md` |

> **Continuity Insight:** Nearly the entire `my_stock` LightOS `light_os_level=2` / `light_os=true` policy bundle carried over **verbatim** from Android 15 (`RMX3943_15.0.0.1011(EX01)`) to Android 17 (`RMX3943_17.0.0.110(EX01)`).

---

## 3. Historical COUI `AnimLevel` (Spec §5.2) vs. ColorOS 17

From historical `RMX3943_15.0.0.1011(EX01)` `/my_stock/app/NewSoundRecorder/NewSoundRecorder.apk` (SHA-256 `c7fd300649ba8b3373fe38e1236c3b65901e3866d0ed14c412629430a862dd27`, package `com.coloros.soundrecorder`):

- Enum `com.coui.appcompat.uiutil.AnimLevel` (exact OEM spelling preserved):
  - `HIGN_END = 1`
  - `MID_END = 2`
  - `LOW_END = 3`
  - `ULTRA_LOW_END = 4`
- Verified historical DEX `code_item` offsets (spec §5.2):
  - `AnimLevel` initializer: `0x35feec`
  - `UIUtil.getAnimLevelVersion`: `0x361884`
  - `UIUtil.confirmLevelAnim`: `0x361620`
  - `RoundCornerUtil.isVersionSupport`: `0x30ff18`
  - `RoundCornerUtil.isSmoothRoundRectOn`: `0x30fda0`
  - `RoundCornerUtil.getSystemProp`: `0x30ffd0`
- Smooth-corner predicate equivalence:
  `versionSupported && (animLevel < 3 || upgradeAnimLevel < 3) && (defaultSmoothWeight / 100.0 != 2.0)`
  with fallbacks `persist.sys.oplus.anim_level = 3`, `persist.sys.oplus.upgrade_anim_level = 3`, `persist.sys.oplus.default_smooth_weight = 170`, and version condition `SDK_INT > 31 && COUI OS version code >= 34`.
- **Direct Continuity in ColorOS 17:** In `oplus-framework.jar` on `RMX3943_17.0.0.110(EX01)`, `OplusSmoothRoundedManager.<clinit>` (`ws3.3-framework.md:126-156`) uses the **exact same formula**: `ANIM_LEVEL` default `3`, `UPGRADE_ANIM_LEVEL` default `3`, `(ANIM_LEVEL < 3 || UPGRADE_ANIM_LEVEL < 3) && (DEFAULT_G1_WEIGHT != 2.0f)`.
- **What Changed in ColorOS 17:** COUI added `COUIMaterialStateManager` with `MATERIAL_BLUR_ENABLE`, `WINDOW_BACKGROUND_BLUR_ENABLE`, `MATERIAL_STROKE_ENABLE`, and the AppFeature gate `MATERIAL_FEATURE_ENABLE` (`com.oplus.appcompat.texture_effect.Enable`, `ws3.5-overlays-config.md:67-118`).

---

## 4. Historical Overlays & OSense (Spec §5.3–5.4)

- **Overlays:** Historical `OplusFwkResOverlay.apk` (`oplus`, priority `100`, static) and `OplusSystemuiResOverlay.apk` (`com.android.systemui`, priority `100`, static; `quick_settings_tiles_default` = 36 entries, `quick_settings_tiles_light_os_default` = 21 entries, `qs_footer_date_search_width`). In ColorOS 17 (`ws3.5-overlays-config.md:55-59`), `com.android.systemui.oplus.res.overlay` (priority `100`, static) retains the same role (`qs_footer_date_search_width=120.0dp` and QS tile-list strings) and does **not** override any animation/blur/material booleans.
- **OSense:** Historical XML files (`sys_osense_feature_common_config.xml`, `sys_osense_appmng_decisionmaker_config.xml`, `sys_osense_memory_decisionmaker_config.xml`, `sys_osense_memory_config.xml`, `sys_osense_cpu_decisionmaker_config.xml`, `sys_osense_io_decisionmaker_config.xml`, `sys_preload_config.xml`, `sys_athena_lock_app_config.xml`, `raiseAdj_blacklist.xml`) continue into ColorOS 17 `OSense 3.00`, with `RMX3943` adding `sys_custom_osense_memory_config.xml` (10 custom blocks) and `sys_athena_hybrid_swap_config.xml`.

---

## 5. Formal Evidence Record

### `L-CLS-09` — Smooth-corner tier formula (`anim < 3 || upgrade_anim < 3`, `weight != 2.0`) persisted unchanged from ColorOS 15 `NewSoundRecorder.apk` to ColorOS 17 `oplus-framework.jar`
- **Evidence level:** `STRONG EVIDENCE` (spec §5.2 historical DEX offsets + Phase 03.2 `ws3.3-framework.md:126-156` smali)
- **Firmware identity:** `RMX3943_15.0.0.1011(EX01)` vs `RMX3943_17.0.0.110(EX01)`
- **Device identity:** `RMX3943` / `RE6092`
- **Package:** `com.coloros.soundrecorder` (C15) vs `oplus-framework.jar` (C17)
- **Configuration mechanism:** Static `<clinit>` caching of `persist.sys.oplus.anim_level`, `persist.sys.oplus.upgrade_anim_level`, `persist.sys.oplus.default_smooth_weight`
- **Original identifier:** `persist.sys.oplus.anim_level`, `persist.sys.oplus.upgrade_anim_level`, `persist.sys.oplus.default_smooth_weight`
- **Source artifact:** Spec §5.2 (`NewSoundRecorder.apk`), `phase-03-static-reverse-engineering/workstream-reports/ws3.3-framework.md:126-156`
- **Source class and method:** `RoundCornerUtil.isSmoothRoundRectOn()` (C15) / `OplusSmoothRoundedManager.<clinit>` (C17)
- **Source line or bytecode offset:** C15 `0x30fda0`; C17 `OplusSmoothRoundedManager.smali:39-99`
- **Minimal relevant excerpt:** `if-lt v0, v1, :cond_33; ... if-ge v0, v1, :cond_3d; ... cmpl-float v0, v0, v1 (#2.0f)`
- **Technical explanation:** The core smooth-corner gating predicate is remarkably stable across Android 15 → 17, even while COUI material lighting and `OplusWindowAnimationManager` corner-radius rules diverged independently.
- **Dependencies:** `DEFAULT_G1_WEIGHT` (`persist.sys.oplus.default_smooth_weight`).
- **Known limitations:** Raw C15 `RMX3943` dump is not stored in this repo; C15 values are cited from spec §5.2.
- **Contradictory evidence:** None.
- **Relevance to RMX3943:** Confirms `SMOOTH_ON` turns `true` at `anim_level=1` or `2` even on ColorOS 17.
- **Relevance to Blurnie:** Historical `AnimLevel` enum (`HIGN_END=1..ULTRA_LOW_END=4`) remains a reliable mental model for COUI/smooth-corner tiers, though NOT for `OplusPlatformLevelUtils`.
