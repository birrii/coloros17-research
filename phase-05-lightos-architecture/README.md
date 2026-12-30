# Phase 05.1 — ColorOS 17 LightOS Architecture & Capability Classification

> **Target Environment:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), Firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), Profile `GDPR_realme-Light`, SoC `MT6835` (Dimensity 6300, Mali-G57 MC2), Root: KernelSU-Next  
> **Phase Status:** Complete (read-only research synthesis — **no Blurnie implementation performed**, Spec §21)  
> **Session Date:** 2026-12-30

---

## Headline Finding

**LightOS on ColorOS 17 is a hybrid 5-plane distributed architecture — not a single global switch.** Device behavior emerges from independent layers combining build-time read-only properties (`ro.oplus.lightos`, `ro.oplus.gaussianlevel`), SKU-gated package exclusion (`/my_stock/etc/config/app_v2.xml` removing `com.oplus.blur` for `memory="4,6,8"`), runtime `AppFeatureProvider` SQLite rows (`/data/system/config_feature.db`), package-specific `OplusFeatureConfigManager` flags (`oplus.software.windowanimaiton.light`), static `<clinit>` caches, and writable properties (`persist.sys.oplus.anim_level`) with **inverted numeric scales** across subsystems.

Forcing `persist.sys.oplus.anim_level=1` on `RMX3943` produces **mixed-mode visual defects** (`C1`–`C6`) — not because of GPU starvation, but because some layers switch to A+ flagship behavior (transparent material fills, `ta.gdx` springs, SF blur requests, smooth corners) while orthogonal light-tier locks keep `BlurService` absent, `gauss_blur_disabled=true`, `ro.oplus.gaussianlevel=1`, `texture_effect.Enable` undeclared, activity transitions pinned to `_low`, and window corners forced to `0.0f`.

---

## Quantitative Snapshot (`database/lightos.db` & `dependencies/graph.json`)

| Metric | Count | Scope / Note |
|---|---|---|
| **Identifiers (`lightos.db:identifiers`)** | **376** | Normalized across Phase 02–04 DBs and catalogs |
| **Mandatory Spec Identifiers (Groups A–F)** | **69 unique** | Narrative audit in `identifiers/` (2 overlaps: `ro.oplus.animationlevel`, `ro.oplus.gaussianlevel`) |
| **Consumer Rows (`lightos.db:consumers`)** | **63** | `41` `property_consumers` + `22` `feature_consumers` |
| **Conditions (`lightos.db:conditions`)** | **41** | Static findings backing branch conditions |
| **Dependency Graph Nodes (`graph.json`)** | **136** | Across 16 Spec §11 node types |
| **Dependency Graph Edges (`dependencies`)** | **109** | `102` `VERIFIED` / `STATICALLY VERIFIED` + `7` `INFERRED` / `STRONG EVIDENCE` / `HYPOTHESIS` |
| **Evidence Records (`lightos.db:evidence`)** | **94** | `41` static + `7` runtime findings + `8` runtime evidence + `10` hypothesis checks + `28` `tier_semantics` |
| **Cross-Subsystem Conflicts (`conflicts`)** | **6** | `C1`–`C6` in `dependencies/conflicts.md` |
| **Animation Truth Table (`animation/truth-table.md`)** | **43 × 8 = 344 cells** | `16` SystemUI/Plugin, `9` Launcher, `18` Framework/WM/NMS; `21` boundary cells `UNKNOWN` |
| **Group F Suspected-Obsolete Verdicts** | **8 / 8** | `Declaration without identified consumer.` |

> **Key Discrepancy Flagged:** Phase 02/03 `prop.txt` records `ro.oplus.memory.size=8` (8 GB), whereas Phase 04 `F-4.01` prose states `"6 GB class"`. Both match `memory="4,6,8"`; re-checking `/proc/meminfo` and `ro.oplus.memory.size` on device is tracked for Phase 05.2.  
> **Exact OEM Spellings Preserved:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## Directory Map

