# Consumers — System Server (`services.jar` / `oplus-services.jar`)

> **Scope & Provenance:** Read-only Phase 05.1 synthesis of Phase 03 (`ws3.3-framework.md`, `ws3.6-reconciliation.md`, `research.db`) and Phase 04 (`findings.md`, `evidence-log.md`) evidence for `RMX3943_17.0.0.110(EX01)` (`RE6092`, ColorOS 17 / Android 17 / API 37, `GDPR_realme-Light`). Raw APKs/JARs are not checked into this repo.

## Summary Table

| # | Consumer Class & Method | Artifact | Gate / Identifier(s) | Caching | Effective State on RMX3943 | Section 14 Taxonomy | Evidence Level |
|---|---|---|---|---|---|---|---|
| 1 | `AdaptiveSmoothAnimUtils` | `oplus-services.jar` | `persist.sys.oplus.anim_level`, `oplus.software.adaptive_smooth_animation`, `persist.wm.debug.spring_slide_anim` | `<clinit>` (boot) | `LIGHT_OS_ANIM_LEVEL=true` at `3`/`4`, `false` at `1`/`2` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 2 | `OplusViewSeamlessTransition` (+ `OplusViewSeamlessRemoteManager`, `ViewSeamlessSpringConfigFactory`) | `oplus-services.jar` / `oplus-framework.jar` | `persist.sys.oplus.anim_level` | Dynamic (`Transition` & `Factory`) / Static (`RemoteManager`) | A+ blur+corners at `1`; A dim at `2`; B+ dim at `3`; disabled at `4` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 3 | `OplusWindowAnimationManager` | `oplus-services.jar` | `oplus.software.windowanimaiton.light` | Static feature read | `cornerRadius=0.0f`, light rotation anims, no rounded corners | `COSMETIC` | `VERIFIED` |
| 4 | `NotificationManagerService` (`IS_LOW_ANIM_LEVEL`, `prepareNotifyPostedLocked`) | `services.jar` | `persist.sys.oplus.anim_level`, `OplusUIFirstManager` | `<clinit>` | `true` at `3`/`4` (UX boost ON); `false` at `1`/`2` (**UX boost dropped**) | `PERFORMANCE` | `VERIFIED` |
| 5 | `DimmerExtImpl.shouldSkipDimAnimation()` | `oplus-services.jar` | `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` | Derived from boot `<clinit>` | Skips dim at `3`/`4`; renders dim at `1`/`2` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 6 | `ActivityOptionsExtImpl` | `oplus-framework.jar` | `persist.sys.oplus.anim_level` | `<clinit>` | `ENABLE_SHORTCUT_CONTINUOUS = (1 \|\| 2)` | `COSMETIC` | `VERIFIED` |
| 7 | `PackageManagerService` SKU disable list (`/my_stock/etc/config/app_v2.xml`) | `services.jar` / `oplus-services.jar` (parser `UNKNOWN`) | `<disable pkg="..." priority="..." memory="4,6,8"/>`, `<del_disable>` | Boot / package scan (`INFERRED`) | `com.oplus.blur` absent from PM despite APK in `/system_ext/priv-app` | `IMPLEMENTATION_DEPENDENT`, `PERFORMANCE`, `SECURITY_DEPENDENT` | `VERIFIED` (effect) / `UNKNOWN` (parser class) |
| 8 | `LiteOSAnimController.getLowResScaleFactor()` | `oplus-services.jar` | `AdaptiveSmoothAnimUtils.S_ANIMATION_LEVEL` | Derived from boot `<clinit>` | `0.8` at `3`, `0.9` at `4` | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 9 | `OplusOverScrollerRUSHelper` | `oplus-services.jar` | `persist.sys.oplus.anim_level` | `<clinit>` | `1`=Highest, `2`=High, `3\|\|4`=Low perf RUS params | `COSMETIC`, `PERFORMANCE` | `VERIFIED` |
| 10 | `ActivityRecordExtImpl` | `oplus-services.jar` | `oplus.software.windowanimaiton.light`, `ro.oplus.lightos` | Static / per-sync | `CONTAINER_SYNC_TIMEOUT_MS = 3500L` | `PERFORMANCE` | `VERIFIED` |
| 11 | `CrossDeviceService` | `oplus-services.jar` | `ro.oplus.ltw.ability_level` | `<clinit>` | Cross-device continuity only (`light`); **not** animation | `IMPLEMENTATION_DEPENDENT` | `VERIFIED` |
| 12 | `OplusTheiaScreenMonitor` / `TheiaManagerService` | `oplus-services.jar` | `ro.oplus.4gb_device` | Static | `false` on RMX3943 (6 GB class) | `PERFORMANCE` | `VERIFIED` |

---

## Detailed Consumer Records

