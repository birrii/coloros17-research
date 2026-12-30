# Target Device Profile & SKU Policy Audit (`RMX3943`)

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification
> **Evidence Basis:** `phase-02-configuration-discovery/database/coloros17.db`, `phase-03-static-reverse-engineering/research.db`, `phase-03-static-reverse-engineering/catalogues/config-symbols.json`, `phase-04-runtime/findings.md` & `evidence-log.md`, and `phase-02-configuration-discovery/source-acquisition/external_dumps/`.

---

## 1. Target Device Identity Verification

| Spec §2 Field | Expected | Repo-Verified Value | Source Artifact | Evidence Level |
|---|---|---|---|---|
| Commercial Model | realme 14x 5G | `realme 14x 5G` | `research.db:firmware_builds` | `VERIFIED` |
| Model Code | `RMX3943` | `RMX3943` | `research.db:firmware_builds` | `VERIFIED` |
| Region | EU / EEA | `EUEX` / `EUEX_all` (`ro.vendor.oplus.regionmark`, `ro.oplus.image.my_region.type`) | `research.db:occurrences` | `VERIFIED` |
| Device Codename | `RE6092` | `RE6092` (`ro.product.vendor.device`) | `research.db:occurrences` | `VERIFIED` |
| Software Project ID | — | `24723` (`ro.separate.soft`) | `research.db:occurrences` | `VERIFIED` |
| SoC | MediaTek Dimensity 6300 | MediaTek Dimensity 6300 (`ro.soc.model=MT6835`) | `research.db:occurrences`, `device-restrictions.md:11` | `VERIFIED` |
| GPU | — | Arm Mali-G57 MC2 (2 Valhall cores) | `device-restrictions.md:12` | `STRONG EVIDENCE` |
| Firmware | `RMX3943_17.0.0.110(EX01)` | `RMX3943_17.0.0.110(EX01) / RMX3943_11.H.10_3100_202612011407` | `research.db:firmware_builds` | `VERIFIED` |
| OS / ROM Version | ColorOS 17 | `V17.0.0` (`ro.build.version.oplusrom`) | `research.db:occurrences` | `VERIFIED` |
| Android Version / API | Android 17 / API 37 | `ro.build.version.sdk=37`, `ro.build.version.oplus.api=40`, `sub_api=23` | `research.db:occurrences` | `VERIFIED` |
| Reported Device Profile | `GDPR_realme-Light` | `GDPR_realme-Light` (`ro.oplus.image.my_stock.type`) | `research.db:occurrences` | `VERIFIED` |
| Product Series | — | `C_series` (`ro.oplus.product.series`) | `research.db:occurrences` | `VERIFIED` |
| Display | — | `6.67"` IPS LCD, `720×1604` (`ro.oplus.display.screenSizeInches.primary=6.67`) | `research.db:occurrences`, `device-restrictions.md:14` | `VERIFIED` |
| Root Environment | KernelSU-Next | `uid=0(root) context=u:r:ksu:s0` | `phase-04-runtime/evidence-log.md:20` | `VERIFIED` |
| Logical Partitions | — | `base,my_product,my_heytap,my_stock,my_region,my_carrier,my_bigball,my_manifest` (`ro.oplus.components.list`) | `research.db:occurrences` | `VERIFIED` |

### Discrepancy Found: Physical RAM Class (`8 GB` vs `6 GB`)

- **Phase 02 / Phase 03 (`findings-index.md:21`, `research.db:occurrences`, `device-restrictions.md:13`):** Record `ro.oplus.memory.size=8` and `ro.oplus.4gb_device=false` (8 GB physical RAM).
- **Phase 04 (`phase-04-runtime/findings.md:28`):** States *"This device (RMX3943, 6 GB class) falls inside that set"* referring to `memory="4,6,8"`.
- **Impact:** Both `6` and `8` match `memory="4,6,8"`, so the `com.oplus.blur` disable rule applies under either value. However, the discrepancy between `ro.oplus.memory.size=8` (from `prop.txt`) and "6 GB class" (prose in `F-4.01`) is **unresolved** in the repository because Phase 04 `evidence-log.md` does not record `/proc/meminfo` or `getprop ro.oplus.memory.size`. **Action for future runtime check:** capture `MemTotal` and `ro.oplus.memory.size` together.

---

## 2. Critical Audit of `/my_stock/etc/config/app_v2.xml`

### 2.1 Verified Declaration on `RMX3943`

From `phase-04-runtime/findings.md:13-24` (`F-4.01`) and `phase-04-runtime/evidence-log.md:115-116` (`S1i`):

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

> **Repository Limitation:** Only the trimmed excerpt above is in this repo; the complete 31-line `RMX3943` `app_v2.xml` file is **not** checked into the repository.

### 2.2 Other Disabled / Deleted Packages on `RMX3943` (from `F-4.01`)

