#!/usr/bin/env python3
"""
Build Phase 05.1 LightOS architecture database and dependency graph.

Read-only against:
  - phase-02-configuration-discovery/database/coloros17.db
  - phase-03-static-reverse-engineering/research.db
  - phase-03-static-reverse-engineering/evidence.jsonl

Writes ONLY under:
  - phase-05-lightos-architecture/database/
  - phase-05-lightos-architecture/dependencies/

Preserves exact OEM spellings:
  - oplus.software.windowanimaiton.light
  - HIGN_END

Does NOT fabricate records, edges, or APK line numbers.
"""

from __future__ import annotations

import json
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]
COLOROS17_DB = REPO_ROOT / "phase-02-configuration-discovery" / "database" / "coloros17.db"
RESEARCH_DB = REPO_ROOT / "phase-03-static-reverse-engineering" / "research.db"
EVIDENCE_JSONL = REPO_ROOT / "phase-03-static-reverse-engineering" / "evidence.jsonl"

OUT_ROOT = REPO_ROOT / "phase-05-lightos-architecture"
DB_DIR = OUT_ROOT / "database"
DEP_DIR = OUT_ROOT / "dependencies"
LIGHTOS_DB = DB_DIR / "lightos.db"

FIRMWARE_TARGET = "RMX3943_17.0.0.110(EX01)"

