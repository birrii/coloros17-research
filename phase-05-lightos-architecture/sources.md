# Sources Catalog — Phase 05.1

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification  
> **Session Date:** 2026-12-30  
> **Policy:** Only directly inspected repository artifacts, databases, and public references carried forward from Phases 01–04 are recorded. No fabricated URLs or uninspected line numbers.

---

## 1. Internal Repository Evidence (Primary Baseline)

| Source Path | Phase | Type | Key Content Used in Phase 05.1 |
|---|---|---|---|
| `README.md` | 01–04 | Index | Workspace map, evidence definitions, target environment summary |
| `findings-index.md` | 01–04 | Index | Cross-referenced properties, settings, classes, paths, Phase 03.2 & 04 tables |
| `sources.md` | 01 | Catalog | Primary open-source repos, official AOSP/OPPO/realme/KernelSU URLs |
| `phase-02-configuration-discovery/database/coloros17.db` | 02 | SQLite DB | Configuration entities across `RMX3943`, `PMX110`, `CPH2767`, `oplus_ossi_dump` |
| `phase-02-configuration-discovery/reports/executive-summary.md` | 02 | Report | `my_extension` correction, `RMX3943` vs `PMX110` summary, discovery totals |
| `phase-02-configuration-discovery/external_dumps/{PMX110,CPH2767,oplus_ossi_dump}` | 02 | Config dumps | Comparative flagship (`domestic_OPPO`), OxygenOS 16, and ColorOS 15 config trees |
| `phase-03-static-reverse-engineering/research.db` | 03.2 | SQLite DB | `static_findings` (41), `property_consumers` (41), `feature_consumers` (22), `tier_semantics` (112), `hypothesis_checks` (10) |
| `phase-03-static-reverse-engineering/evidence.jsonl` | 03.2 | JSONL | 69 structured static finding and tier records with SHA-256 provenance |
| `phase-03-static-reverse-engineering/root-cause-report.md` | 03.2 | Report | Static root-cause synthesis for `persist.sys.oplus.anim_level=1` mixed-mode behavior |
| `phase-03-static-reverse-engineering/animation-tier-matrix.md` | 03.2 | Matrix | 27-component × 4-tier semantics generated from `research.db` |
| `phase-03-static-reverse-engineering/property-consumers.md` | 03.2 | Table | Property read/write sites and inert properties |
| `phase-03-static-reverse-engineering/feature-gate-precedence.md` | 03.2 | Table | Feature resolution rules, defaults, caching, and decoy gates |
| `phase-03-static-reverse-engineering/dependency-graph.md` | 03.2 | Graph | Input → gate → observable behavior graph and 6 contradictions (C1–C6) |
| `phase-03-static-reverse-engineering/hypothesis-verification.md` | 03.2 | Report | Verdicts on the 10 Phase 03.2 hypotheses |
| `phase-03-static-reverse-engineering/catalogues/{overlays.md,overlays.json,config-symbols.json}` | 03.2 | Catalogs | 60 RRO overlays (22 OPlus-enabled statically) and config symbol declarations |
| `phase-03-static-reverse-engineering/workstream-reports/ws3.1..ws3.6` | 03.2 | Ledgers | Per-subsystem static ledgers and WS 3.6 backtracking log (R1–R7) |
| `phase-04-runtime/README.md` | 04 | Report | Live environment snapshot, headline `com.oplus.blur` result, safety model |
| `phase-04-runtime/findings.md` | 04 | Report | Runtime-verified findings `F-4.01` through `F-4.07` |
| `phase-04-runtime/evidence-log.md` | 04 | Lab log | Chronological device command outputs and observations |
| `phase-04-runtime/experiment-plan.md` | 04 | Plan | Staged plan 0 → 5, Decision Gates A–C, unavoidable conflicts |

---

## 2. Historical & Comparative Firmware Context (Spec §5)