| Package | Tag / Attribute Recorded | Note |
|---|---|---|
| `com.oplus.blur` | `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` | Offscreen blur engine (`BlurService.apk`) |
| `com.oplus.beaconlink` | `<disable pkg="com.oplus.beaconlink" priority="10" memory="4"/>` | Disabled on 4 GB tier only |
| `com.heytap.wallet` | `<del_disable pkg="com.heytap.wallet" priority="10" name="GlobalWallet.apk"/>` | Delete/disable with explicit APK filename |
| `com.oplus.aipaint` | `<disable>` (attrs not fully quoted in `F-4.01`) | AI paint |
| `com.oplus.aiwidgets` | `<disable>` | AI widgets |
| `com.oplus.leftscreen` | `<disable>` | Shelf / Assist left-screen |
| `com.oplus.nearcomm`, `com.oplus.dfs`, `com.oplus.qualityprotect` | `<disable>` | OPlus background/connectivity/diagnostic services |
| `com.oplus.rsmcsatellite`, `com.oplus.ttsatellite` | `<disable>` | Satellite messaging |
| `com.taboola.scoop`, `ru.yandex.androidkeyboard` | `<disable>` | Preload / third-party apps |
| `com.android.contacts`, `com.android.incallui`, `com.android.mms` | `<disable>` | AOSP apps replaced by OPlus variants |

### 2.3 Audit of `app_v2.xml` Schema & Parser Questions (Spec §4.1)

| Question | Status | Evidence / Explanation |
|---|---|---|
| Distinction between `enable`, `disable`, `del_disable` | `STRONG EVIDENCE` (XML usage) / `UNKNOWN` (parser code) | Across `external_dumps/*/my_stock/etc/config/app_v2.xml`: `<disable pkg="..." priority="N"/>` suppresses package installation; `<del_disable pkg="..." priority="N" name="Foo.apk"/>` names the specific APK file (`GlobalWallet.apk`, `Fineasy.apk`, `RMCommEXP.apk`, `RMStoreExp.apk`, `INOnePlusStore.apk`) to remove/suppress; `<enable pkg="..." priority="N"/>` explicitly re-enables a package (e.g., `CPH2767` has both `<disable pkg="com.google.android.euicc" priority="10"/>` and `<enable pkg="com.google.android.euicc" priority="6"/>`). |
| How `priority` is resolved | `INFERRED` / `UNKNOWN` | `CPH2767` pairs `disable` (`priority="10"`) with `enable` (`priority="6"`), suggesting either lower numeric value overrides higher OR `enable` at priority `6` overrides `disable` at priority `10` (or vice versa — **cannot be proven without parser bytecode**). |
| How `memory` attribute is interpreted | `STRONG EVIDENCE` | Comma-separated integer GB classes (`memory="4"`, `memory="4,6,8"`). `RMX3943` matches `4,6,8` whether classified as 6 GB or 8 GB. Exact bucket rounding (e.g., `MemTotal` vs `ro.oplus.memory.size`) is `UNKNOWN` (parser not in repo). |
| Does RAM expansion (`nandswap`) affect classification? | `UNKNOWN` | `RMX3943` has `persist.sys.oplus.nandswap=true` (`cfg=4,6,10`, `swapsize=10`), giving 10 GB NAND swap. Whether the `app_v2.xml` parser ignores swap and reads physical RAM only cannot be verified without the parser bytecode in `services.jar`/`oplus-services.jar`. |
| Timing (boot vs post-init re-evaluation) | `STRONG EVIDENCE` | `com.oplus.blur` is absent from `pm list packages -u`, consistent with evaluation during package scan / initial boot. Whether the parser re-runs on OTA or post-init is `UNKNOWN`. |
| Additional regional / hardware rules | `STRONG EVIDENCE` | `my_stock/etc/config/app_v2.xml` varies dramatically across `RMX3943` (`GDPR_realme-Light`), `oplus_ossi_dump` (`export_realme-Light`), `CPH2767` (`export_OnePlus`), and `PMX110` (`domestic_OPPO`). Only `RMX3943` contains `com.oplus.blur`. |

---

## 3. Critical Review of Phase 04 `F-4.01`, `F-4.04`, and `F-4.05`

Spec §4.1 specifically cautions us to separate five distinct states and not overstate what a `SecurityException` proves.

### 3.1 Five-State Distinction for `com.oplus.blur` on `RMX3943`

