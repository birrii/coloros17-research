# Evidence ledger — how to read and reproduce

This directory is the human entry point for the Phase 03.2 evidence ledger. The machine-readable
copies live one level up.

| Artifact | Content |
|---|---|
| `../evidence.jsonl` | 69 records, one JSON object per line: 41 `static_finding` records (artifact path + SHA-256, dex, fully-qualified class, method + signature, target symbol, exact branch summary, Java excerpt, smali excerpt, confidence, limitations) and 28 `tier_semantics` records (component, gate, per-tier behaviour). |
| `../research.db` | SQLite. Tables `static_findings`, `property_consumers`, `feature_consumers`, `tier_semantics`, `hypothesis_checks` hold this phase; `packages`, `properties`, `features`, `overlays`, `configurations`, `occurrences`, `sources`, `firmware_builds`, `phase03_artifacts` are the untouched Phase 01/02/03.1 tables. |
| `../catalogues/overlays.{md,json}` | 60 RRO overlays parsed from binary `AndroidManifest.xml` (target package, priority, `isStatic`, activation state from `overlay_list.txt`). |
| `../catalogues/config-symbols.json` | Every declaration/reference of the 30 properties and 27 app features of interest across `dump/config/`. |

## Confidence vocabulary

* `STATICALLY VERIFIED` — directly established by shipped code or resources on the target firmware.
* `STRONG INFERENCE` — every verified dependency agrees, but one link is not directly observable statically.
* `UNVERIFIED` — needs runtime validation or an artifact that Phase 03.1 did not acquire.
* `REFUTED` — a previous hypothesis contradicted by firmware evidence.

## Reproduction

```bash
cd coloros17-research/phase-03-static-reverse-engineering
python3 scripts/overlay_inventory.py ../../dump catalogues          # overlay table
python3 scripts/config_symbol_scan.py ../../dump/config catalogues/config-symbols.json
python3 scripts/populate_research_db.py                             # INSERT OR REPLACE, idempotent
python3 scripts/generate_reports.py                                 # matrix/property/feature/hypothesis reports
```

`populate_research_db.py` uses `INSERT OR REPLACE` for findings and clears only the four
phase-owned tables before re-inserting, so re-running is safe and never disturbs earlier phases.