### `L-CON-SS-01` — `AdaptiveSmoothAnimUtils`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-04`, `ws3.3-framework.md` §3.3)
- **Package / Artifact:** `oplus-services.jar` (`classes.dex`, SHA-256 `b22f50fa18ed...`)
- **Source Class / Method:** `com.android.server.wm.AdaptiveSmoothAnimUtils.<clinit>` (`:55-68`; smali `:87-270`)
- **Expressions (cached once at `system_server` boot):**
  - `S_ANIMATION_LEVEL = SystemProperties.getInt("persist.sys.oplus.anim_level", 0)`
  - `ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION = DEBUG_ADAPTIVE_SMOOTH_ANIM_PROP || hasFeature("oplus.software.adaptive_smooth_animation")` (`true` on RMX3943)
  - `LIGHT_OS_ANIM_LEVEL = ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION && (S_ANIMATION_LEVEL == 3 || S_ANIMATION_LEVEL == 4)`
  - `LIGHT_OS_ANIM_LEVEL_HIGH = ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION && S_ANIMATION_LEVEL == 3`
  - `LIGHT_OS_ANIM_LEVEL_LOW = ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION && S_ANIMATION_LEVEL == 4`
  - `HIGH_PERFORMANCE_ANIM_LEVEL = ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION && (S_ANIMATION_LEVEL == 1 || S_ANIMATION_LEVEL == 2)`
  - `ENABLE_SPRING_SLIDE_ANIM = getBoolean("persist.wm.debug.spring_slide_anim", true) && !LIGHT_OS_ANIM_LEVEL`
- **Downstream Consumers:** `LiteOSAnimController`, `LightOSFadeAnimController`, `DimmerExtImpl.shouldSkipDimAnimation()`, `OplusBlurViewUtils.isSupportBlur()`, `ContinuousTransitionUtils.SUPPORT_HIGH_ANIM_LEVEL_PREVIEW_BOOT`, `GlobalUniRenderRUSHelper`.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-SS-02` — `OplusViewSeamlessTransition` Stack
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-10`, `ws3.3-framework.md` §3.6)
- **Packages / Artifacts:** `oplus-services.jar` (`classes3.dex`) & `oplus-framework.jar` (`classes.dex`/`classes2.dex`)
- **Methods:**
  - `OplusViewSeamlessTransition.isFeatureEnable()` (smali `:314-327`): dynamically reads `persist.sys.oplus.anim_level` (default `-1`); returns `false` if `> 3` (only `4` disabled).
  - `OplusViewSeamlessRemoteManager` (`:89, 283-290`): caches `ANIM_LEVEL`; requires `<= 3`.
  - `ViewSeamlessSpringConfigFactory` (`:9-11, 98-111, 157-189`): dynamically reads `persist.sys.oplus.anim_level`:
    - `1` (`ANIM_LEVEL_A_PLUS`): `createAPlusEffectConfig` — enables blur (`!shouldDisableAPlusBlur()`), mirror scale min, blend color `{0.1098f, 0.1490f, 0.2039f, 0.3f}`, smooth corners (`weight=2.7f`, `type=1`), `backActivityDimEnabled=false`.
    - `2` (`ANIM_LEVEL_A`): `createAEffectConfig` — `backActivityDimEnabled=true` (`0.5f`), no A+ blur.
    - `3` (`ANIM_LEVEL_B_PLUS`): `createBPlusEffectConfig` — `backActivityDimEnabled=true` (`0.5f`), no A+ blur.
    - `4`: skipped altogether.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-SS-03` — `OplusWindowAnimationManager`
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-08`, `ws3.3-framework.md` §3.8)
- **Package / Artifact:** `oplus-services.jar`
- **Original Identifier:** `oplus.software.windowanimaiton.light` *(exact OEM spelling preserved)*
- **Declared In:** `my_product/etc/extension/com.oplus.oplus-feature.xml:39` (`true`)
- **Effects when `isLightOS == true`:**
  - `getWindowCornerRadius()` (`:362`) returns **`0.0f`**
  - `loadOplusStyleAnimation()` (`:535`) disables rounded corners (`!isLightOS`)
  - Rotation animations (`:648, 739-740`) switch to `getLightScreenRotationAnimations()` without rounded corners
  - Skips screen rotation back-color (`:758`) and `useOplusCustomScreenRotateAnimation()` returns `false` (`:896`)
- **Taxonomy:** `COSMETIC`
- **Relevance to RMX3943 / Blurnie:** Completely immune to `persist.sys.oplus.anim_level`. Changing `anim_level=1` turns on smooth app corners (`OplusSmoothRoundedManager.SMOOTH_ON`) while window corners stay `0.0f`.