# Mandatory identifiers from Phase 05.1 spec Section 6
MANDATORY_IDENTIFIERS: list[tuple[str, str, str]] = [
    # Group A — Core LightOS classification
    ("ro.oplus.lightos", "Group A - Core LightOS", "system_property"),
    ("ro.oplus.lightos.ams", "Group A - Core LightOS", "system_property"),
    ("ro.oplus.os_type", "Group A - Core LightOS", "system_property"),
    ("ro.oplus.image.my_stock.type", "Group A - Core LightOS", "system_property"),
    ("ro.oplus.animationlevel", "Group A - Core LightOS", "system_property"),
    ("ro.oplus.gaussianlevel", "Group A - Core LightOS", "system_property"),
    ("ro.oplus.blo.level", "Group A - Core LightOS", "system_property"),
    ("persist.sys.oplus.platformlevel", "Group A - Core LightOS", "system_property"),
    # Group B — Animation classification
    ("persist.sys.oplus.anim_level", "Group B - Animation", "system_property"),
    ("persist.sys.oplus.upgrade_anim_level", "Group B - Animation", "system_property"),
    ("persist.sys.oplus.default_smooth_weight", "Group B - Animation", "system_property"),
    ("persist.sys.wallpaperanimation.enable", "Group B - Animation", "system_property"),
    ("oplus.software.windowanimaiton.light", "Group B - Animation", "oplus_feature"),
    ("oplus.software.adaptive_smooth_animation", "Group B - Animation", "oplus_feature"),
    # Group C — Blur and material classification
    ("ro.surface_flinger.supports_background_blur", "Group C - Blur/Material", "system_property"),
    ("ro.surface_flinger.media_panel_bg_blur", "Group C - Blur/Material", "system_property"),
    ("ro.sf.blurs_are_expensive", "Group C - Blur/Material", "system_property"),
    ("persist.sys.sf.disable_blurs", "Group C - Blur/Material", "system_property"),
    ("persist.sys.oplus.systemui.dynamic_blur", "Group C - Blur/Material", "system_property"),
    ("persist.sys.oplus.material_blur_switch", "Group C - Blur/Material", "system_property"),
    ("persist.oplus.flexible.blur_snapshot_enable", "Group C - Blur/Material", "system_property"),
    ("debug.systemui.gaussblur_level", "Group C - Blur/Material", "system_property"),
    ("ro.launcher.blur.appLaunch", "Group C - Blur/Material", "system_property"),
    ("com.android.systemui.gauss_blur_disabled", "Group C - Blur/Material", "app_feature"),
    ("com.android.systemui.pan_view_gauss_blur_disabled", "Group C - Blur/Material", "app_feature"),
    ("com.oplus.appcompat.texture_effect.Enable", "Group C - Blur/Material", "app_feature"),
    ("com.oplus.blur.support_upgrade_anim_material_blur", "Group C - Blur/Material", "app_feature"),
    ("com.oplus.wallpapers.wallpaper_blur", "Group C - Blur/Material", "app_feature"),
    ("system_material_stroke_enable", "Group C - Blur/Material", "settings_system"),
    ("system_material_blur_enable", "Group C - Blur/Material", "settings_system"),
    ("system_material_blur_changed_by_user", "Group C - Blur/Material", "settings_system"),
    ("animationBlurrySwitch", "Group C - Blur/Material", "settings_system"),
    ("coui_blur_enable", "Group C - Blur/Material", "resource_bool"),
    ("is_immersive_theme", "Group C - Blur/Material", "resource_bool"),
    # Group D — Launcher and SystemUI
    ("com.android.launcher.light_weight_os", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.android.launcher.OVERLAY_DISABLED", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.android.launcher.LAUNCH_APP_QUICK_SPEED", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.oppo.launcher.LAUNCH_APP_QUICK_SPEED", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.android.launcher.lock_app_limit", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.android.launcher.recent_lock_limit_num", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.android.launcher.device_rm", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.android.launcher.packages_no_app_mono_icon", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.android.systemui.light_os", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.android.systemui.apply_light_os_qs_tile", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.android.systemui.device_rm", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.android.systemui.keep_auto_brightness", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.oplus.systemui.livealert_effect_light.enable", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.oplus.systemui.enable_lightfeature_notificationshade", "Group D - Launcher/SystemUI", "app_feature"),
    ("com.oplus.systemui.media_immersive_fullscreen", "Group D - Launcher/SystemUI", "app_feature"),
    # Group E — Performance and subsystem classification
    ("ro.oplus.osense_app_memcg", "Group E - Performance/Subsystem", "system_property"),
    ("ro.oplus.tstage.optimization", "Group E - Performance/Subsystem", "system_property"),
    ("ro.oplus.osense.omq_enable", "Group E - Performance/Subsystem", "system_property"),
    ("ro.oplus.preload.miniprogram", "Group E - Performance/Subsystem", "system_property"),
    ("ro.oplus.iopgp.enable", "Group E - Performance/Subsystem", "system_property"),
    ("persist.sys.gfxtrim.enable", "Group E - Performance/Subsystem", "system_property"),
    ("athena.boot.optimize.delay.ms", "Group E - Performance/Subsystem", "app_feature"),
    ("com.oplus.ai.magicstudio.light_os.level", "Group E - Performance/Subsystem", "app_feature"),
    ("com.oplus.oassist.light_os_level", "Group E - Performance/Subsystem", "app_feature"),
    ("com.oplus.weather.light_os", "Group E - Performance/Subsystem", "app_feature"),
    ("com.oplus.smartsidebar.light_os", "Group E - Performance/Subsystem", "app_feature"),
    ("oplus.ptc.light_os_level", "Group E - Performance/Subsystem", "app_feature"),
    ("os.graphic.gallery.light_os_level", "Group E - Performance/Subsystem", "app_feature"),
    ("com.oplus.permission.light_os_level", "Group E - Performance/Subsystem", "app_feature"),
    ("com.oplus.deepthinker.lightweight.flag", "Group E - Performance/Subsystem", "app_feature"),
    # Group F — Suspected obsolete or ineffective identifiers
    ("sys.oplus.anim_level", "Group F - Obsolete/Ineffective", "system_property"),
    ("sys.oplus.blur.level", "Group F - Obsolete/Ineffective", "system_property"),
    ("sys.oplus.device_level", "Group F - Obsolete/Ineffective", "system_property"),
    ("sys.oplus.high_end_device", "Group F - Obsolete/Ineffective", "system_property"),
    ("debug.renderengine.graphite", "Group F - Obsolete/Ineffective", "system_property"),
    ("ro.oplus.display.disable.volume_blur", "Group F - Obsolete/Ineffective", "system_property"),
    ("com.android.systemui.disable_volume_blur", "Group F - Obsolete/Ineffective", "app_feature"),
    ("com.android.systemui.qs_deform_enable", "Group F - Obsolete/Ineffective", "app_feature"),
    # Discovered additional key identifiers in Phase 03/04
    ("ro.oplus.4gb_device", "Discovered - Hardware/Memory", "system_property"),
    ("ro.oplus.fusionlight", "Discovered - Display/Sensor", "system_property"),
    ("ro.oplus.ltw.ability_level", "Discovered - CrossDevice", "system_property"),
    ("debug.systemui.anim_level", "Discovered - Debug Override", "system_property"),
    ("persist.sys.unirender.composeuni.enable", "Discovered - UniRender", "system_property"),
    ("sys.unirender.composeuni.boot", "Discovered - UniRender", "system_property"),
    ("sys.unirender.com.android.launcher.enable", "Discovered - UniRender", "system_property"),
    ("debug.sf.disable_backpressure", "Discovered - Graphics", "system_property"),
    ("ro.oplus.bufferqueue.count_minus1", "Discovered - Graphics", "system_property"),
    ("com.android.systemui.enable_soa_vfx_in_light_os", "Discovered - SystemUI LightOS", "app_feature"),
    ("com.android.systemui.volume_dynamic_blur.enable", "Discovered - Volume Blur", "app_feature"),
    ("com.android.launcher.home_gesture_light_animation", "Discovered - Launcher LightOS", "app_feature"),
    ("oplus.software.support_quick_launchapp", "Discovered - Launcher/WM", "oplus_feature"),
    ("oplus.software.windowanimaiton.low.end.config", "Discovered - Animation", "oplus_feature"),
]

# LightOS / capability discovery keywords for pulling extra relevant rows from coloros17.db
DISCOVERY_KEYWORDS = (
    "lightos",
    "light_os",
    "lightweight",
    "light_weight",
    "liteos",
    "lite_os",
    "lowend",
    "low_end",
    "lowram",
    "low_ram",
    "highend",
    "high_end",
    "ultra_low",
    "platformlevel",
    "platform_level",
    "device_level",
    "device_tier",
    "anim_level",
    "animationlevel",
    "gaussianlevel",
    "gauss_blur",
    "material_blur",
    "smooth_weight",
    "texture_effect",
    "windowanimaiton",
    "adaptive_smooth",
    "osense",
    "athena",
)


def ro_connect(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def normalize_evidence_level(raw: str | None) -> str:
    if not raw:
        return "UNKNOWN"
    u = raw.strip().upper()
    if u in ("STATICALLY VERIFIED",):
        return "STATICALLY VERIFIED"
    if u in ("VERIFIED",):
        return "VERIFIED"
    if u in ("STRONG EVIDENCE", "STRONG INFERENCE", "STRONG"):
        return "STRONG EVIDENCE"
    if u in ("COMMUNITY REPORTED", "COMMUNITY"):
        return "COMMUNITY REPORTED"
    if u in ("INFERRED",):
        return "INFERRED"
    if u in ("HYPOTHESIS", "UNVERIFIED"):
        return "HYPOTHESIS"
    if u in ("REFUTED",):
        return "VERIFIED"
    return "UNKNOWN"


def edge_tier_for(evidence_level: str) -> str:
    if evidence_level in ("VERIFIED", "STATICALLY VERIFIED"):
        return "verified"
    return "inferred"


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def infer_package(artifact_path: str | None, class_name: str | None) -> str:
    ap = (artifact_path or "").lower()
    cn = class_name or ""
    if "systemui" in ap or "systemui" in cn.lower():
        return "com.android.systemui"
    if "launcher" in ap or cn.startswith(("ui.", "ta.", "jj.", "wi.", "com.android.launcher", "com.android.quickstep")):
        return "com.android.launcher"
    if "oplus-services" in ap or cn.startswith("com.android.server."):
        return "android (system_server)"
    if "oplus-framework" in ap or "framework.jar" in ap or cn.startswith(("android.", "com.oplus.")):
        return "android (framework)"
    if "blurservice" in ap:
        return "com.oplus.blur"
    if "soundrecorder" in ap:
        return "com.coloros.soundrecorder"
    return "unknown"


def main() -> None:
    DB_DIR.mkdir(parents=True, exist_ok=True)
    DEP_DIR.mkdir(parents=True, exist_ok=True)

    c_conn = ro_connect(COLOROS17_DB)
    r_conn = ro_connect(RESEARCH_DB)

    # ------------------------------------------------------------------
    # 1. Load source data from coloros17.db (read-only)
    # ------------------------------------------------------------------
    c_props = {r["prop_name"]: dict(r) for r in c_conn.execute("SELECT * FROM properties")}
    c_feats = {r["feature_name"]: dict(r) for r in c_conn.execute("SELECT * FROM features")}
    c_configs = {r["config_key"]: dict(r) for r in c_conn.execute("SELECT * FROM configurations")}
    c_occ_rmx: dict[str, list[dict[str, Any]]] = {}
    for r in c_conn.execute(
        "SELECT entity_type, entity_name, build_id, partition, rel_path, value_raw, value_type, state "
        "FROM occurrences WHERE build_id = 'RMX3943_C17_EU'"
    ):
        c_occ_rmx.setdefault(r["entity_name"], []).append(dict(r))

    c_occ_any: dict[str, list[dict[str, Any]]] = {}
    for r in c_conn.execute(
        "SELECT entity_type, entity_name, build_id, partition, rel_path, value_raw, value_type, state "
        "FROM occurrences"
    ):
        c_occ_any.setdefault(r["entity_name"], []).append(dict(r))

    # ------------------------------------------------------------------
    # 2. Load source data from research.db (read-only)
    # ------------------------------------------------------------------
    prop_consumers = [dict(r) for r in r_conn.execute("SELECT * FROM property_consumers ORDER BY id")]
    feat_consumers = [dict(r) for r in r_conn.execute("SELECT * FROM feature_consumers ORDER BY id")]
    static_findings = [dict(r) for r in r_conn.execute("SELECT * FROM static_findings ORDER BY finding_id")]
    tier_semantics = [dict(r) for r in r_conn.execute("SELECT * FROM tier_semantics ORDER BY id")]
    hyp_checks = [dict(r) for r in r_conn.execute("SELECT * FROM hypothesis_checks ORDER BY hyp_id")]
    runtime_findings = [dict(r) for r in r_conn.execute("SELECT * FROM runtime_findings ORDER BY finding_id")]
    runtime_evidence = [dict(r) for r in r_conn.execute("SELECT * FROM runtime_evidence ORDER BY id")]

    # Index consumers by identifier
    pc_by_prop: dict[str, list[dict[str, Any]]] = {}
    for pc in prop_consumers:
        pc_by_prop.setdefault(pc["prop_name"], []).append(pc)
    fc_by_feat: dict[str, list[dict[str, Any]]] = {}
    for fc in feat_consumers:
        fc_by_feat.setdefault(fc["feature_name"], []).append(fc)

    # ------------------------------------------------------------------
    # 3. Build normalized identifiers table
    # ------------------------------------------------------------------
    identifiers_rows: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    id_seq = 1

    def add_identifier(
        ident: str,
        id_group: str,
        mechanism: str,
        prov_db: str,
        prov_table: str,
        prov_id: str,
        extra_note: str = "",
    ) -> None:
        nonlocal id_seq
        if ident in seen_ids:
            return
        seen_ids.add(ident)

        occs_rmx = c_occ_rmx.get(ident, [])
        occs_all = c_occ_any.get(ident, [])
        decl_loc = None
        partition = None
        declared_val = None
        runtime_val = None
        data_type = None
        if occs_rmx:
            first = occs_rmx[0]
            decl_loc = first["rel_path"]
            partition = first["partition"]
            declared_val = first["value_raw"]
            data_type = first["value_type"]
            for o in occs_rmx:
                if "getprop" in (o["rel_path"] or "").lower() or "settings" in (o["rel_path"] or "").lower():
                    runtime_val = o["value_raw"]
        elif occs_all:
            first = occs_all[0]
            decl_loc = f"{first['build_id']}:{first['rel_path']}"
            partition = first["partition"]
            declared_val = first["value_raw"]
            data_type = first["value_type"]

        # Enrich from coloros17.db metadata
        ev_level = "UNKNOWN"
        notes_parts = []
        if ident in c_props:
            p = c_props[ident]
            data_type = data_type or p.get("data_type")
            ev_level = normalize_evidence_level(p.get("evidence_level"))
            if p.get("technical_purpose"):
                notes_parts.append(p["technical_purpose"])
        elif ident in c_feats:
            ft = c_feats[ident]
            data_type = data_type or ft.get("feature_kind")
            ev_level = normalize_evidence_level(ft.get("evidence_level"))
            if ft.get("technical_purpose"):
                notes_parts.append(ft["technical_purpose"])
        elif ident in c_configs:
            cf = c_configs[ident]
            data_type = data_type or cf.get("source_format")
            ev_level = normalize_evidence_level(cf.get("evidence_level"))
            if cf.get("technical_purpose"):
                notes_parts.append(cf["technical_purpose"])

        # Enrich classification status from research.db consumers
        pcs = pc_by_prop.get(ident, [])
        fcs = fc_by_feat.get(ident, [])
        active_pcs = [x for x in pcs if (x.get("class_name") or "").lower() not in ("none", "not set anywhere", "")]
        active_fcs = [x for x in fcs if not (x.get("class_name") or "").lower().startswith("none")]
        default_val = None
        if active_pcs:
            default_val = next((x["default_value"] for x in active_pcs if x.get("default_value")), None)
            cls_status = "ACTIVE_CONSUMER"
            ev_level = "STATICALLY VERIFIED"
        elif active_fcs:
            default_val = next((x["default_value"] for x in active_fcs if x.get("default_value")), None)
            cls_status = "ACTIVE_CONSUMER"
            ev_level = "STATICALLY VERIFIED"
        elif pcs or fcs:
            cls_status = "NO_CONSUMER_VERIFIED"
            ev_level = "STATICALLY VERIFIED"
        elif occs_rmx:
            cls_status = "DECLARED_NO_CONSUMER_IN_SCOPE"
            if ev_level == "UNKNOWN":
                ev_level = "VERIFIED"
        elif occs_all:
            cls_status = "COMPARATIVE_BUILD_ONLY"
        else:
            cls_status = "NO_OCCURRENCE_IN_INSPECTED_SCOPE"

        # Specific numeric ordering / boolean inversion notes from verified code
        numeric_ordering = None
        bool_inversion = None
        if ident == "persist.sys.oplus.anim_level":
            numeric_ordering = "1=HIGN_END (highest quality), 2=MID_END, 3=LOW_END, 4=ULTRA_LOW_END"
            bool_inversion = "false (but opposite direction to ro.oplus.animationlevel / ro.oplus.gaussianlevel)"
        elif ident in ("ro.oplus.animationlevel", "ro.oplus.gaussianlevel"):
            numeric_ordering = "1=lowest/restricted, higher=stronger capability (exact upper bound UNKNOWN on RMX3943)"
            bool_inversion = "false (opposite direction to persist.sys.oplus.anim_level)"
        elif ident in (
            "com.android.systemui.gauss_blur_disabled",
            "com.android.systemui.pan_view_gauss_blur_disabled",
            "com.android.systemui.disable_volume_blur",
        ):
            bool_inversion = "true (presence disables capability)"
        elif ident == "com.oplus.appcompat.texture_effect.Enable":
            bool_inversion = "false (presence/true enables capability; absent on RMX3943)"

        # Override known runtime values from Phase 04 findings
        if ident == "com.android.systemui.gauss_blur_disabled" and not runtime_val:
            runtime_val = "row present (_id=50, parameters=NULL) in /data/system/config_feature.db"
        elif ident == "com.android.systemui.pan_view_gauss_blur_disabled" and not runtime_val:
            runtime_val = "row present (_id=231, parameters=NULL) in /data/system/config_feature.db"
        elif ident == "com.oplus.appcompat.texture_effect.Enable" and not runtime_val:
            runtime_val = "ABSENT in /data/system/config_feature.db"

        if extra_note:
            notes_parts.append(extra_note)

        identifiers_rows.append(
            {
                "id": f"ID-{id_seq:04d}",
                "identifier": ident,
                "id_group": id_group,
                "config_mechanism": mechanism,
                "data_type": data_type or "unknown",
                "declaration_location": decl_loc,
                "source_partition": partition,
                "declared_value": declared_val,
                "runtime_value": runtime_val,
                "default_value": default_val,
                "fallback_value": None,
                "numeric_ordering": numeric_ordering,
                "boolean_inversion": bool_inversion,
                "classification_status": cls_status,
                "evidence_level": ev_level,
                "provenance_db": prov_db,
                "provenance_table": prov_table,
                "provenance_id": prov_id,
                "notes": " | ".join(notes_parts) if notes_parts else None,
            }
        )
        id_seq += 1

    # Add all mandatory identifiers first
    for ident, grp, mech in MANDATORY_IDENTIFIERS:
        if ident in c_props:
            add_identifier(ident, grp, mech, "coloros17.db", "properties", ident)
        elif ident in c_feats:
            add_identifier(ident, grp, mech, "coloros17.db", "features", ident)
        elif ident in c_configs:
            add_identifier(ident, grp, mech, "coloros17.db", "configurations", ident)
        else:
            add_identifier(ident, grp, mech, "phase-05-spec", "section-6", ident, "Mandatory spec identifier; absent from coloros17.db")

    # Automatically discover additional LightOS-relevant identifiers in coloros17.db
    for prop_name in sorted(c_props.keys()):
        low = prop_name.lower()
        if any(k in low for k in DISCOVERY_KEYWORDS):
            add_identifier(prop_name, "Auto-discovered - Property", "system_property", "coloros17.db", "properties", prop_name)

    for feat_name in sorted(c_feats.keys()):
        low = feat_name.lower()
        if any(k in low for k in DISCOVERY_KEYWORDS):
            fk = c_feats[feat_name].get("feature_kind") or "feature"
            add_identifier(feat_name, "Auto-discovered - Feature", fk, "coloros17.db", "features", feat_name)

    for cfg_key in sorted(c_configs.keys()):
        low = cfg_key.lower()
        if any(k in low for k in DISCOVERY_KEYWORDS):
            add_identifier(cfg_key, "Auto-discovered - Configuration", "configuration", "coloros17.db", "configurations", cfg_key)

    # ------------------------------------------------------------------
    # 4. Build normalized consumers table (exact rows from research.db)
    # ------------------------------------------------------------------
    consumers_rows: list[dict[str, Any]] = []
    c_seq = 1
    for pc in prop_consumers:
        consumers_rows.append(
            {
                "id": f"CON-{c_seq:04d}",
                "identifier": pc["prop_name"],
                "role": pc["role"],
                "package": infer_package(pc["artifact_path"], pc["class_name"]),
                "artifact_path": pc["artifact_path"],
                "class_name": pc["class_name"],
                "method_name": pc.get("method_name"),
                "resolver_api": "SystemProperties",
                "default_value": pc.get("default_value"),
                "caching_behavior": pc.get("caching_behavior"),
                "condition_expr": pc.get("condition_expr"),
                "evidence_level": normalize_evidence_level(pc.get("confidence")),
                "workstream": pc.get("workstream"),
                "provenance_db": "research.db",
                "provenance_table": "property_consumers",
                "provenance_id": str(pc["id"]),
            }
        )
        c_seq += 1

    for fc in feat_consumers:
        consumers_rows.append(
            {
                "id": f"CON-{c_seq:04d}",
                "identifier": fc["feature_name"],
                "role": "consumer",
                "package": infer_package(fc["artifact_path"], fc["class_name"]),
                "artifact_path": fc["artifact_path"],
                "class_name": fc["class_name"],
                "method_name": fc.get("method_name"),
                "resolver_api": fc.get("resolver_api"),
                "default_value": fc.get("default_value"),
                "caching_behavior": fc.get("caching_behavior"),
                "condition_expr": fc.get("precedence_note"),
                "evidence_level": normalize_evidence_level(fc.get("confidence")),
                "workstream": fc.get("workstream"),
                "provenance_db": "research.db",
                "provenance_table": "feature_consumers",
                "provenance_id": str(fc["id"]),
            }
        )
        c_seq += 1

    # ------------------------------------------------------------------
    # 5. Build normalized conditions table (static_findings)
    # ------------------------------------------------------------------
    conditions_rows: list[dict[str, Any]] = []
    for i, sf in enumerate(static_findings, start=1):
        conditions_rows.append(
            {
                "id": f"COND-{i:04d}",
                "finding_id": sf["finding_id"],
                "target_symbol": sf.get("target_symbol"),
                "class_name": sf["class_name"],
                "method_name": sf.get("method_name"),
                "method_sig": sf.get("method_sig"),
                "branch_summary": sf["branch_summary"],
                "java_excerpt": sf.get("java_excerpt"),
                "smali_excerpt": sf.get("smali_excerpt"),
                "dex_file": sf.get("dex_file"),
                "artifact_path": sf["artifact_path"],
                "artifact_sha256": sf["artifact_sha256"],
                "evidence_level": normalize_evidence_level(sf.get("confidence")),
                "limitations": sf.get("limitations"),
                "provenance_db": "research.db",
                "provenance_table": "static_findings",
                "provenance_id": sf["finding_id"],
            }
        )

    # ------------------------------------------------------------------
    # 6. Build normalized evidence table (static + runtime + hypothesis + evidence.jsonl)
    # ------------------------------------------------------------------
    evidence_rows: list[dict[str, Any]] = []
    e_seq = 1
    for sf in static_findings:
        evidence_rows.append(
            {
                "evidence_id": f"EV-{e_seq:04d}",
                "evidence_kind": "static_finding",
                "subject_id": sf["finding_id"],
                "source_db": "research.db",
                "source_table": "static_findings",
                "source_ref": f"{sf['class_name']}::{sf.get('method_name') or '<unknown>'}",
                "artifact_path": sf["artifact_path"],
                "sha256": sf["artifact_sha256"],
                "evidence_level": normalize_evidence_level(sf.get("confidence")),
                "summary": sf["branch_summary"],
                "raw_excerpt": sf.get("java_excerpt") or sf.get("smali_excerpt"),
            }
        )
        e_seq += 1

    for rf in runtime_findings:
        evidence_rows.append(
            {
                "evidence_id": f"EV-{e_seq:04d}",
                "evidence_kind": "runtime_finding",
                "subject_id": rf["finding_id"],
                "source_db": "research.db",
                "source_table": "runtime_findings",
                "source_ref": rf.get("subject"),
                "artifact_path": rf.get("area"),
                "sha256": None,
                "evidence_level": normalize_evidence_level(rf.get("confidence")),
                "summary": rf.get("summary"),
                "raw_excerpt": rf.get("evidence"),
            }
        )
        e_seq += 1

    for re_row in runtime_evidence:
        evidence_rows.append(
            {
                "evidence_id": f"EV-{e_seq:04d}",
                "evidence_kind": "runtime_evidence",
                "subject_id": re_row.get("finding_id"),
                "source_db": "research.db",
                "source_table": "runtime_evidence",
                "source_ref": f"{re_row.get('source_kind')}: {re_row.get('source_ref')}",
                "artifact_path": re_row.get("source_ref"),
                "sha256": None,
                "evidence_level": "VERIFIED",
                "summary": re_row.get("observed"),
                "raw_excerpt": re_row.get("observed"),
            }
        )
        e_seq += 1

    for hc in hyp_checks:
        evidence_rows.append(
            {
                "evidence_id": f"EV-{e_seq:04d}",
                "evidence_kind": "hypothesis_check",
                "subject_id": f"H{hc['hyp_id']}",
                "source_db": "research.db",
                "source_table": "hypothesis_checks",
                "source_ref": hc.get("supporting_findings"),
                "artifact_path": None,
                "sha256": None,
                "evidence_level": normalize_evidence_level(hc.get("verdict")),
                "summary": f"{hc['question']} -> {hc['verdict']}: {hc['evidence_summary']}",
                "raw_excerpt": hc.get("evidence_summary"),
            }
        )
        e_seq += 1

    # Also capture tier_semantics summary entries from evidence.jsonl
    if EVIDENCE_JSONL.exists():
        with EVIDENCE_JSONL.open("r", encoding="utf-8") as f:
            for idx, line in enumerate(f, start=1):
                obj = json.loads(line)
                if obj.get("type") == "tier_semantics":
                    evidence_rows.append(
                        {
                            "evidence_id": f"EV-{e_seq:04d}",
                            "evidence_kind": "tier_semantics_jsonl",
                            "subject_id": f"TS-{idx}",
                            "source_db": "evidence.jsonl",
                            "source_table": "tier_semantics",
                            "source_ref": obj.get("component") or obj.get("class") or f"line:{idx}",
                            "artifact_path": obj.get("artifact"),
                            "sha256": obj.get("sha256"),
                            "evidence_level": normalize_evidence_level(obj.get("confidence") or "STATICALLY VERIFIED"),
                            "summary": json.dumps({k: v for k, v in obj.items() if k != "type"}, ensure_ascii=False)[:500],
                            "raw_excerpt": json.dumps(obj, ensure_ascii=False)[:500],
                        }
                    )
                    e_seq += 1

    # ------------------------------------------------------------------
    # 7. Build dependency graph (spec §11 node types & edge types)
    # ------------------------------------------------------------------
    nodes: dict[str, dict[str, Any]] = {}
    edges: list[dict[str, Any]] = []
    edge_seq = 1

    def ensure_node(node_id: str, node_type: str, label: str, extra: dict[str, Any] | None = None) -> None:
        if node_id not in nodes:
            node = {"id": node_id, "type": node_type, "label": label}
            if extra:
                node.update(extra)
            nodes[node_id] = node

    def add_edge(
        src_id: str,
        src_type: str,
        src_label: str,
        edge_type: str,
        dst_id: str,
        dst_type: str,
        dst_label: str,
        evidence_source: str,
        source_location: str,
        evidence_level: str,
        package: str,
        condition: str | None = None,
        firmware: str = FIRMWARE_TARGET,
    ) -> str:
        nonlocal edge_seq
        ensure_node(src_id, src_type, src_label)
        ensure_node(dst_id, dst_type, dst_label)
        eid = f"E-{edge_seq:04d}"
        norm_ev = normalize_evidence_level(evidence_level)
        edges.append(
            {
                "edge_id": eid,
                "src_node_id": src_id,
                "src_type": src_type,
                "src_label": src_label,
                "edge_type": edge_type,
                "dst_node_id": dst_id,
                "dst_type": dst_type,
                "dst_label": dst_label,
                "evidence_source": evidence_source,
                "source_location": source_location,
                "evidence_level": norm_ev,
                "firmware": firmware,
                "package": package,
                "condition": condition,
                "edge_tier": edge_tier_for(norm_ev),
            }
        )
        edge_seq += 1
        return eid

    # Device profile declarations
    ensure_node("profile:GDPR_realme-Light", "Device profile", "GDPR_realme-Light (RMX3943)")
    add_edge(
        "profile:GDPR_realme-Light", "Device profile", "GDPR_realme-Light (RMX3943)",
        "DECLARES",
        "cfg:/my_stock/etc/config/app_v2.xml", "Configuration file", "/my_stock/etc/config/app_v2.xml",
        "research.db:runtime_findings/F-4.01", "/my_stock/etc/config/app_v2.xml",
        "VERIFIED", "system", "RMX3943 6GB SKU",
    )
    add_edge(
        "cfg:/my_stock/etc/config/app_v2.xml", "Configuration file", "/my_stock/etc/config/app_v2.xml",
        "DISABLES",
        "pkg:com.oplus.blur", "Package", "com.oplus.blur (BlurService)",
        "research.db:runtime_findings/F-4.01", "app_v2.xml line: <disable pkg=\"com.oplus.blur\" priority=\"10\" memory=\"4,6,8\"/>",
        "VERIFIED", "com.oplus.blur", "memory in {4, 6, 8} AND priority=10",
    )
    add_edge(
        "pkg:com.oplus.blur", "Package", "com.oplus.blur (BlurService)",
        "PROVIDES",
        "svc:com.oplus.blur.BlurService", "Service", "com.oplus.blur.BlurService",
        "research.db:runtime_findings/F-4.05", "BlurService.apk AndroidManifest.xml",
        "VERIFIED", "com.oplus.blur", "exported=true, permission=oplus.permission.OPLUS_COMPONENT_SAFE",
    )
    add_edge(
        "provider:AppFeatureProvider", "Configuration provider", "AppFeatureProvider (/data/system/config_feature.db)",
        "PROVIDES",
        "feat:com.android.systemui.gauss_blur_disabled", "Feature declaration", "com.android.systemui.gauss_blur_disabled",
        "research.db:runtime_findings/F-4.03", "app_feature _id=50 (parameters=NULL)",
        "VERIFIED", "android (system_server)", "row existence == true",
    )
    add_edge(
        "provider:AppFeatureProvider", "Configuration provider", "AppFeatureProvider (/data/system/config_feature.db)",
        "PROVIDES",
        "feat:com.android.systemui.pan_view_gauss_blur_disabled", "Feature declaration", "com.android.systemui.pan_view_gauss_blur_disabled",
        "research.db:runtime_findings/F-4.03", "app_feature _id=231 (parameters=NULL)",
        "VERIFIED", "android (system_server)", "row existence == true",
    )

    # All verified property_consumers edges
    for pc in prop_consumers:
        pname = pc["prop_name"]
        cls = pc["class_name"]
        meth = pc.get("method_name") or "<unknown>"
        role = pc["role"]
        pkg = infer_package(pc["artifact_path"], cls)
        if cls.lower() in ("none", "not set anywhere", ""):
            continue
        if role == "producer":
            add_edge(
                f"cfg:{pc['artifact_path']}", "Configuration file", pc["artifact_path"],
                "WRITES",
                f"prop:{pname}", "System property", pname,
                f"research.db:property_consumers/{pc['id']}", f"{pc['artifact_path']}::{meth}",
                pc["confidence"], pkg, pc.get("condition_expr"),
            )
        else:
            node_type = "Method" if meth not in ("n/a", "-", "<unknown>") else "Class"
            dst_label = f"{cls}.{meth}" if node_type == "Method" else cls
            add_edge(
                f"{'method' if node_type == 'Method' else 'class'}:{cls}::{meth}", node_type, dst_label,
                "READS",
                f"prop:{pname}", "System property", pname,
                f"research.db:property_consumers/{pc['id']}", f"{pc['artifact_path']}::{cls}::{meth}",
                pc["confidence"], pkg, pc.get("condition_expr"),
            )
            cb = (pc.get("caching_behavior") or "").lower()
            if "static" in cb or "boot" in cb:
                add_edge(
                    f"{'method' if node_type == 'Method' else 'class'}:{cls}::{meth}", node_type, dst_label,
                    "CACHES",
                    f"cache:{cls}.{pname}", "Cached value", f"{cls} cache ({pname})",
                    f"research.db:property_consumers/{pc['id']}", f"{pc['artifact_path']}::{cls}::{meth}",
                    pc["confidence"], pkg, pc.get("caching_behavior"),
                )

    # All verified feature_consumers edges
    for fc in feat_consumers:
        fname = fc["feature_name"]
        cls = fc["class_name"]
        meth = fc.get("method_name") or "<unknown>"
        pkg = infer_package(fc["artifact_path"], cls)
        if cls.lower().startswith("none"):
            continue
        node_type = "Method" if meth not in ("n/a", "-", "<unknown>") else "Class"
        dst_label = f"{cls}.{meth}" if node_type == "Method" else cls
        add_edge(
            f"{'method' if node_type == 'Method' else 'class'}:{cls}::{meth}", node_type, dst_label,
            "CONSUMES",
            f"feat:{fname}", "Feature declaration", fname,
            f"research.db:feature_consumers/{fc['id']}", f"{fc['artifact_path']}::{cls}::{meth}",
            fc["confidence"], pkg, fc.get("precedence_note"),
        )

    # Key behavioral / effect edges grounded in static_findings & runtime_findings
    e_scrim_transparent = add_edge(
        "method:com.oplusos.systemui.common.util.ScrimUtil::<clinit>", "Method", "ScrimUtil.<clinit>",
        "SELECTS",
        "eff:transparent_material_fills", "Visible effect", "Transparent material/capsule/button fills (color=0)",
        "research.db:static_findings/F-3.1-04", "MaterialColorManager.access$shouldSetTransparentColors",
        "STATICALLY VERIFIED", "com.android.systemui", "isMiddleOrHighAnimLevel (anim_level in {1,2}) OR (isBPAnimLevel (3) && !isKeyguardMaterialColorState)",
    )
    e_gauss_disables_blur = add_edge(
        "feat:com.android.systemui.gauss_blur_disabled", "Feature declaration", "com.android.systemui.gauss_blur_disabled",
        "DISABLES",
        "beh:blur_engine_init", "Rendering behavior", "OplusBlurStartable / Blur.initBlur skipped",
        "research.db:static_findings/F-3.1-05", "OplusBlurStartable.start()",
        "STATICALLY VERIFIED", "com.android.systemui", "GaussBlurUtils.isGaussBlurDisabled() == true",
    )
    add_edge(
        "beh:blur_engine_init", "Rendering behavior", "OplusBlurStartable / Blur.initBlur skipped",
        "REQUIRES",
        "svc:com.oplus.blur.BlurService", "Service", "com.oplus.blur.BlurService",
        "research.db:runtime_findings/F-4.02", "BlurDrawableManager.init -> ServiceConnector.bindService",
        "VERIFIED", "com.android.systemui", "Intent { act=com.oplus.BlurService pkg=com.oplus.blur }",
    )
    add_edge(
        "method:com.oplus.systemui.notification.blur.ViewBlurManager::decideBlurType", "Method", "ViewBlurManager.decideBlurType",
        "FALLBACK_TO",
        "beh:BlurTypeNon", "Rendering behavior", "BlurTypeNon (no live blur)",
        "research.db:static_findings/F-3.1-03", "ViewBlurManager.decideBlurType()",
        "STATICALLY VERIFIED", "com.android.systemui", "level==4 OR (level in {1,2} && isGaussBlurDisabled()==true)",
    )
    e_launcher_sfblur = add_edge(
        "method:ui.gdg::gda", "Method", "ui.gdg.gda (Launcher)",
        "ENABLES",
        "beh:launcher_sf_blur_req", "Rendering behavior", "Launcher requests SF blur radius & flagship springs",
        "research.db:static_findings/F-3.2-02", "ui.gdg.gdi / OplusDepthController.setBlur",
        "STATICALLY VERIFIED", "com.android.launcher", "anim_level <= 2 AND animationBlurrySwitch == 1",
    )
    e_fwk_blur_false = add_edge(
        "method:com.android.server.wm.floathandle.OplusBlurViewUtils::getGaussianLevelSupport", "Method", "OplusBlurViewUtils.getGaussianLevelSupport",
        "DISABLES",
        "beh:fwk_blur_support", "Rendering behavior", "OplusBlurViewUtils.isSupportBlur() == false",
        "research.db:static_findings/F-3.3-07", "OplusBlurViewUtils.isSupportBlur()",
        "STATICALLY VERIFIED", "android (system_server)", "ro.oplus.gaussianlevel == 1",
    )
    e_fwk_smooth_corner = add_edge(
        "method:com.oplus.view.OplusSmoothRoundedManager::<clinit>", "Method", "OplusSmoothRoundedManager.<clinit>",
        "ENABLES",
        "beh:g2_smooth_corners", "Animation behavior", "G2 smooth rounded corners enabled",
        "research.db:static_findings/F-3.3-06", "OplusSmoothRoundedManager.<clinit> / RoundCornerUtil.isSmoothRoundRectOn",
        "STATICALLY VERIFIED", "android (framework)", "anim_level < 3 AND DEFAULT_G1_WEIGHT != 200",
    )
    e_wm_zero_corner = add_edge(
        "feat:oplus.software.windowanimaiton.light", "Feature declaration", "oplus.software.windowanimaiton.light",
        "OVERRIDES",
        "beh:wm_corner_zero", "Animation behavior", "WindowManager corner radius = 0.0f",
        "research.db:static_findings/F-3.3-08", "OplusWindowAnimationManager.getWindowCornerRadius()",
        "STATICALLY VERIFIED", "android (system_server)", "isLightOS() == true",
    )
    e_launcher_spring = add_edge(
        "method:ta.gdw::gdw", "Method", "ta.gdw.gdw (Launcher spring table)",
        "SELECTS",
        "beh:launcher_flagship_springs", "Animation behavior", "Launcher flagship underdamped springs (250/160, d=0.84)",
        "research.db:static_findings/F-3.2-04", "ta.gdw.gdw",
        "STATICALLY VERIFIED", "com.android.launcher", "anim_level <= 2",
    )
    e_plat_low_anim = add_edge(
        "method:com.oplus.util.OplusPlatformLevelUtils::<clinit>", "Method", "OplusPlatformLevelUtils.<clinit>",
        "FALLBACK_TO",
        "beh:wm_low_anim_res", "Animation behavior", "Framework _low window/activity transition resources (162-283 ms)",
        "research.db:static_findings/F-3.5-03", "OplusAnimationUtils.getPlatformAnimation() -> oplus_*_slide_*_low",
        "STATICALLY VERIFIED", "android (framework)", "ro.oplus.lightos == true AND ro.oplus.animationlevel unset (0)",
    )
    e_launcher_nostatic = add_edge(
        "method:ui.gdg::gda", "Method", "ui.gdg.gda (Launcher)",
        "DISABLES",
        "beh:launcher_static_blur_fade", "Rendering behavior", "Launcher stops fading static blur fallback view",
        "research.db:static_findings/F-3.2-01", "OplusDepthController.setBlur / ui.gdg",
        "STATICALLY VERIFIED", "com.android.launcher", "anim_level in {1, 2}",
    )
    e_coui_blur = add_edge(
        "res:coui_blur_enable", "Resource", "R.bool.coui_blur_enable (true)",
        "ENABLES",
        "beh:coui_base_blur", "Rendering behavior", "COUI base blur branch enabled",
        "research.db:static_findings/F-3.5-02", "res/values/bools.xml -> COUIMaterialStateManager",
        "STATICALLY VERIFIED", "com.android.systemui", "coui_blur_enable==true && is_immersive_theme==false",
    )
    e_texture_missing = add_edge(
        "feat:com.oplus.appcompat.texture_effect.Enable", "Feature declaration", "com.oplus.appcompat.texture_effect.Enable",
        "DISABLES",
        "beh:coui_spotlight_stroke", "Visible effect", "COUI spotlight/caustic/stroke effects disabled",
        "research.db:static_findings/F-3.5-01", "COUIMaterialStateManager.updateState$coui_support_effect_release",
        "STATICALLY VERIFIED", "com.android.systemui", "feature undeclared (false) on RMX3943",
    )
    add_edge(
        "method:com.android.server.notification.NotificationManagerService::<clinit>", "Method", "NotificationManagerService.<clinit>",
        "INFLUENCES",
        "pol:nms_ux_boost", "Performance policy", "IS_LOW_ANIM_LEVEL (binder-thread UX boost)",
        "research.db:static_findings/F-3.3-05", "NotificationManagerService.<clinit>",
        "STATICALLY VERIFIED", "android (system_server)", "anim_level >= 3 -> IS_LOW_ANIM_LEVEL=true (UX boost active at >=3, lost at 1-2? check consumer)",
    )
    add_edge(
        "method:com.android.server.wm.viewcache.OplusViewCacheRusHelper::<clinit>", "Method", "OplusViewCacheRusHelper.<clinit>",
        "INFLUENCES",
        "pol:wm_view_cache", "Performance policy", "OplusViewCacheRusHelper.isDeviceEnableViewCache()",
        "research.db:static_findings/F-3.3-09", "OplusViewCacheRusHelper.isDeviceEnableViewCache()",
        "STATICALLY VERIFIED", "android (system_server)", "anim_level != 1 enables ViewCache check; anim_level == 1 disables",
    )
    add_edge(
        "method:com.android.server.wm.OplusViewSeamlessTransition::isFeatureEnable", "Method", "OplusViewSeamlessTransition.isFeatureEnable",
        "SELECTS",
        "beh:seamless_transition", "Animation behavior", "Seamless transition enabled (<=3) vs disabled (4)",
        "research.db:static_findings/F-3.3-10", "OplusViewSeamlessTransition.isFeatureEnable()",
        "STATICALLY VERIFIED", "android (system_server)", "anim_level <= 3 enabled; anim_level == 4 disabled",
    )
    add_edge(
        "method:com.android.server.wm.GlobalUniRenderRUSHelper::resetOldProp/updateUniRenderFunSwitch", "Method", "GlobalUniRenderRUSHelper",
        "DISABLES",
        "prop:persist.sys.unirender.composeuni.enable", "System property", "persist.sys.unirender.composeuni.enable",
        "research.db:static_findings/F-3.3-14", "GlobalUniRenderRUSHelper",
        "STATICALLY VERIFIED", "android (system_server)", "sys_global_uni_render_list.xml absent -> forced false",
    )

    # Inferred / Strong Evidence edges (clearly separated into inferred-edges.jsonl)
    add_edge(
        "prop:persist.sys.oplus.anim_level", "System property", "persist.sys.oplus.anim_level",
        "INFLUENCES",
        "eff:mixed_mode_visual_defect", "Visible effect", "Mixed-mode visual inconsistency at anim_level=1",
        "research.db:hypothesis_checks/H1", "hypothesis-verification.md (H1: STRONG INFERENCE)",
        "STRONG EVIDENCE", "system", "anim_level=1 with ro.oplus.lightos=true, gauss_blur_disabled=true, windowanimaiton.light=true",
    )
    add_edge(
        "prop:ro.oplus.lightos", "System property", "ro.oplus.lightos",
        "DEPENDS_ON",
        "hw:mt6835_6gb_tier", "Hardware capability", "MT6835 / 6GB RAM class SKU",
        "phase-04-runtime/findings.md:F-4.02", "Phase 04 F-4.02 architectural interpretation",
        "INFERRED", "system", "OEM SKU configuration links LightOS flags to 4/6/8GB profile",
    )
    add_edge(
        "prop:sys.oplus.blur_enable", "System property", "sys.oplus.blur_enable",
        "INFLUENCES",
        "beh:blur_engine_init", "Rendering behavior", "OplusBlurStartable / Blur.initBlur skipped",
        "phase-04-runtime/findings.md:F-4.07", "runtime observation only; no decompiled consumer",
        "HYPOTHESIS", "unknown", "observed =1 at runtime; possible native consumer outside inspected scope",
    )
    add_edge(
        "prop:sys.oplus.live_blur", "System property", "sys.oplus.live_blur",
        "INFLUENCES",
        "beh:blur_engine_init", "Rendering behavior", "OplusBlurStartable / Blur.initBlur skipped",
        "phase-04-runtime/findings.md:F-4.07", "runtime observation only; no decompiled consumer",
        "HYPOTHESIS", "unknown", "observed =1 at runtime; possible native consumer outside inspected scope",
    )
    add_edge(
        "prop:sys.oplus.support_blur", "System property", "sys.oplus.support_blur",
        "INFLUENCES",
        "beh:blur_engine_init", "Rendering behavior", "OplusBlurStartable / Blur.initBlur skipped",
        "phase-04-runtime/findings.md:F-4.07", "runtime observation only; no decompiled consumer",
        "HYPOTHESIS", "unknown", "observed =1 at runtime; possible native consumer outside inspected scope",
    )
    add_edge(
        "prop:ro.oplus.gaussianlevel", "System property", "ro.oplus.gaussianlevel",
        "DEPENDS_ON",
        "hw:mt6835_gpu_class", "Hardware capability", "GPU/SoC blur performance class (MT6835)",
        "phase-03-static-reverse-engineering/dependency-graph.md", "F-3.3-03 / F-3.3-07",
        "INFERRED", "android (framework)", "OEM assigns ro.oplus.gaussianlevel=1 on RMX3943",
    )
    add_edge(
        "method:com.oplusos.systemui.common.util.ScrimUtil::<clinit>", "Method", "ScrimUtil.<clinit>",
        "INFLUENCES",
        "beh:early_wakeup_unserviced", "Rendering behavior", "EarlyWakeupInfo blur wakeup requests with 0 blurred layers",
        "phase-04-runtime/findings.md:F-4.02", "dumpsys SurfaceFlinger (160/160 layers blur=0, EarlyWakeupInfo present)",
        "STRONG EVIDENCE", "com.android.systemui", "SystemUI requests blur wakeup while BlurService is absent",
    )

    # Cross-subsystem CONFLICTS_WITH edges
    conflicts_rows = [
        {
            "conflict_id": "C1",
            "title": "Transparent material fills without live blur",
            "severity": "HIGH",
            "lhs_edge_id": e_scrim_transparent,
            "rhs_edge_id": e_gauss_disables_blur,
            "lhs_mechanism": "ScrimUtil / MaterialColorManager sets transparent fills (0) when anim_level in {1,2} (or 3 outside keyguard)",
            "rhs_mechanism": "com.android.systemui.gauss_blur_disabled=true skips Blur.initBlur(); app_v2.xml disables com.oplus.blur",
            "trigger_condition": "persist.sys.oplus.anim_level <= 2 (or 3 outside keyguard) AND com.android.systemui.gauss_blur_disabled=true",
            "observable_symptom": "Transparent notification cards / scrims with nothing blurred behind them (0/160 SF layers have backgroundBlurRadius>0)",
            "can_fix_via_anim_level": "NO (RHS is AppFeature + app_v2.xml SKU disable)",
            "evidence_level": "STATICALLY VERIFIED",
            "supporting_findings": "F-3.1-03, F-3.1-04, F-3.1-05, F-4.01, F-4.02",
        },
        {
            "conflict_id": "C2",
            "title": "Launcher requests SF realtime blur while framework denies blur support",
            "severity": "HIGH",
            "lhs_edge_id": e_launcher_sfblur,
            "rhs_edge_id": e_fwk_blur_false,
            "lhs_mechanism": "Launcher ui.gdg/OplusDepthController requests SF blur radius when anim_level <= 2 and animationBlurrySwitch=1",
            "rhs_mechanism": "OplusBlurViewUtils.isSupportBlur() returns false because ro.oplus.gaussianlevel=1",
            "trigger_condition": "persist.sys.oplus.anim_level <= 2 AND animationBlurrySwitch=1 AND ro.oplus.gaussianlevel=1",
            "observable_symptom": "Inconsistent blur availability between Launcher requests and framework/WM views",
            "can_fix_via_anim_level": "NO (RHS is ro.oplus.gaussianlevel=1)",
            "evidence_level": "STATICALLY VERIFIED",
            "supporting_findings": "F-3.2-02, F-3.3-03, F-3.3-07",
        },
        {
            "conflict_id": "C3",
            "title": "G2 smooth corners enabled in framework while WindowManager zeroes window corner radius",
            "severity": "MEDIUM",
            "lhs_edge_id": e_fwk_smooth_corner,
            "rhs_edge_id": e_wm_zero_corner,
            "lhs_mechanism": "OplusSmoothRoundedManager / RoundCornerUtil enables G2 smooth corners when anim_level < 3",
            "rhs_mechanism": "OplusWindowAnimationManager.getWindowCornerRadius() returns 0.0f when oplus.software.windowanimaiton.light=true",
            "trigger_condition": "persist.sys.oplus.anim_level < 3 AND oplus.software.windowanimaiton.light=true",
            "observable_symptom": "Rounded app/surface corners paired with square (0.0f) window animation corner geometry",
            "can_fix_via_anim_level": "NO (RHS is oplus.software.windowanimaiton.light)",
            "evidence_level": "STATICALLY VERIFIED",
            "supporting_findings": "F-3.1-09, F-3.3-06, F-3.3-08",
        },
        {
            "conflict_id": "C4",
            "title": "Flagship Launcher spring physics paired with low-end framework window transitions",
            "severity": "HIGH",
            "lhs_edge_id": e_launcher_spring,
            "rhs_edge_id": e_plat_low_anim,
            "lhs_mechanism": "Launcher ta.gdw selects flagship underdamped springs (250/160, d=0.84) at anim_level <= 2",
            "rhs_mechanism": "OplusPlatformLevelUtils.getPlatformAnimationLevel()=1 (ro.oplus.lightos=true, ro.oplus.animationlevel unset) selects _low 162-283 ms transitions",
            "trigger_condition": "persist.sys.oplus.anim_level <= 2 AND ro.oplus.lightos=true AND ro.oplus.animationlevel unset",
            "observable_symptom": "Mismatched Launcher vs WindowManager transition curves, durations, and exit interpolation",
            "can_fix_via_anim_level": "NO (RHS is ro.oplus.lightos + absent ro.oplus.animationlevel)",
            "evidence_level": "STATICALLY VERIFIED",
            "supporting_findings": "F-3.2-04, F-3.3-02, F-3.5-03, H4",
        },
        {
            "conflict_id": "C5",
            "title": "Static blur fallback dropped when live blur is unavailable",
            "severity": "MEDIUM",
            "lhs_edge_id": e_launcher_nostatic,
            "rhs_edge_id": e_gauss_disables_blur,
            "lhs_mechanism": "Launcher stops fading static blur fallback view at anim_level in {1,2} assuming live blur is active",
            "rhs_mechanism": "SystemUI blur engine is skipped (gauss_blur_disabled=true) and com.oplus.blur is absent",
            "trigger_condition": "persist.sys.oplus.anim_level in {1,2} AND com.android.systemui.gauss_blur_disabled=true",
            "observable_symptom": "Missing static blur fallback during transitions where live blur cannot render",
            "can_fix_via_anim_level": "NO (RHS is AppFeature + SKU disable)",
            "evidence_level": "STATICALLY VERIFIED",
            "supporting_findings": "F-3.2-01, F-3.1-05, F-4.02",
        },
        {
            "conflict_id": "C6",
            "title": "COUI material base blur enabled while texture/lighting feature is undeclared",
            "severity": "MEDIUM",
            "lhs_edge_id": e_coui_blur,
            "rhs_edge_id": e_texture_missing,
            "lhs_mechanism": "system_material_blur_enable=1 and coui_blur_enable=true activate COUI base material blur branch",
            "rhs_mechanism": "com.oplus.appcompat.texture_effect.Enable is undeclared (false) and system_material_stroke_enable=0",
            "trigger_condition": "system_material_blur_enable=1 AND coui_blur_enable=true AND texture_effect.Enable absent",
            "observable_symptom": "Base material state enabled without spotlight, caustic shadow, or stroke decorations",
            "can_fix_via_anim_level": "NO (RHS is undeclared AppFeature + Settings.System)",
            "evidence_level": "STATICALLY VERIFIED",
            "supporting_findings": "F-3.5-01, F-3.5-02, H8, H9",
        },
    ]

    for c in conflicts_rows:
        add_edge(
            f"conflict:{c['conflict_id']}:lhs", "Rendering behavior", c["lhs_mechanism"][:80],
            "CONFLICTS_WITH",
            f"conflict:{c['conflict_id']}:rhs", "Rendering behavior", c["rhs_mechanism"][:80],
            f"research.db:static_findings/{c['supporting_findings'].split(',')[0].strip()}",
            f"dependency-graph.md #{c['conflict_id']}",
            c["evidence_level"], "cross-subsystem", c["trigger_condition"],
        )

    # Split verified vs inferred edges
    verified_edges = [e for e in edges if e["edge_tier"] == "verified"]
    inferred_edges = [e for e in edges if e["edge_tier"] != "verified"]

    # ------------------------------------------------------------------
    # 8. Write lightos.db
    # ------------------------------------------------------------------
    if LIGHTOS_DB.exists():
        LIGHTOS_DB.unlink()
    out = sqlite3.connect(LIGHTOS_DB)
    cur = out.cursor()

    cur.executescript(
        """
        CREATE TABLE metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        );

        CREATE TABLE identifiers (
            id TEXT PRIMARY KEY,
            identifier TEXT UNIQUE NOT NULL,
            id_group TEXT NOT NULL,
            config_mechanism TEXT NOT NULL,
            data_type TEXT,
            declaration_location TEXT,
            source_partition TEXT,
            declared_value TEXT,
            runtime_value TEXT,
            default_value TEXT,
            fallback_value TEXT,
            numeric_ordering TEXT,
            boolean_inversion TEXT,
            classification_status TEXT NOT NULL,
            evidence_level TEXT NOT NULL,
            provenance_db TEXT NOT NULL,
            provenance_table TEXT NOT NULL,
            provenance_id TEXT NOT NULL,
            notes TEXT
        );

        CREATE TABLE consumers (
            id TEXT PRIMARY KEY,
            identifier TEXT NOT NULL,
            role TEXT NOT NULL,
            package TEXT NOT NULL,
            artifact_path TEXT NOT NULL,
            class_name TEXT NOT NULL,
            method_name TEXT,
            resolver_api TEXT,
            default_value TEXT,
            caching_behavior TEXT,
            condition_expr TEXT,
            evidence_level TEXT NOT NULL,
            workstream TEXT,
            provenance_db TEXT NOT NULL,
            provenance_table TEXT NOT NULL,
            provenance_id TEXT NOT NULL
        );

        CREATE TABLE conditions (
            id TEXT PRIMARY KEY,
            finding_id TEXT UNIQUE NOT NULL,
            target_symbol TEXT,
            class_name TEXT NOT NULL,
            method_name TEXT,
            method_sig TEXT,
            branch_summary TEXT NOT NULL,
            java_excerpt TEXT,
            smali_excerpt TEXT,
            dex_file TEXT,
            artifact_path TEXT NOT NULL,
            artifact_sha256 TEXT NOT NULL,
            evidence_level TEXT NOT NULL,
            limitations TEXT,
            provenance_db TEXT NOT NULL,
            provenance_table TEXT NOT NULL,
            provenance_id TEXT NOT NULL
        );

        CREATE TABLE dependencies (
            edge_id TEXT PRIMARY KEY,
            src_node_id TEXT NOT NULL,
            src_type TEXT NOT NULL,
            src_label TEXT NOT NULL,
            edge_type TEXT NOT NULL,
            dst_node_id TEXT NOT NULL,
            dst_type TEXT NOT NULL,
            dst_label TEXT NOT NULL,
            evidence_source TEXT NOT NULL,
            source_location TEXT NOT NULL,
            evidence_level TEXT NOT NULL,
            firmware TEXT NOT NULL,
            package TEXT NOT NULL,
            condition TEXT,
            edge_tier TEXT NOT NULL
        );

        CREATE TABLE evidence (
            evidence_id TEXT PRIMARY KEY,
            evidence_kind TEXT NOT NULL,
            subject_id TEXT,
            source_db TEXT NOT NULL,
            source_table TEXT NOT NULL,
            source_ref TEXT,
            artifact_path TEXT,
            sha256 TEXT,
            evidence_level TEXT NOT NULL,
            summary TEXT,
            raw_excerpt TEXT
        );

        CREATE TABLE conflicts (
            conflict_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            severity TEXT NOT NULL,
            lhs_edge_id TEXT NOT NULL,
            rhs_edge_id TEXT NOT NULL,
            lhs_mechanism TEXT NOT NULL,
            rhs_mechanism TEXT NOT NULL,
            trigger_condition TEXT NOT NULL,
            observable_symptom TEXT NOT NULL,
            can_fix_via_anim_level TEXT NOT NULL,
            evidence_level TEXT NOT NULL,
            supporting_findings TEXT NOT NULL
        );
        """
    )

    built_at = datetime.now(timezone.utc).isoformat()
    meta_items = [
        ("schema_version", "05.1.0"),
        ("target_firmware", FIRMWARE_TARGET),
        ("target_device", "realme 14x 5G (RMX3943 / RE6092)"),
        ("device_profile", "GDPR_realme-Light"),
        ("built_at_utc", built_at),
        ("source_coloros17_db", "phase-02-configuration-discovery/database/coloros17.db (read-only)"),
        ("source_research_db", "phase-03-static-reverse-engineering/research.db (read-only)"),
        ("source_evidence_jsonl", "phase-03-static-reverse-engineering/evidence.jsonl (read-only)"),
        ("identifiers_count", str(len(identifiers_rows))),
        ("consumers_count", str(len(consumers_rows))),
        ("conditions_count", str(len(conditions_rows))),
        ("dependencies_count", str(len(edges))),
        ("verified_edges_count", str(len(verified_edges))),
        ("inferred_edges_count", str(len(inferred_edges))),
        ("evidence_count", str(len(evidence_rows))),
        ("conflicts_count", str(len(conflicts_rows))),
    ]
    cur.executemany("INSERT INTO metadata (key, value) VALUES (?, ?)", meta_items)

    cur.executemany(
        """INSERT INTO identifiers VALUES (
            :id, :identifier, :id_group, :config_mechanism, :data_type,
            :declaration_location, :source_partition, :declared_value, :runtime_value,
            :default_value, :fallback_value, :numeric_ordering, :boolean_inversion,
            :classification_status, :evidence_level, :provenance_db, :provenance_table,
            :provenance_id, :notes
        )""",
        identifiers_rows,
    )
    cur.executemany(
        """INSERT INTO consumers VALUES (
            :id, :identifier, :role, :package, :artifact_path, :class_name,
            :method_name, :resolver_api, :default_value, :caching_behavior,
            :condition_expr, :evidence_level, :workstream, :provenance_db,
            :provenance_table, :provenance_id
        )""",
        consumers_rows,
    )
    cur.executemany(
        """INSERT INTO conditions VALUES (
            :id, :finding_id, :target_symbol, :class_name, :method_name,
            :method_sig, :branch_summary, :java_excerpt, :smali_excerpt,
            :dex_file, :artifact_path, :artifact_sha256, :evidence_level,
            :limitations, :provenance_db, :provenance_table, :provenance_id
        )""",
        conditions_rows,
    )
    cur.executemany(
        """INSERT INTO dependencies VALUES (
            :edge_id, :src_node_id, :src_type, :src_label, :edge_type,
            :dst_node_id, :dst_type, :dst_label, :evidence_source,
            :source_location, :evidence_level, :firmware, :package,
            :condition, :edge_tier
        )""",
        edges,
    )
    cur.executemany(
        """INSERT INTO evidence VALUES (
            :evidence_id, :evidence_kind, :subject_id, :source_db,
            :source_table, :source_ref, :artifact_path, :sha256,
            :evidence_level, :summary, :raw_excerpt
        )""",
        evidence_rows,
    )
    cur.executemany(
        """INSERT INTO conflicts VALUES (
            :conflict_id, :title, :severity, :lhs_edge_id, :rhs_edge_id,
            :lhs_mechanism, :rhs_mechanism, :trigger_condition,
            :observable_symptom, :can_fix_via_anim_level, :evidence_level,
            :supporting_findings
        )""",
        conflicts_rows,
    )
    out.commit()

    # Integrity check
    integrity = cur.execute("PRAGMA integrity_check").fetchone()[0]
    out.close()
    c_conn.close()
    r_conn.close()

    # ------------------------------------------------------------------
    # 9. Write JSONL and graph.json exports
    # ------------------------------------------------------------------
    write_jsonl(DB_DIR / "identifiers.jsonl", identifiers_rows)
    write_jsonl(DB_DIR / "consumers.jsonl", consumers_rows)
    write_jsonl(DB_DIR / "conditions.jsonl", conditions_rows)
    write_jsonl(DB_DIR / "dependencies.jsonl", edges)
    write_jsonl(DB_DIR / "evidence.jsonl", evidence_rows)

    write_jsonl(DEP_DIR / "verified-edges.jsonl", verified_edges)
    write_jsonl(DEP_DIR / "inferred-edges.jsonl", inferred_edges)

    graph_payload = {
        "metadata": {
            "schema_version": "05.1.0",
            "target_firmware": FIRMWARE_TARGET,
            "built_at_utc": built_at,
            "node_count": len(nodes),
            "edge_count": len(edges),
            "verified_edge_count": len(verified_edges),
            "inferred_edge_count": len(inferred_edges),
            "conflict_count": len(conflicts_rows),
        },
        "node_types": sorted({n["type"] for n in nodes.values()}),
        "edge_types": sorted({e["edge_type"] for e in edges}),
        "nodes": list(nodes.values()),
        "edges": edges,
    }
    (DEP_DIR / "graph.json").write_text(
        json.dumps(graph_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    print(f"PRAGMA integrity_check: {integrity}")
    print(f"identifiers:    {len(identifiers_rows)}")
    print(f"consumers:      {len(consumers_rows)}")
    print(f"conditions:     {len(conditions_rows)}")
    print(f"dependencies:   {len(edges)}")
    print(f"verified_edges: {len(verified_edges)}")
    print(f"inferred_edges: {len(inferred_edges)}")
    print(f"evidence:       {len(evidence_rows)}")
    print(f"conflicts:      {len(conflicts_rows)}")
    print(f"graph nodes:    {len(nodes)}")


if __name__ == "__main__":
    main()
