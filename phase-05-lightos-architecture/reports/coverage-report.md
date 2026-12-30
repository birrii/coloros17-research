# Coverage Report — Phase 05.1

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification  
> **Purpose:** Reconcile every quantitative count across `database/lightos.db`, `dependencies/graph.json`, and all workstream documents, and audit Spec §17 / §22 completeness.

---

## 1. Database & Graph Counts (`database/lightos.db` & `dependencies/graph.json`)

Generated reproducibly by [../scripts/build_lightos_db_and_graph.py](../scripts/build_lightos_db_and_graph.py) (`PRAGMA integrity_check: ok`):

| Table / Export | Exact Count | Notes |
|---|---|---|
| `identifiers` (`identifiers.jsonl`) | **376** | Normalized across Phase 02–04 DBs and catalogs |
| `consumers` (`consumers.jsonl`) | **63** | `41` `property_consumers` + `22` `feature_consumers` |
| `conditions` (`conditions.jsonl`) | **41** | Mapped from `research.db:static_findings` |
| `dependencies` (`dependencies.jsonl`) | **109** | `102` verified + `7` inferred |
| `verified_edges` (`verified-edges.jsonl`) | **102** | `VERIFIED` / `STATICALLY VERIFIED` edges only |
| `inferred_edges` (`inferred-edges.jsonl`) | **7** | `STRONG EVIDENCE` / `INFERRED` / `HYPOTHESIS` edges |
| `evidence` (`evidence.jsonl`) | **94** | `41` static + `7` runtime findings + `8` runtime evidence + `10` hypothesis checks + `28` `tier_semantics` jsonl entries |
| `conflicts` (`dependencies/conflicts.md`) | **6** | `C1`–`C6` |
| Graph nodes (`graph.json`) | **136** | Across **16** Spec §11 node types |
| Graph edge types (`graph.json`) | **15** | `CACHES`, `CONFLICTS_WITH`, `CONSUMES`, `DECLARES`, `DEPENDS_ON`, `DISABLES`, `ENABLES`, `FALLBACK_TO`, `INFLUENCES`, `OVERRIDES`, `PROVIDES`, `READS`, `REQUIRES`, `SELECTS`, `WRITES` |
| Mermaid diagrams (`dependency-map.md`) | **10** | 10 focused diagrams per Spec §11 |

---

## 2. Workstream Narrative Coverage vs. Database Counts

*(Distinguishing normalized DB row counts from narrative per-file breakdowns prevents naive double-counting.)*

