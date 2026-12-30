# Research Methodology — Phase 05.1

> **Phase:** 05.1 — ColorOS 17 LightOS Architecture & Capability Classification  
> **Target Environment:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), Firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), Profile `GDPR_realme-Light`, SoC `MT6835` (Dimensity 6300, Mali-G57 MC2)  
> **Mode:** Strictly **read-only**, offline evidence synthesis and structured analysis (Spec §21).

---

## 1. Research Principles

1. **Bottom-up investigation (Spec §1):** Start from the lowest identifiable device-classification and package-availability layers (`ro.*`, `app_v2.xml`, `AppFeatureProvider`) and trace upward to framework gates, rendering pipelines, animation curves, and app-level presentation.
2. **Reuse before re-extraction (Spec §3):** Reuse verified Phase 01–04 outputs (`coloros17.db`, `research.db`, `evidence.jsonl`, `catalogues/`, `workstream-reports/`, `phase-04-runtime/findings.md`, and `external_dumps/`) rather than repeating extraction or fabrication.
3. **Strict honesty about artifact availability:** Raw `RMX3943` APKs and `dump/` binaries are **not** checked into this repository. Claims from Phase 03.2 (`research.db`) and Phase 04 (`phase-04-runtime/`) are cited with exact source provenance; claims that cannot be independently re-inspected against raw APKs in this workspace are flagged honestly rather than fabricated.
4. **Preserve exact OEM spellings (Spec §4.3, §5.2):** Retain verbatim identifiers including `oplus.software.windowanimaiton.light` and `HIGN_END` across all documents, databases, and graphs.
5. **No conflation of string, consumer, execution, and rendering (Spec §18):**
   - A matching string is **not** proof of consumption.
   - An identified consumer is **not** proof of execution.
   - Successful initialization is **not** proof of correct rendering.

---

## 2. Evidence Classification Standard (Spec §18)

| Evidence Level | Operational Definition |
|---|---|
| **`VERIFIED`** | Directly supported by inspectable implementation records, configuration artifacts, database rows, or reproducible existing runtime evidence from Phases 02–04. |
| **`STRONG EVIDENCE`** | Supported by multiple consistent technical observations across independent sources or phases. |
| **`COMMUNITY REPORTED`** | Reported by third-party developers, forums, or modding repos without independent target-firmware verification. |
| **`INFERRED`** | Reasonable architectural interpretation connecting verified facts without direct end-to-end observation. |
| **`HYPOTHESIS`** | Plausible explanation requiring targeted future verification. |
| **`UNKNOWN`** | Insufficient verified evidence in the inspected scope. |

---

## 3. Behavior Classification Taxonomy (Spec §14)

Every identified restriction or optimization is classified into one or more categories:

- `COSMETIC` — Primarily affects visual appearance.
- `PERFORMANCE` — Reduces CPU, GPU, or memory workload.
- `HARDWARE_DEPENDENT` — Requires hardware or vendor capabilities verified independently.
- `IMPLEMENTATION_DEPENDENT` — Requires code, services, resources, or applications present on the target firmware.
- `POWER_THERMAL` — Relates to energy consumption, thermal behavior, or sustained performance.
- `REGIONAL` — Depends on regional product configuration (`EUEX`, `GDPR`, `CN`, `export`).
- `SECURITY_DEPENDENT` — Relates to permissions, priv-app exposure, or protected system behavior (recorded as architectural constraints only; no bypasses studied).
- `UNKNOWN` — Insufficient evidence to establish purpose.

---

## 4. Parallel Multi-Workstream Execution

Phase 05.1 was executed as six coordinated read-only workstreams sharing one repository:

| Workstream | Scope | Owned Output Directories |
|---|---|---|
| **`classification`** | Core LightOS definition, device/hardware profile, `app_v2.xml` SKU audit, Group A identifiers, cross-version & cross-device comparisons | `classification/`, `comparisons/` |
| **`identifiers`** | Full cataloguing of Groups A–F + keyword discovery, 35-field identifier records, Group F verdicts, lifecycle/caching/precedence/refresh | `identifiers/`, `lifecycle/` |
| **`consumers`** | Subsystem consumer analysis (framework, system_server, Launcher, SystemUI, COUI, rendering, performance/OSense/Athena) | `consumers/` |
| **`animation`** | Scale reconciliation, `persist.sys.oplus.anim_level` truth table, springs, corner geometry, mixed-mode analysis | `animation/` |
| **`data-graph`** | Reproducible Python builder generating `lightos.db`, JSONL exports, `graph.json`, verified/inferred edges, conflicts, and 10 Mermaid diagrams | `scripts/`, `database/`, `dependencies/` |
| **`blurnie-reports`** | Future Blurnie architecture, 9-dimension capability model, dependency requirements, optimizations to preserve, hybrid feasibility, synthesis reports | `blurnie/`, `reports/`, top-level meta files |
| **`verifier`** | Independent read-only audit of directory completeness, OEM spellings, DB/JSON/JSONL/Mermaid validity, count consistency, and Spec §22 coverage | Audit only (no edits) |

---

## 5. Read-Only Restrictions Compliance (Spec §21)

Throughout Phase 05.1:
- **Zero** modifications were made to the target device, system properties, Settings Provider, `config_feature.db`, or installed modules.
- **Zero** Phase 01–04 files outside `phase-05-lightos-architecture/` were edited.
- **Zero** APKs, JARs, DEX files, or native libraries were patched or executed.
- **Zero** Blurnie implementation code was written.
- **Zero** security/permission bypasses or thermal/power safeguard disabling steps were designed.