### `L-CON-SS-04` — `NotificationManagerService.IS_LOW_ANIM_LEVEL` & `OplusUIFirstManager` UX Boost
- **Evidence Level:** `VERIFIED` (Phase 03 `F-3.3-05`, `ws3.3-framework.md` §3.4)
- **Package / Artifact:** `services.jar` (`classes.dex`, SHA-256 `0bb35032ddc5...`)
- **Source Class / Method:** `com.android.server.notification.NotificationManagerService.<clinit>` (`:450, 14428`; smali `:1995-2045`) & `prepareNotifyPostedLocked`
- **Condition:** `IS_LOW_ANIM_LEVEL = SystemProperties.getInt("persist.sys.oplus.anim_level", -1) >= 3`.
- **Counter-intuitive Performance Effect:** When `IS_LOW_ANIM_LEVEL == true` (levels `3` and `4`), `prepareNotifyPostedLocked` invokes `OplusUIFirstManager.getInstance().setBinderThreadUxFlag(-1, 1)` to boost SystemUI's binder thread on notification posts. At `anim_level = 1` or `2`, **`IS_LOW_ANIM_LEVEL` flips `false` and this UX scheduling boost is removed**.
- **Taxonomy:** `PERFORMANCE`

### `L-CON-SS-05` — `DimmerExtImpl.shouldSkipDimAnimation()`
- **Evidence Level:** `VERIFIED` (Phase 03 `ws3.3-framework.md` §3.3, `root-cause-report.md` §2.7)
- **Package / Artifact:** `oplus-services.jar`
- **Condition:** Reads `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL`. Skips dim animations over starting surfaces when `true` (`anim_level` `3`/`4`). At `1`/`2`, dim animations over starting surfaces resume.
- **Taxonomy:** `COSMETIC`, `PERFORMANCE`

### `L-CON-SS-06` — `ActivityOptionsExtImpl`
- **Evidence Level:** `VERIFIED` (Phase 03 `ws3.3-framework.md` §3.7)
- **Package / Artifact:** `oplus-framework.jar` (system_server & app caller boundary)
- **Source Class / Method:** `android.app.ActivityOptionsExtImpl.<clinit>` (smali `:86-107`)
- **Condition:** `ENABLE_SHORTCUT_CONTINUOUS = (S_ANIMATION_LEVEL == 1 || S_ANIMATION_LEVEL == 2)`.
- **Taxonomy:** `COSMETIC`

### `L-CON-SS-07` — PackageManager SKU Disable List (`/my_stock/etc/config/app_v2.xml`)
- **Evidence Level:** `VERIFIED` (file + PM state, Phase 04 `F-4.01`, `F-4.04`, `F-4.05`, `evidence-log.md` S1f–S1l); `UNKNOWN` (exact Java parser class name in `services.jar`/`oplus-services.jar` not extracted in repo)
- **Observed Rule:** `/my_stock/etc/config/app_v2.xml:20`: `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` (also disables `aipaint`, `aiwidgets`, `leftscreen`, `beaconlink` (`memory="4"`), `nearcomm`, `dfs`, `qualityprotect`, `rsmcsatellite`, `ttsatellite`; `<del_disable pkg="com.heytap.wallet" priority="10" name="GlobalWallet.apk"/>`).
- **Distinguishing Policy Layers (critical review of Phase 04 `F-4.04`):**
  1. **Filesystem presence:** `/system_ext/priv-app/BlurService/BlurService.apk` exists (1,221,953 B, `u:object_r:system_file:s0`).
  2. **PackageManager registration / installation:** `pm path com.oplus.blur` is empty; `dumpsys package com.oplus.blur` reports `Unable to find package`. Excluded on this 6 GB class SKU while 119 other `/system_ext` packages are installed.
  3. **Data-app test (`F-4.04`):** `pm install -r` into `/data/app` produced `exported=false` in `pm query-services` despite manifest `exported=true` and `seinfo=platform:targetSdkVersion=37`, throwing `SecurityException: Not allowed to bind to service`. *Note per Phase 05.1 spec §4.1:* this confirms non-priv-app binding fails under the observed platform policy, **but** the exact `PackageManager` code path rewriting `exported` or enforcing the permission model is **not** statically decompiled in this repo (`UNKNOWN` implementation detail).
- **Taxonomy:** `IMPLEMENTATION_DEPENDENT`, `PERFORMANCE`, `SECURITY_DEPENDENT`

## Unresolved Gaps
- Exact `services.jar` / `oplus-services.jar` class that parses `/my_stock/etc/config/app_v2.xml` (`memory`, `priority`, `enable`/`disable`/`del_disable`, RAM expansion handling) is **not** present in Phase 03 decompilation summaries.
- Exact mechanism causing `exported=false` on a platform-signed `/data/app` copy of `BlurService.apk` (`F-4.04`) requires static inspection of `PackageManagerService` / `ComponentResolver` in raw `services.jar`/`oplus-services.jar`.
- `ComponentResolver` and `ZygoteProcessExtImpl` both compare `ro.oplus.os_type` against literal `"light_base"` (`ws3.3-framework.md` §5.2), returning `false` on RMX3943 (`light_low`); their exact downstream branches are not detailed in Phase 03 summaries.