| Workstream | Files Owned | Narrative Coverage | `UNKNOWN` / Gaps Explicitly Marked |
|---|---|---|---|
| **`classification`** | 8 (`classification/*`, `comparisons/*`) | `L-CLS-01`..`L-CLS-10`; 5-profile comparison (`RMX3943`, `PMX110`/`PMW110` 1 lineage, `CPH2767`, `oplus_ossi_dump`, `RMX3951`); `app_v2.xml` SKU audit | `ro.oplus.lightos.ams` (0 repo hits), `app_v2.xml` Java parser, PM `exported=false` rewrite class, `ro.oplus.memory.size=8` vs Phase 04 `"6 GB class"` discrepancy |
| **`identifiers`** | 11 (`identifiers/*`, `lifecycle/*`) | **69 unique mandatory spec identifiers** (Groups A–F; 2 overlaps: `ro.oplus.animationlevel` A/B, `ro.oplus.gaussianlevel` A/C) + 44+ keyword-discovered; **8/8 Group F** verdicts; 10-stage init timeline; 14 precedence rules (A–N) | `20` mandatory identifiers with absent/unknown RMX3943 consumer + `3` orphan `sys.oplus.*` blur props + `17+` per-app `light_os` AppFeatures |
| **`consumers`** | 7 (`consumers/*`) | `framework` (`12` verified), `system-server` (`12`: `11` verified + `app_v2.xml` parser `UNKNOWN`), `launcher` (`11` verified), `systemui` (`16`: `15` verified + `isMaterialBlurJumpSupported` `UNKNOWN`), `coui` (`7` groups), `rendering` (`4` paths), `performance` (`7` subsystems) | `BlurUtils.isMaterialBlurJumpSupported`, `LayerBlurDrawable`/`RenderEffectDrawable` in Launcher, AOSP QPR2 diff, `athena.boot.optimize.delay.ms` OS 17 status, active RenderEngine backend |
| **`animation`** | 5 (`animation/*`) | **43 distinct consumers × 8 states = 344 truth-table cells** (`16` SystemUI/Plugin, `9` Launcher, `18` Framework/WM/NMS; `10` tier-independent); `9` corner authorities; `7` mixed-mode scenarios (`M1`–`M7`) | `21` boundary cells marked `UNKNOWN` (`SpringOverScroller`, `ShellContinuousTransitionUtils`, `VolumeMaterialCapability(0)`, `Capsule util b(<0)`, `OverviewState`, `Interpolators`, `SpringScrollHelper`) |
| **`data-graph`** | 12 (`scripts/`, `database/*`, `dependencies/*`) | `lightos.db`, 7 `.jsonl`, `graph.json`, `conflicts.md` (`C1`–`C6`), `dependency-map.md` (10 Mermaid diagrams) | `7` inferred edges separated from `102` verified edges |
| **`blurnie-reports`** | 15 (`blurnie/*`, `reports/*`, top-level meta) | Revised Layer 0–5 + orthogonal performance plane, 5-status × 9-dimension capability model, dependency matrix & invariants, optimizations to preserve, Tier H0–H3 feasibility, all 22 §22 answers | `UQ-01`..`UQ-18` consolidated in [unresolved-questions.md](unresolved-questions.md) |

**Total files created under `phase-05-lightos-architecture/`:** **58 files** (matching every required path in Spec §17, zero empty placeholders).

---

## 3. Spec §17 Directory Checklist

- [x] `README.md`, `research-log.md`, `methodology.md`, `sources.md`, `findings-index.md`
- [x] `classification/{lightos-overview,device-profile,classification-sources,hardware-classification,performance-tiers}.md`
- [x] `identifiers/{properties,app-features,framework-features,settings,resources,unknown-identifiers,obsolete-identifiers}.md`
- [x] `lifecycle/{initialization,caching,precedence,runtime-refresh}.md`
- [x] `consumers/{framework,system-server,launcher,systemui,coui,rendering,performance}.md`
- [x] `animation/{animation-levels,truth-table,spring-selection,corner-geometry,mixed-mode-analysis}.md`
- [x] `dependencies/{graph.json,verified-edges.jsonl,inferred-edges.jsonl,conflicts.md,dependency-map.md}`
- [x] `database/{lightos.db,identifiers.jsonl,consumers.jsonl,conditions.jsonl,dependencies.jsonl,evidence.jsonl}`
- [x] `comparisons/{light-vs-full,cross-version,cross-device}.md`
- [x] `blurnie/{architectural-implications,capability-model,dependency-requirements,optimizations-to-preserve,hybrid-profile-feasibility}.md`
- [x] `reports/{executive-summary,root-cause-analysis,coverage-report,unresolved-questions,phase-05-2-proposal}.md`
- [x] Reproducible builder script: `scripts/build_lightos_db_and_graph.py`

---

## 4. Spec §21 Compliance Audit

- Read-only against Phases 01–04 and `coloros17.db` / `research.db`: **PASS**
- No Blurnie implementation code created: **PASS**
- Exact OEM spellings preserved (`oplus.software.windowanimaiton.light`, `HIGN_END`): **PASS**
- No fabricated raw-APK line numbers or unverified counts: **PASS**
- No permission/security bypasses or thermal/power disabling proposed: **PASS**