| Target / Sample | Firmware / Profile | Notes & Limitations |
|---|---|---|
| `RMX3943` (target) | `RMX3943_17.0.0.110(EX01)` / `GDPR_realme-Light` / Android 17 (API 37) | Primary target. Raw APKs/binaries are **not** checked into git; evidence comes from Phase 02–04 artifacts above. |
| `RMX3943` (historical) | `RMX3943_15.0.0.1011(EX01)` / Android 15 (API 35) / `my_stock` SHA-256 `9b689a58...36e1f7` | Comparative reference cited in Spec §5.1–5.4 (`NewSoundRecorder.apk`, `AnimLevel` enum `HIGN_END=1`, `OplusFwkResOverlay.apk`, `OplusSystemuiResOverlay.apk`, OSense XMLs). |
| `PMW110` / `PMX110` (flagship) | OPPO Find X10 / Find X10 Pro Max / `domestic_OPPO` | Byte-identical `my_stock/etc` trees — treated as **one** configuration lineage (Spec §5.5). |
| `RMX3951` (comparison) | `export_realme-Light` / `ro.oplus.lightos=true` / `ro.oplus.os_type=light_low` | Shows coexistence of LightOS profile with `adaptive_smooth_animation` (Spec §5.6). Exact retail OS revision unresolved. |

---

## 3. Public Open-Source & Official References (Carried Forward from Phase 01 `sources.md`)

*(External repositories are treated as community leads showing what authors attempted — **not** proof of OEM implementation on `RMX3943` per Spec §5.7.)*

| Reference | URL | Relevance |
|---|---|---|
| **ONextBox** | https://github.com/MiToverG422/ONextBox | ColorOS 17 AGSL `DrawableShader`, `OplusRenderEffect`, `LayerBlurDrawable`, `com.oplus.athena` |
| **c17-statusbar** | https://github.com/SANWU5/c17-statusbar | ColorOS 17 SystemUI status bar, QS, Fluid Cloud, lockscreen |
| **ColorOS-Enhance** | https://github.com/Howard-Tse/ColorOS-Enhance | ColorOS 16/17 Fluid Cloud, Control Center, Dock/Desktop hooks |
| **ThemeEnhancer** | https://github.com/astella-ryo1/ThemeEnhancer | `BlurDrawable`, `VariUIEngine`, `UxDesign` |
| **What-Color-OS** | https://github.com/AYwlilwYA/What-Color-OS | Liquid Glass AGSL, `libdisplayppex.so`, `CustomRectFSpringAnim` |
| **Oxygen-Customizer** | https://github.com/DHD2280/Oxygen-Customizer | OOS/ColorOS 17 Xposed & KernelSU 3.0+ meta-module docs |
| **TrueColorOS** | https://github.com/thedeadunknown/TrueColorOS | `persist.sys.oplus.anim_level`, `system_material_*`, `debug.systemui.gaussblur_level` |
| **NukeColoros** | https://github.com/Aashu731/NukeColoros | `debug.systemui.anim_level`, `system_material_blur_enable` |
| **Matte** | https://github.com/nathanrodrigues2111/matte | `ScrimUtil.DEBUG_LEVEL` (`debug.systemui.gaussblur_level` -1..5) |
| **AnimLevel** | https://github.com/Unknown06901/AnimLevel | Shizuku/Root setter for `persist.sys.oplus.anim_level` |
| **Bye-Blur** | https://github.com/LeanxModulostk/Bye-Blur | Magisk/KSU blur-disabling reference |
| **ColorFeatureEnhance** | https://github.com/Itosang/ColorFeatureEnhance | XML feature bind-mount editor |
| **BlurEnabler_KernalSU_Module** | https://github.com/BrittoDevForge/BlurEnabler_KernalSU_Module | Historical realme UI 6.0 `gauss_blur_disabled` removal lead |
| **Android Developers / AOSP** | https://developer.android.com/ · https://android.googlesource.com/ | Android 17 (API 37) & QPR2 compositor background blur changes, `RenderEngine` (`GaneshVk`/`GraphiteVk`) |
| **KernelSU Docs** | https://kernelsu.org/ | Meta-module mounting architecture |
| **ColorOS / OPPO / realme Official** | https://www.coloros.com/ · https://www.oppo.com/ · https://www.realme.com/ | Official terminology & policy context |