| State Dimension | Observed Status | Evidence | Level |
|---|---|---|---|
| **1. Filesystem presence** | **Present** — `/system_ext/priv-app/BlurService/BlurService.apk` (1,221,953 bytes + `oat/`), SELinux label `u:object_r:system_file:s0` | `evidence-log.md:100-101,118` (`S1f/S1g/S1i`) | `VERIFIED` |
| **2. Package registration (PMS)** | **Absent** — `pm path com.oplus.blur` empty; `dumpsys package com.oplus.blur` → `Unable to find package`; `pm list packages [-u]` empty (while 119 other `/system_ext` packages are installed) | `evidence-log.md:97-102` (`S1f/S1g`) | `VERIFIED` |
| **3. Installation (manual test)** | **Succeeded into `/data/app`** — `pm install -r` returned `Success`, path `/data/app/~~.../base.apk`, `uid=10382`, `seinfo=platform:targetSdkVersion=37`, `versionCode=170000007` (later reverted) | `evidence-log.md:136-141` (`S1k`) | `VERIFIED` |
| **4. Component `exported` state** | **APK manifest:** `exported=true` (`singleUser=true`, `directBootAware=true`)<br>**After `/data/app` install:** `pm query-services -a com.oplus.BlurService` reports **`exported=false`** | `evidence-log.md:126,138-139` (`S1j`, `S1k`) | `VERIFIED` (observed state) / `UNKNOWN` (exact PMS code forcing rewrite) |
| **5. Permission model** | Service requires `oplus.permission.OPLUS_COMPONENT_SAFE`; APK requests `android.permission.READ_FRAME_BUFFER` (`signature|privileged`), `oplus.permission.OPLUS_COMPONENT_SAFE`, `com.oplus.permission.safe.{PROTECT,POWER,APP_MANAGER}`, `INTERACT_ACROSS_USERS_FULL` | `findings.md:167-170` (`F-4.05`) | `VERIFIED` (manifest) |

### 3.2 Methodological Audit of `F-4.04`

- Phase 04 `F-4.04` concludes: *"a data-app copy of the service is forced `exported=false` by the platform/OEM policy... There is no flag, appop or `pm` command that can promote a data-app service to exported."*
- **What IS verified:** Phase 04 did **not** rely solely on `SecurityException`; step `S1k` independently checked `pm query-services -a com.oplus.BlurService` and observed `exported=false` even though the APK manifest has `exported=true` and `seinfo=platform:targetSdkVersion=37`.
- **What is NOT yet statically verified (nuance required by spec §4.1):**
  1. The specific `PackageManagerService` or OPlus class/method responsible for rewriting `exported=true` → `exported=false` is **not** cited anywhere in the repository (`UNKNOWN` mechanism).
  2. Package location (`/data/app` vs `/system_ext/priv-app`) alone does **not** prove the entire permission model: `BlurService` also declares `singleUser=true`, `directBootAware=true`, and requests `READ_FRAME_BUFFER` (`signature|privileged`), which requires privileged allowlisting or priv-app placement independent of `exported`.
  3. Because this phase is observational only, we do **not** investigate bypassing `exported=false` or `OPLUS_COMPONENT_SAFE`.

---

## 4. Formal Evidence Records

### `L-CLS-04` — `RMX3943` `BlurService.apk` is intact on `/system_ext/priv-app` yet unregistered in PMS
- **Evidence level:** `VERIFIED`
- **Firmware identity:** `RMX3943_17.0.0.110(EX01)`
- **Device identity:** `RMX3943` / `RE6092`
- **Package:** `com.oplus.blur` (`versionCode=170000007`, `versionName=17.0.7`, `minSdk=33`, `targetSdk=37`, `AppCode=140101`)
- **Configuration mechanism:** Package-scan exclusion via `/my_stock/etc/config/app_v2.xml`
- **Original identifier:** `/system_ext/priv-app/BlurService/BlurService.apk`
- **Source artifact:** `phase-04-runtime/findings.md:157-175` (`F-4.05`), `phase-04-runtime/evidence-log.md:97-131`
- **Source class and method:** `com.oplus.blur.BlurService` (service component, action `com.oplus.BlurService`)
- **Source line or bytecode offset:** Manifest AXML (`S1j`); APK signature v2/v3 present, no v1 (`META-INF/MANIFEST.MF` absent)
- **Minimal relevant excerpt:** `BlurService.apk 1221953 bytes + oat/` | `dumpsys package com.oplus.blur -> Unable to find package: com.oplus.blur`
- **Technical explanation:** Filesystem presence does not guarantee PMS registration when `app_v2.xml` excludes the package for the device's RAM class.
- **Dependencies:** `app_v2.xml`, `OPLUS_COMPONENT_SAFE`, `READ_FRAME_BUFFER`.
- **Known limitations:** Exact parser bytecode and privapp-permission allowlist XML for `com.oplus.blur` are not checked into this repo.
- **Contradictory evidence:** None (and `RMX3943` RAM label `6 GB` vs `8 GB` discrepancy noted in §1).
- **Relevance to RMX3943:** Directly proves why SystemUI `ServiceConnector` fails with `not found` when `gauss_blur_disabled` is removed.
- **Relevance to Blurnie:** Blurnie must classify `com.oplus.blur` availability as `UNSUPPORTED` / `NOT_INSTALLED` on stock `RMX3943` rather than assuming every `/system_ext/priv-app` APK is active.
