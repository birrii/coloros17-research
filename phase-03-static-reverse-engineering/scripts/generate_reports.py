#!/usr/bin/env python3
"""Phase 03.2 / WS 3.6 — generate the tier/property/feature/hypothesis reports from research.db.

Keeps the narrative reports and the database in sync: every table below is rendered
straight from the rows inserted by populate_research_db.py.
"""
import os
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
P03 = os.path.dirname(HERE)
DB = os.path.join(P03, "research.db")

HEADER = ("Target: realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), "
          "profile `GDPR_realme-Light`\nGenerated from `research.db` by `scripts/generate_reports.py`; offline static analysis only.\n")


def esc(s):
    return (s or "").replace("|", "\\|")


def write(name, text):
    path = os.path.join(P03, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("wrote", name, len(text), "bytes")


def tier_matrix(con):
    rows = con.execute("SELECT component, tier_value, effective_behavior, property_or_gate, companion_reqs,"
                       " class_name, method_name, confidence FROM tier_semantics"
                       " ORDER BY component, tier_value").fetchall()
    comps = {}
    for comp, tier, beh, gate, companion, cls, meth, conf in rows:
        c = comps.setdefault(comp, {"t": {}, "gate": gate, "companion": companion,
                                    "cls": cls, "method": meth, "conf": conf})
        c["t"][tier] = beh
    out = ["# Animation tier matrix — `persist.sys.oplus.anim_level` 1..4 on RMX3943\n\n", HEADER,
           "\nSemantics of the property inside the OPlus UI stack: `1` = A+ (flagship), `2` = A, "
           "`3` = B+ (LightOS high), `4` = B (LightOS low). The live snapshot value at acquisition was `3`; "
           "the stock build default is `4`.\n\n",
           "| Component | Gate / property | 1 (A+) | 2 (A) | 3 (B+) | 4 (B) | Companion requirement | Class.method |\n",
           "|---|---|---|---|---|---|---|---|\n"]
    for comp, c in comps.items():
        t = c["t"]
        out.append("| %s | `%s` | %s | %s | %s | %s | %s | `%s.%s` |\n" % (
            esc(comp), esc(c["gate"]), esc(t.get(1, "-")), esc(t.get(2, "-")),
            esc(t.get(3, "-")), esc(t.get(4, "-")), esc(c["companion"]), esc(c["cls"]), esc(c["method"])))
    out.append("\n## Reading the matrix\n\n"
               "A row whose four columns are identical is *tier-independent*: it is governed by a `ro.oplus.*` "
               "constant or a partition feature, and changing `anim_level` cannot move it. Those rows are the "
               "mechanical explanation for mixed-mode rendering at level 1 - half the stack switches, half cannot.\n")
    return "".join(out)


def property_report(con):
    rows = con.execute("SELECT prop_name, role, workstream, artifact_path, class_name, method_name, default_value,"
                       " caching_behavior, condition_expr, confidence FROM property_consumers"
                       " ORDER BY prop_name, role DESC, workstream").fetchall()
    out = ["# Property consumer / producer map\n\n", HEADER, "\n",
           "Every row is a static read site (`consumer`) or a static write site (`producer`). "
           "`role = consumer` with `class_name = none` means the property has **no** reader in any acquired artifact.\n\n",
           "| Property | Role | WS | Artifact | Class | Method | Default | Caching | Condition / effect | Confidence |\n",
           "|---|---|---|---|---|---|---|---|---|---|\n"]
    for r in rows:
        out.append("| `%s` | %s | %s | `%s` | `%s` | `%s` | `%s` | %s | %s | %s |\n" % (
            esc(r[0]), r[1], r[2], esc(r[3]), esc(r[4]), esc(r[5]), esc(r[6]), esc(r[7]), esc(r[8]), r[9]))
    out.append("\n## Notes\n\n"
               "* `persist.sys.oplus.anim_level` has 18 verified consumer rows (several rows aggregate helper methods, "
               "e.g. the `ui.gdc` row covers seven tier helpers) across SystemUI, SystemUIPlugin, OplusLauncher, "
               "framework, services, oplus-framework, oplus-services and the COUI libraries, plus 2 producers (stock `build.prop` = 4, live `getprop` = 3). It is the only tier property with real consumers.\n"
               "* `sys.oplus.anim_level`, `sys.oplus.blur.level`, `sys.oplus.device_level` and "
               "`sys.oplus.high_end_device` have **zero** consumers and **zero** producers: they exist only in the "
               "`getprop` snapshot and must not be used to explain any behaviour.\n"
               "* `ro.oplus.lightos=true` collapses the platform animation level to `1` for the whole device "
               "lifetime, which is why activity transitions are always the `_low` variant.\n"
               "* `ro.oplus.gaussianlevel=1` collapses the platform gaussian level to `1`, which makes the "
               "framework blur-support gate `OplusBlurViewUtils.isSupportBlur()` false at every tier.\n")
    return "".join(out)


def feature_report(con):
    rows = con.execute("SELECT feature_name, resolver_api, workstream, artifact_path, class_name, method_name,"
                       " default_value, caching_behavior, precedence_note, confidence FROM feature_consumers"
                       " ORDER BY feature_name").fetchall()
    out = ["# Feature-gate precedence and effective values\n\n", HEADER, "\n",
           "| Feature | Resolver | WS | Artifact | Class | Method | Default | Caching | Precedence / effect | Confidence |\n",
           "|---|---|---|---|---|---|---|---|---|---|\n"]
    for r in rows:
        out.append("| `%s` | %s | %s | %s | `%s` | `%s` | `%s` | %s | %s | %s |\n" % (
            esc(r[0]), esc(r[1]), r[2], esc(r[3]), esc(r[4]), esc(r[5]), esc(r[6]), esc(r[7]), esc(r[8]), r[9]))
    out.append("""
## Precedence rules established from the files

1. **App features are declared once per feature.** For every gate that matters, the declaring partition is
   unambiguous (`my_product/etc/extension/com.oplus.app-features.xml` for SystemUI, `my_stock/...` for Launcher,
   `my_product/etc/extension/com.oplus.oplus-feature.xml` for `oplus.*` features). `oplus.software.adaptive_smooth_animation`
   is declared on both `my_product` and `my_stock` with the same value, so there is no precedence conflict.
2. **Undeclared features resolve to the caller's default, which is `false` everywhere.** The decisive case is
   `com.oplus.appcompat.texture_effect.Enable`: it is read with default `false` in SystemUI, SystemUIPlugin,
   UXDesign, ColorfulEngine and OplusLauncher, and it is declared nowhere on RMX3943.
3. **`build.prop` duplicates are last-wins.** `ro.oplus.fusionlight` is set `false,false,true` in `my_product/build.prop`
   and `debug.renderengine.graphite` is set `true` at `vendor/build.prop:66` then `false` at `:262`; both effective
   values match the live `getprop` snapshot, which validates the rule.
4. **`ro.*` features and properties outrank `persist.sys.oplus.anim_level`.** `ro.oplus.lightos`,
   `ro.oplus.gaussianlevel` and `oplus.software.windowanimaiton.light` are read unconditionally and are therefore
   immune to any tier change.
5. **Two feature gates are decoys.** `com.android.systemui.qs_deform_enable` (true) and
   `com.android.systemui.disable_volume_blur` (true) are declared but never queried by the code shipped on this build.
""")
    return "".join(out)


def hypothesis_report(con):
    rows = con.execute("SELECT hyp_id, question, verdict, evidence_summary, supporting_findings"
                       " FROM hypothesis_checks ORDER BY hyp_id").fetchall()
    out = ["# Hypothesis verification (prompt section 6)\n\n", HEADER,
           "\nVerdict vocabulary: **STATICALLY VERIFIED** (proved by shipped code/resources), "
           "**STRONG INFERENCE** (all verified dependencies agree but one link is not directly observable), "
           "**REFUTED** (contradicted by firmware evidence), **UNVERIFIED** (needs runtime or missing artifacts).\n\n"]
    counts = {}
    for hid, q, verdict, summary, findings in rows:
        counts[verdict] = counts.get(verdict, 0) + 1
        out.append("## H%d - %s\n\n**Verdict: %s**\n\n%s\n\nEvidence: `%s`\n\n" % (
            hid, q, verdict, summary, findings.replace(",", "`, `")))
    out.append("## Summary\n\n" + "".join("- %s: %d\n" % (k, v) for k, v in sorted(counts.items())))
    out.append("\nThe four refutations (H5, H6, H7, H10) each remove a candidate explanation that earlier phases "
               "considered plausible: ComposeUni is not required, `debug.renderengine.graphite` does not select a "
               "backend, the `sys.oplus.*` properties are inert, and tiers 3 and 4 are not the same code path.\n")
    return "".join(out)


def main():
    con = sqlite3.connect(DB)
    write("animation-tier-matrix.md", tier_matrix(con))
    write("property-consumers.md", property_report(con))
    write("feature-gate-precedence.md", feature_report(con))
    write("hypothesis-verification.md", hypothesis_report(con))
    con.close()


if __name__ == "__main__":
    main()