- **Meta & Index**
  - [research-log.md](research-log.md) — Chronological execution log, workstreams, and verification steps.
  - [methodology.md](methodology.md) — Bottom-up principles, Spec §18 evidence levels, §14 taxonomy, read-only compliance.
  - [sources.md](sources.md) — Internal repo baseline, historical/comparative firmware lineage, carried-forward public references.
  - [findings-index.md](findings-index.md) — Cross-referenced index of `L-CLS-*`, `F-3.*`, `F-4.*`, conflicts `C1`–`C6`, and key symbols.
- **Classification (`classification/`)**
  - [lightos-overview.md](classification/lightos-overview.md) · [device-profile.md](classification/device-profile.md) · [classification-sources.md](classification/classification-sources.md) · [hardware-classification.md](classification/hardware-classification.md) · [performance-tiers.md](classification/performance-tiers.md)
- **Identifiers (`identifiers/`)**
  - [properties.md](identifiers/properties.md) · [app-features.md](identifiers/app-features.md) · [framework-features.md](identifiers/framework-features.md) · [settings.md](identifiers/settings.md) · [resources.md](identifiers/resources.md) · [unknown-identifiers.md](identifiers/unknown-identifiers.md) · [obsolete-identifiers.md](identifiers/obsolete-identifiers.md)
- **Lifecycle (`lifecycle/`)**
  - [initialization.md](lifecycle/initialization.md) · [caching.md](lifecycle/caching.md) · [precedence.md](lifecycle/precedence.md) · [runtime-refresh.md](lifecycle/runtime-refresh.md)
- **Consumers (`consumers/`)**
  - [framework.md](consumers/framework.md) · [system-server.md](consumers/system-server.md) · [launcher.md](consumers/launcher.md) · [systemui.md](consumers/systemui.md) · [coui.md](consumers/coui.md) · [rendering.md](consumers/rendering.md) · [performance.md](consumers/performance.md)
- **Animation & Mixed-Mode (`animation/`)**
  - [animation-levels.md](animation/animation-levels.md) · [truth-table.md](animation/truth-table.md) · [spring-selection.md](animation/spring-selection.md) · [corner-geometry.md](animation/corner-geometry.md) · [mixed-mode-analysis.md](animation/mixed-mode-analysis.md)
- **Dependencies & Graphs (`dependencies/`)**
  - [graph.json](dependencies/graph.json) · [verified-edges.jsonl](dependencies/verified-edges.jsonl) · [inferred-edges.jsonl](dependencies/inferred-edges.jsonl) · [conflicts.md](dependencies/conflicts.md) · [dependency-map.md](dependencies/dependency-map.md) (10 focused Mermaid diagrams)
- **Database & Reproducible Builder (`database/`, `scripts/`)**
  - [scripts/build_lightos_db_and_graph.py](scripts/build_lightos_db_and_graph.py) · [database/lightos.db](database/lightos.db) · `identifiers.jsonl` · `consumers.jsonl` · `conditions.jsonl` · `dependencies.jsonl` · `evidence.jsonl`
- **Comparisons (`comparisons/`)**
  - [light-vs-full.md](comparisons/light-vs-full.md) · [cross-version.md](comparisons/cross-version.md) · [cross-device.md](comparisons/cross-device.md)
- **Future Blurnie Architecture (`blurnie/`)**
  - [architectural-implications.md](blurnie/architectural-implications.md) · [capability-model.md](blurnie/capability-model.md) · [dependency-requirements.md](blurnie/dependency-requirements.md) · [optimizations-to-preserve.md](blurnie/optimizations-to-preserve.md) · [hybrid-profile-feasibility.md](blurnie/hybrid-profile-feasibility.md)
- **Reports (`reports/`)**
  - [executive-summary.md](reports/executive-summary.md) *(includes all 22 Spec §22 Completion Criteria answers)*
  - [root-cause-analysis.md](reports/root-cause-analysis.md)
  - [coverage-report.md](reports/coverage-report.md)
  - [unresolved-questions.md](reports/unresolved-questions.md)
  - [phase-05-2-proposal.md](reports/phase-05-2-proposal.md)
