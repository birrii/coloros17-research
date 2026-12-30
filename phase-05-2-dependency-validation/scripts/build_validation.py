#!/usr/bin/env python3
"""
Xây dựng cơ sở dữ liệu kiểm chứng Phase 05.2 (`database/validation.db`),
các tệp xuất JSONL/CSV, `dependencies/graph-delta.json` và kết quả mô hình logic 3 giá trị.

Chế độ CHỈ ĐỌC đối với `lightos.db`, `research.db`, `coloros17.db` (`?mode=ro`).
Hỗ trợ `--input-root` và `--output-dir` để kiểm thử tính tất định trên thư mục sạch.
Bảo toàn nguyên văn tên OEM: `oplus.software.windowanimaiton.light`, `HIGN_END`.
"""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path
from typing import Any

# Cho phép import evaluate_model cùng thư mục
SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from evaluate_model import PREDICATES, evaluate_all_scenarios, write_jsonl  # noqa: E402

SCHEMA_VERSION = "05.2.0"
FIXED_BUILD_TAG = "RMX3943_17.0.0.110(EX01)"

# Ánh xạ 12 năng lực (§14) với khuyến nghị kỹ thuật duy nhất
CAPABILITIES: list[dict[str, Any]] = [
    {
        "capability_id": "CAP-01",
        "name": "Advanced springs",
        "minimal_prerequisites": ["persist.sys.oplus.anim_level<=2 (Launcher)"],
        "backend": "Launcher ta.gdw / ta.gdx (SpringAnimation)",
        "opaque_fallback": "Không phụ thuộc blur; fallback an toàn về ta.gdc khi anim_level>=3.",
        "subset_minimality": "PROVEN_IN_MODEL (gỡ anim_level<=2 làm P-08 chuyển FALSE)",
        "recommendation": "READY FOR PHASE 05.3 DESIGN",
        "rationale": "Độc lập với BlurService, texture_effect và ro.oplus.lightos; cần tách khỏi system_server để giữ ViewCache/UX boost.",
    },
    {
        "capability_id": "CAP-02",
        "name": "Launch / exit transitions",
        "minimal_prerequisites": ["ro.oplus.lightos=false", "ro.oplus.animationlevel>1", "persist.sys.oplus.anim_level<=2"],
        "backend": "OplusAnimationUtils + Launcher transition",
        "opaque_fallback": "Dùng XML _low (162-283 ms) hiện tại nếu không đổi ro.oplus.lightos.",
        "subset_minimality": "PROVEN_IN_MODEL (P-11 chỉ đổi khi đổi cả P-01)",
        "recommendation": "NEEDS FUTURE RUNTIME OBSERVATION",
        "rationale": "Đổi ro.oplus.lightos có thể tác động thành phần ngoài UI chưa xác minh hết trên RMX3943.",
    },
    {
        "capability_id": "CAP-03",
        "name": "Gesture interruption",
        "minimal_prerequisites": ["persist.sys.oplus.anim_level<=2 (Launcher)", "com.android.launcher.light_weight_os=false"],
        "backend": "Launcher quickstep / AbsAnimation",
        "opaque_fallback": "Giữ đường dẫn light_weight_os stock khi không chắc chắn.",
        "subset_minimality": "PROVISIONAL (chưa có trace bytecode đầy đủ cho HandFollowScene)",
        "recommendation": "NEEDS TARGET ARTIFACT",
        "rationale": "Thiếu APK/DEX OplusLauncher RMX3943 gốc trong repo để kiểm chứng toàn bộ nhánh gián đoạn cử chỉ.",
    },
    {
        "capability_id": "CAP-04",
        "name": "Window corners",
        "minimal_prerequisites": ["persist.sys.oplus.anim_level<3", "oplus.software.windowanimaiton.light=false", "persist.sys.oplus.default_smooth_weight!=200"],
        "backend": "OplusSmoothRoundedManager + OplusWindowAnimationManager",
        "opaque_fallback": "Giữ góc 0.0f đồng nhất ở tier 3/4 để tránh lệch góc (C3).",
        "subset_minimality": "PROVEN_IN_MODEL (thiếu windowanimaiton.light=false giữ P-12=TRUE gây C3)",
        "recommendation": "READY FOR PHASE 05.3 DESIGN",
        "rationale": "Mô hình chỉ rõ xung đột C3 giữa bo góc framework và 0.0f ở WM; cần đồng bộ cả hai phía.",
    },
    {
        "capability_id": "CAP-05",
        "name": "Recents",
        "minimal_prerequisites": ["com.android.launcher.light_weight_os=false", "persist.sys.oplus.anim_level<=2"],
        "backend": "Launcher jj.gdd / OplusQuickstep",
        "opaque_fallback": "Recents light_weight_os stock (250 ms, tắt blur preview).",
        "subset_minimality": "PROVISIONAL (chưa đo chi phí khung hình thực tế trên MT6835)",
        "recommendation": "NEEDS FUTURE RUNTIME OBSERVATION",
        "rationale": "Cần số liệu hiệu năng thực tế và kiểm tra xem Recents có phụ thuộc blur nền hay không.",
    },
    {
        "capability_id": "CAP-06",
        "name": "Folders",
        "minimal_prerequisites": ["com.android.launcher.light_weight_os=false", "persist.sys.oplus.anim_level<=2"],
        "backend": "Launcher folder animation",
        "opaque_fallback": "Nền đặc/bán trong suốt không blur.",
        "subset_minimality": "PROVISIONAL (nhánh chi tiết chưa tách khỏi light_weight_os)",
        "recommendation": "NEEDS TARGET ARTIFACT",
        "rationale": "Cần xác minh mã gốc Launcher xem folder blur có gọi BlurService hay SF blur trực tiếp.",
    },
    {
        "capability_id": "CAP-07",
        "name": "Wallpaper (zoom / blur)",
        "minimal_prerequisites": ["com.android.launcher.light_weight_os=false", "com.oplus.wallpapers.wallpaper_blur>0"],
        "backend": "WallpaperBlurDrawable / Launcher depth",
        "opaque_fallback": "Giữ wallpaper tĩnh không zoom/blur.",
        "subset_minimality": "PROVISIONAL (chưa có consumer Wallpapers APK trong repo)",
        "recommendation": "NEEDS TARGET ARTIFACT",
        "rationale": "Thiếu APK/DEX Wallpapers để xác nhận đường tiêu thụ com.oplus.wallpapers.wallpaper_blur.",
    },
    {
        "capability_id": "CAP-08",
        "name": "Shade (scrim / notification shade)",
        "minimal_prerequisites": ["NOT gauss_blur_disabled", "com.oplus.blur installed & bindable", "persist.sys.oplus.anim_level<=2"],
        "backend": "OplusBlurStartable -> BlurService / ScrimControllerExImp",
        "opaque_fallback": "BẮT BUỘC nền mờ đục/pha màu đọc được ở tier 4 khi blur không xác nhận (tránh C1).",
        "subset_minimality": "PROVEN_IN_MODEL (gỡ P-04 hoặc P-05 làm P-06=FALSE và kích hoạt P-21/C1)",
        "recommendation": "CONTRADICTED ON THIS BUILD",
        "rationale": "Trên RMX3943_17.0.0.110(EX01), app_v2.xml tắt com.oplus.blur (memory=4,6,8) và gauss_blur_disabled tồn tại.",
    },
    {
        "capability_id": "CAP-09",
        "name": "Quick Settings",
        "minimal_prerequisites": ["NOT gauss_blur_disabled", "com.oplus.blur installed & bindable", "com.android.systemui.apply_light_os_qs_tile=false (layout)"],
        "backend": "QSPanelAnimatorManager + ViewBlurManager",
        "opaque_fallback": "Nền đặc QS stock (tier 3/4) giữ đầy đủ độ tương phản chữ.",
        "subset_minimality": "PROVEN_IN_MODEL (QS blur dùng chung P-06)",
        "recommendation": "CONTRADICTED ON THIS BUILD",
        "rationale": "QS blur bị chặn bởi cùng chuỗi gauss_blur_disabled + com.oplus.blur vắng mặt như Shade.",
    },
    {
        "capability_id": "CAP-10",
        "name": "Notification material",
        "minimal_prerequisites": ["NOT gauss_blur_disabled", "com.oplus.blur installed & bindable", "1<=anim_level<=2"],
        "backend": "MaterialColorManager + NotificationMaterialColorExImpl",
        "opaque_fallback": "Màu thẻ đặc (tier 4); tránh transparent color=0 khi P-06!=TRUE.",
        "subset_minimality": "PROVEN_IN_MODEL (P-03 & NOT P-06 => P-21/C1)",
        "recommendation": "CONTRADICTED ON THIS BUILD",
        "rationale": "Mâu thuẫn trực tiếp C1: trong suốt nhưng không có nền blur.",
    },
    {
        "capability_id": "CAP-11",
        "name": "Gaussian blur (system-wide)",
        "minimal_prerequisites": ["ro.oplus.gaussianlevel>1", "ro.surface_flinger.supports_background_blur==1", "NOT gauss_blur_disabled", "com.oplus.blur installed & exported"],
        "backend": "OplusBlurViewUtils + BlurService + SurfaceFlinger",
        "opaque_fallback": "Tắt hoàn toàn blur (BlurTypeNon) và giữ nền đặc.",
        "subset_minimality": "PROVEN_IN_MODEL (gỡ bất kỳ tiền điều kiện nào làm P-02 hoặc P-06 thất bại)",
        "recommendation": "CONTRADICTED ON THIS BUILD",
        "rationale": "Bị khóa đồng thời bởi ro.oplus.gaussianlevel=1, gauss_blur_disabled và app_v2.xml.",
    },
    {
        "capability_id": "CAP-12",
        "name": "COUI lighting (spotlight / caustic / stroke)",
        "minimal_prerequisites": ["com.oplus.appcompat.texture_effect.Enable=true", "system_material_stroke_enable=1", "1<=anim_level<3", "coui_blur_enable=true", "NOT is_immersive_theme"],
        "backend": "COUIMaterialStateManager",
        "opaque_fallback": "Tắt spotlight/caustic/stroke nhưng giữ material base ổn định.",
        "subset_minimality": "PROVEN_IN_MODEL (P-16 yêu cầu cả texture_effect.Enable và stroke_enable=1)",
        "recommendation": "PRESERVE STOCK",
        "rationale": "texture_effect.Enable không khai báo trên RMX3943 và chưa có bằng chứng lợi ích/chi phí GPU trên MT6835.",
    },
]


def ro_connect(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return conn


def classify_evidence_kind(ev_kind_raw: str | None, source_db: str | None) -> str:
    ek = (ev_kind_raw or "").lower()
    if ek in ("static_finding", "tier_semantics_jsonl"):
        return "target_static_code"
    if ek in ("runtime_finding", "runtime_evidence"):
        return "archived_target_runtime"
    if ek == "hypothesis_check":
        return "model_prediction"
    if source_db == "coloros17.db":
        return "target_configuration"
    return "model_prediction"


def review_verdict_for_identifier(row: dict[str, Any]) -> tuple[str, str]:
    status = row.get("classification_status") or ""
    ev = (row.get("evidence_level") or "").upper()
    if status == "ACTIVE_CONSUMER" and ev in ("STATICALLY VERIFIED", "VERIFIED"):
        return ("CONFIRMED", "có consumer xác minh trực tiếp trong mã nguồn tĩnh")
    if status == "NO_CONSUMER_VERIFIED":
        return ("NARROWED", "chỉ xác nhận chưa thấy consumer trong tập trích xuất hiện có")
    if status == "DECLARED_NO_CONSUMER_IN_SCOPE":
        return ("UNRESOLVED", "có khai báo nhưng chưa có consumer xác minh trong phạm vi repo")
    if status == "COMPARATIVE_BUILD_ONLY":
        return ("NARROWED", "chỉ xuất hiện ở bản firmware so sánh, không phải bằng chứng RMX3943")
    return ("UNRESOLVED", "chưa có dữ liệu xác minh trong repo hiện tại")


def export_csv(path: Path, rows: list[dict[str, Any]], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows:
            writer.writerow({k: r.get(k, "") for k in fieldnames})


def build(input_root: Path, output_dir: Path) -> dict[str, int]:
    lightos_db_path = input_root / "phase-05-lightos-architecture" / "database" / "lightos.db"
    graph_json_path = input_root / "phase-05-lightos-architecture" / "dependencies" / "graph.json"
    coloros17_db_path = input_root / "phase-02-configuration-discovery" / "database" / "coloros17.db"

    l_conn = ro_connect(lightos_db_path)
    c_conn = ro_connect(coloros17_db_path)

    base_identifiers = [dict(r) for r in l_conn.execute("SELECT * FROM identifiers ORDER BY id")]
    base_consumers = [dict(r) for r in l_conn.execute("SELECT * FROM consumers ORDER BY id")]
    base_evidence = [dict(r) for r in l_conn.execute("SELECT * FROM evidence ORDER BY evidence_id")]
    base_conflicts = [dict(r) for r in l_conn.execute("SELECT * FROM conflicts ORDER BY conflict_id")]
    base_conditions = [dict(r) for r in l_conn.execute("SELECT * FROM conditions ORDER BY id")]
    base_deps = [dict(r) for r in l_conn.execute("SELECT * FROM dependencies ORDER BY edge_id")]

    mem_occ = c_conn.execute(
        "SELECT value_raw, rel_path, partition FROM occurrences "
        "WHERE entity_name = 'ro.oplus.memory.size' AND build_id = 'RMX3943_C17_EU'"
    ).fetchall()
    mem_val = mem_occ[0]["value_raw"] if mem_occ else "UNKNOWN"
    mem_loc = f"{mem_occ[0]['partition']}:{mem_occ[0]['rel_path']}" if mem_occ else "UNKNOWN"

    l_conn.close()
    c_conn.close()

    # 1. Chuẩn bị identifiers (376 kế thừa + 2 mới kiểm toán ở Phase 05.2)
    identifiers_out: list[dict[str, Any]] = []
    seen_ident_names: set[str] = set()
    for r in base_identifiers:
        verdict, disp = review_verdict_for_identifier(r)
        ev_kind = "target_static_code" if r.get("provenance_db") == "research.db" else (
            "target_configuration" if r.get("provenance_db") == "coloros17.db" else "model_prediction"
        )
        identifiers_out.append(
            {
                "id": r["id"],
                "identifier": r["identifier"],
                "id_group": r["id_group"],
                "config_mechanism": r["config_mechanism"],
                "origin_phase": "05.1",
                "original_confidence": r["evidence_level"],
                "review_verdict": verdict,
                "evidence_kind": ev_kind,
                "classification_status": r["classification_status"],
                "declared_value": r.get("declared_value"),
                "runtime_value": r.get("runtime_value"),
                "disposition": disp,
                "provenance_ref": f"{r['provenance_db']}:{r['provenance_table']}/{r['provenance_id']}",
            }
        )
        seen_ident_names.add(r["identifier"])

    extra_ids = [
        {
            "id": "ID-0377",
            "identifier": "ro.oplus.memory.size",
            "id_group": "Phase 05.2 Audit - RAM/SKU",
            "config_mechanism": "system_property",
            "origin_phase": "05.2",
            "original_confidence": "VERIFIED",
            "review_verdict": "NARROWED",
            "evidence_kind": "target_configuration",
            "classification_status": "DECLARED_NO_CONSUMER_IN_SCOPE",
            "declared_value": mem_val,
            "runtime_value": f"{mem_val} ({mem_loc})",
            "disposition": "prop.txt ghi 8 trong khi Phase 04 F-4.01 ghi '6 GB class'; cả hai đều khớp memory=\"4,6,8\" của app_v2.xml",
            "provenance_ref": f"coloros17.db:occurrences/ro.oplus.memory.size ({mem_loc})",
        },
        {
            "id": "ID-0378",
            "identifier": "com.oplus.blur",
            "id_group": "Phase 05.2 Audit - Package Policy",
            "config_mechanism": "package_policy",
            "origin_phase": "05.2",
            "original_confidence": "VERIFIED",
            "review_verdict": "CONFIRMED",
            "evidence_kind": "archived_target_runtime",
            "classification_status": "ACTIVE_CONSUMER",
            "declared_value": "disabled in /my_stock/etc/config/app_v2.xml (memory=4,6,8)",
            "runtime_value": "absent from PackageManager (F-4.01/F-4.02)",
            "disposition": "bị loại ở app_v2.xml; nguyên nhân kỹ thuật exported=false ở /data/app (F-4.04) vẫn UNRESOLVED do thiếu bytecode PMS",
            "provenance_ref": "research.db:runtime_findings/F-4.01,F-4.04,F-4.05",
        },
    ]
    for ex in extra_ids:
        if ex["identifier"] not in seen_ident_names:
            identifiers_out.append(ex)
            seen_ident_names.add(ex["identifier"])

    # 2. Chuẩn bị evidence (94 kế thừa + 2 mới của Phase 05.2)
    evidence_out: list[dict[str, Any]] = []
    for ev in base_evidence:
        evidence_out.append(
            {
                "evidence_id": ev["evidence_id"],
                "evidence_kind": classify_evidence_kind(ev.get("evidence_kind"), ev.get("source_db")),
                "original_kind": ev.get("evidence_kind"),
                "subject_id": ev.get("subject_id"),
                "source_path": ev.get("artifact_path") or ev.get("source_db"),
                "source_locator": ev.get("source_ref"),
                "sha256": ev.get("sha256"),
                "original_confidence": ev.get("evidence_level"),
                "summary": ev.get("summary"),
            }
        )
    evidence_out.append(
        {
            "evidence_id": "EV-0095",
            "evidence_kind": "target_configuration",
            "original_kind": "phase05_2_audit",
            "subject_id": "ro.oplus.memory.size",
            "source_path": "phase-02-configuration-discovery/database/coloros17.db",
            "source_locator": f"occurrences(RMX3943_C17_EU, {mem_loc})",
            "sha256": None,
            "original_confidence": "VERIFIED",
            "summary": f"ro.oplus.memory.size={mem_val} trong {mem_loc}, lệch mô tả '6 GB class' trong Phase 04 F-4.01.",
        }
    )
    evidence_out.append(
        {
            "evidence_id": "EV-0096",
            "evidence_kind": "model_prediction",
            "original_kind": "phase05_2_k3_model",
            "subject_id": "evaluate_model.py",
            "source_path": "phase-05-2-dependency-validation/scripts/evaluate_model.py",
            "source_locator": "Kleene K3 23 predicates x 15 scenarios",
            "sha256": None,
            "original_confidence": "INFERRED",
            "summary": "Kết quả mô phỏng logic 3 giá trị ngoại tuyến — KHÔNG phải quan sát runtime trên thiết bị.",
        }
    )

    ev_by_subject: dict[str, str] = {}
    for e in evidence_out:
        sid = e.get("subject_id") or ""
        if sid and sid not in ev_by_subject:
            ev_by_subject[sid] = e["evidence_id"]

    # 3. Chuẩn bị consumer_crosswalk (tất cả 63 consumer rows)
    ident_name_to_id = {r["identifier"]: r["id"] for r in identifiers_out}
    consumers_out: list[dict[str, Any]] = []
    for c in base_consumers:
        iid = ident_name_to_id.get(c["identifier"])
        is_none_cls = (c.get("class_name") or "").lower().startswith(("none", "not set"))
        verdict = "NARROWED" if is_none_cls else "CONFIRMED"
        consumers_out.append(
            {
                "crosswalk_id": c["id"],
                "identifier_id": iid,
                "identifier": c["identifier"],
                "role": c["role"],
                "package": c["package"],
                "class_name": c["class_name"],
                "method_name": c.get("method_name"),
                "artifact_path": c["artifact_path"],
                "caching_behavior": c.get("caching_behavior"),
                "original_confidence": c["evidence_level"],
                "review_verdict": verdict,
                "evidence_kind": "target_static_code",
                "provenance_ref": f"{c['provenance_db']}:{c['provenance_table']}/{c['provenance_id']}",
            }
        )

    # 4. Chuẩn bị claims (từ conditions + conflicts + RAM discrepancy + model)
    claims_out: list[dict[str, Any]] = []
    cl_seq = 1
    for cond in base_conditions:
        fid = cond["finding_id"]
        ev_id = ev_by_subject.get(fid, "EV-0001")
        claims_out.append(
            {
                "claim_id": f"CLM-{cl_seq:04d}",
                "subject_id": fid,
                "evidence_id": ev_id,
                "build_identity": FIXED_BUILD_TAG,
                "original_confidence": cond["evidence_level"],
                "review_verdict": "CONFIRMED",
                "evidence_kind": "target_static_code",
                "locator": f"{cond['artifact_path']}::{cond['class_name']}::{cond.get('method_name') or '<unknown>'}",
                "statement": cond["branch_summary"],
                "limitations": cond.get("limitations") or "Chỉ xác minh tĩnh trên bản trích xuất; thực thi runtime phụ thuộc điều kiện biên.",
            }
        )
        cl_seq += 1

    # Thêm các claim phản biện trọng tâm Phase 05.2
    special_claims = [
        ("RAM-DISCREPANCY", "EV-0095", "VERIFIED", "NARROWED", "target_configuration",
         f"coloros17.db:occurrences ({mem_loc})",
         f"ro.oplus.memory.size={mem_val} mâu thuẫn mô tả '6 GB class' ở F-4.01 nhưng cả 6 và 8 đều khớp memory=\"4,6,8\".",
         "Thiếu /proc/meminfo gốc để phân biệt RAM vật lý và phân nhóm OEM."),
        ("F-4.04-REVISIT", ev_by_subject.get("F-4.04", "EV-0001"), "VERIFIED", "NARROWED", "archived_target_runtime",
         "research.db:runtime_findings/F-4.04",
         "Bằng chứng runtime xác nhận exported=false sau khi cài /data/app và SecurityException khi bind; KHÔNG đủ để khẳng định PMS tự viết lại cờ exported.",
         "Thiếu bytecode services.jar / oplus-services.jar xử lý cờ exported cho bản cài không đặc quyền."),
        ("MODEL-K3-C1", "EV-0096", "INFERRED", "CONFIRMED", "model_prediction",
         "evaluate_model.py (S2_anim_level_1, P-21)",
         "Trong mô hình K3 ngoại tuyến, anim_level=1 kết hợp gauss_blur_disabled=true và com.oplus.blur bị tắt dẫn tới P-21=TRUE (C1).",
         "Dự đoán mô hình ngoại tuyến — không thay thế trace runtime."),
    ]
    for subj, eid, orig_c, verd, ekind, loc, stmt, lim in special_claims:
        claims_out.append(
            {
                "claim_id": f"CLM-{cl_seq:04d}",
                "subject_id": subj,
                "evidence_id": eid,
                "build_identity": FIXED_BUILD_TAG,
                "original_confidence": orig_c,
                "review_verdict": verd,
                "evidence_kind": ekind,
                "locator": loc,
                "statement": stmt,
                "limitations": lim,
            }
        )
        cl_seq += 1

    # 5. Đánh giá mô hình logic 3 giá trị
    scenarios, results = evaluate_all_scenarios()

    # 6. Ghi validation.db với foreign keys bật
    db_dir = output_dir / "database"
    dep_dir = output_dir / "dependencies"
    mod_dir = output_dir / "model"
    db_dir.mkdir(parents=True, exist_ok=True)
    dep_dir.mkdir(parents=True, exist_ok=True)
    mod_dir.mkdir(parents=True, exist_ok=True)

    db_path = db_dir / "validation.db"
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA foreign_keys = ON;")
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
            origin_phase TEXT NOT NULL,
            original_confidence TEXT NOT NULL,
            review_verdict TEXT NOT NULL,
            evidence_kind TEXT NOT NULL,
            classification_status TEXT NOT NULL,
            declared_value TEXT,
            runtime_value TEXT,
            disposition TEXT NOT NULL,
            provenance_ref TEXT NOT NULL
        );

        CREATE TABLE evidence (
            evidence_id TEXT PRIMARY KEY,
            evidence_kind TEXT NOT NULL,
            original_kind TEXT,
            subject_id TEXT,
            source_path TEXT,
            source_locator TEXT,
            sha256 TEXT,
            original_confidence TEXT NOT NULL,
            summary TEXT
        );

        CREATE TABLE consumer_crosswalk (
            crosswalk_id TEXT PRIMARY KEY,
            identifier_id TEXT REFERENCES identifiers(id),
            identifier TEXT NOT NULL,
            role TEXT NOT NULL,
            package TEXT NOT NULL,
            class_name TEXT NOT NULL,
            method_name TEXT,
            artifact_path TEXT NOT NULL,
            caching_behavior TEXT,
            original_confidence TEXT NOT NULL,
            review_verdict TEXT NOT NULL,
            evidence_kind TEXT NOT NULL,
            provenance_ref TEXT NOT NULL
        );

        CREATE TABLE claims (
            claim_id TEXT PRIMARY KEY,
            subject_id TEXT NOT NULL,
            evidence_id TEXT NOT NULL REFERENCES evidence(evidence_id),
            build_identity TEXT NOT NULL,
            original_confidence TEXT NOT NULL,
            review_verdict TEXT NOT NULL,
            evidence_kind TEXT NOT NULL,
            locator TEXT NOT NULL,
            statement TEXT NOT NULL,
            limitations TEXT NOT NULL
        );

        CREATE TABLE conflicts (
            conflict_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            severity TEXT NOT NULL,
            original_confidence TEXT NOT NULL,
            review_verdict TEXT NOT NULL,
            evidence_kind TEXT NOT NULL,
            lhs_mechanism TEXT NOT NULL,
            rhs_mechanism TEXT NOT NULL,
            trigger_condition TEXT NOT NULL,
            observable_symptom TEXT NOT NULL,
            supporting_findings TEXT NOT NULL
        );

        CREATE TABLE predicates (
            predicate_id TEXT PRIMARY KEY,
            name TEXT UNIQUE NOT NULL,
            consumer TEXT NOT NULL,
            domain TEXT NOT NULL,
            expression TEXT NOT NULL,
            inputs_json TEXT NOT NULL,
            timing TEXT NOT NULL,
            source_finding TEXT NOT NULL,
            evidence_kind TEXT NOT NULL
        );

        CREATE TABLE scenarios (
            scenario_id TEXT PRIMARY KEY,
            spec_group TEXT NOT NULL,
            description TEXT NOT NULL,
            intervention_boundary TEXT NOT NULL,
            synthetic INTEGER NOT NULL,
            inputs_json TEXT NOT NULL
        );

        CREATE TABLE results (
            scenario_id TEXT NOT NULL REFERENCES scenarios(scenario_id),
            predicate_id TEXT NOT NULL REFERENCES predicates(predicate_id),
            value TEXT NOT NULL CHECK(value IN ('TRUE', 'FALSE', 'UNKNOWN')),
            changed_vs_stock INTEGER NOT NULL,
            PRIMARY KEY (scenario_id, predicate_id)
        );

        CREATE TABLE capabilities (
            capability_id TEXT PRIMARY KEY,
            name TEXT UNIQUE NOT NULL,
            minimal_prerequisites_json TEXT NOT NULL,
            backend TEXT NOT NULL,
            opaque_fallback TEXT NOT NULL,
            subset_minimality TEXT NOT NULL,
            recommendation TEXT NOT NULL CHECK(recommendation IN (
                'READY FOR PHASE 05.3 DESIGN',
                'NEEDS TARGET ARTIFACT',
                'NEEDS FUTURE RUNTIME OBSERVATION',
                'CONTRADICTED ON THIS BUILD',
                'PRESERVE STOCK'
            )),
            rationale TEXT NOT NULL
        );

        CREATE INDEX idx_ident_verdict ON identifiers(review_verdict);
        CREATE INDEX idx_consumer_pkg ON consumer_crosswalk(package);
        CREATE INDEX idx_claims_evidence ON claims(evidence_id);
        CREATE INDEX idx_results_value ON results(value);
        """
    )

    cur.executemany(
        "INSERT INTO identifiers VALUES (:id,:identifier,:id_group,:config_mechanism,:origin_phase,"
        ":original_confidence,:review_verdict,:evidence_kind,:classification_status,:declared_value,"
        ":runtime_value,:disposition,:provenance_ref)",
        identifiers_out,
    )
    cur.executemany(
        "INSERT INTO evidence VALUES (:evidence_id,:evidence_kind,:original_kind,:subject_id,"
        ":source_path,:source_locator,:sha256,:original_confidence,:summary)",
        evidence_out,
    )
    cur.executemany(
        "INSERT INTO consumer_crosswalk VALUES (:crosswalk_id,:identifier_id,:identifier,:role,"
        ":package,:class_name,:method_name,:artifact_path,:caching_behavior,:original_confidence,"
        ":review_verdict,:evidence_kind,:provenance_ref)",
        consumers_out,
    )
    cur.executemany(
        "INSERT INTO claims VALUES (:claim_id,:subject_id,:evidence_id,:build_identity,"
        ":original_confidence,:review_verdict,:evidence_kind,:locator,:statement,:limitations)",
        claims_out,
    )
    for cf in base_conflicts:
        cur.execute(
            "INSERT INTO conflicts VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (
                cf["conflict_id"], cf["title"], cf["severity"], cf["evidence_level"],
                "CONFIRMED", "target_static_code",
                cf["lhs_mechanism"], cf["rhs_mechanism"], cf["trigger_condition"],
                cf["observable_symptom"], cf["supporting_findings"],
            ),
        )
    for p in PREDICATES:
        cur.execute(
            "INSERT INTO predicates VALUES (?,?,?,?,?,?,?,?,?)",
            (
                p["predicate_id"], p["name"], p["consumer"], p["domain"],
                p["expression"], json.dumps(p["inputs"], ensure_ascii=False),
                p["timing"], p["source_finding"], p["evidence_kind"],
            ),
        )
    for sc in scenarios:
        cur.execute(
            "INSERT INTO scenarios VALUES (?,?,?,?,?,?)",
            (
                sc["scenario_id"], sc["spec_group"], sc["description"],
                sc["intervention_boundary"], 1 if sc["synthetic"] else 0,
                json.dumps(sc["inputs"], sort_keys=True, ensure_ascii=False),
            ),
        )
    stock_vals = results[0]["predicate_values"]
    for res in results:
        for pid, val in res["predicate_values"].items():
            cur.execute(
                "INSERT INTO results VALUES (?,?,?,?)",
                (res["scenario_id"], pid, val, 1 if val != stock_vals[pid] else 0),
            )
    for cap in CAPABILITIES:
        cur.execute(
            "INSERT INTO capabilities VALUES (?,?,?,?,?,?,?,?)",
            (
                cap["capability_id"], cap["name"],
                json.dumps(cap["minimal_prerequisites"], ensure_ascii=False),
                cap["backend"], cap["opaque_fallback"], cap["subset_minimality"],
                cap["recommendation"], cap["rationale"],
            ),
        )

    meta_pairs = [
        ("schema_version", SCHEMA_VERSION),
        ("target_build", FIXED_BUILD_TAG),
        ("base_graph_source", "phase-05-lightos-architecture/dependencies/graph.json"),
        ("identifiers_count", str(len(identifiers_out))),
        ("inherited_identifiers_count", str(len(base_identifiers))),
        ("consumer_crosswalk_count", str(len(consumers_out))),
        ("evidence_count", str(len(evidence_out))),
        ("claims_count", str(len(claims_out))),
        ("conflicts_count", str(len(base_conflicts))),
        ("predicates_count", str(len(PREDICATES))),
        ("scenarios_count", str(len(scenarios))),
        ("results_count", str(len(results) * len(PREDICATES))),
        ("capabilities_count", str(len(CAPABILITIES))),
    ]
    cur.executemany("INSERT INTO metadata VALUES (?, ?)", meta_pairs)
    conn.commit()
    conn.close()

    # 7. Xuất JSONL / CSV từ cùng dữ liệu đã kiểm duyệt
    write_jsonl(db_dir / "claims.jsonl", claims_out)
    export_csv(
        db_dir / "identifier-review.csv",
        identifiers_out,
        [
            "id", "identifier", "id_group", "config_mechanism", "origin_phase",
            "original_confidence", "review_verdict", "evidence_kind",
            "classification_status", "declared_value", "runtime_value",
            "disposition", "provenance_ref",
        ],
    )
    export_csv(
        db_dir / "consumer-crosswalk.csv",
        consumers_out,
        [
            "crosswalk_id", "identifier_id", "identifier", "role", "package",
            "class_name", "method_name", "artifact_path", "caching_behavior",
            "original_confidence", "review_verdict", "evidence_kind", "provenance_ref",
        ],
    )
    write_jsonl(mod_dir / "predicates.jsonl", PREDICATES)
    write_jsonl(mod_dir / "scenarios.jsonl", scenarios)
    write_jsonl(mod_dir / "results.jsonl", results)

    # 8. Xuất dependencies/graph-delta.json
    base_graph = json.loads(graph_json_path.read_text(encoding="utf-8"))
    delta_payload = {
        "schema_version": SCHEMA_VERSION,
        "base_graph": {
            "path": "phase-05-lightos-architecture/dependencies/graph.json",
            "node_count": len(base_graph["nodes"]),
            "edge_count": len(base_graph["edges"]),
        },
        "preserved_edge_crosswalk_count": len(base_deps),
        "preserved_edge_ids_sample": [e["edge_id"] for e in base_deps[:10]],
        "added_nodes": [
            {"id": "prop:ro.oplus.memory.size", "type": "System property", "label": f"ro.oplus.memory.size={mem_val} (vs F-4.01 '6 GB class')", "status": "NEW_05_2"},
            {"id": "input:default_smooth_weight", "type": "System property", "label": "persist.sys.oplus.default_smooth_weight (UNKNOWN runtime)", "status": "UNKNOWN_EXPLICIT"},
            {"id": "input:ro.oplus.lightos.ams", "type": "System property", "label": "ro.oplus.lightos.ams (UNKNOWN consumer in repo)", "status": "UNKNOWN_EXPLICIT"},
        ],
        "added_edges": [
            {
                "edge_id": "E-052-001",
                "src": "prop:ro.oplus.memory.size",
                "edge_type": "INFLUENCES",
                "dst": "cfg:/my_stock/etc/config/app_v2.xml",
                "operator": "IN_SET({4,6,8})",
                "phase": "package_scan_boot",
                "scope": "RMX3943 SKU",
                "source_locator": f"coloros17.db:occurrences ({mem_loc})",
                "evidence_kind": "target_configuration",
                "confidence": "NARROWED",
            },
            {
                "edge_id": "E-052-002",
                "src": "method:com.oplus.systemui.notification.color.MaterialColorManager::access$shouldSetTransparentColors",
                "edge_type": "DEPENDS_ON",
                "dst": "eff:transparent_material_fills",
                "operator": "OR(anim_level IN {1,2}, AND(anim_level==3, NOT keyguard))",
                "phase": "systemui_clinit_cached",
                "scope": "com.android.systemui",
                "source_locator": "research.db:static_findings/F-3.1-04",
                "evidence_kind": "target_static_code",
                "confidence": "CONFIRMED",
            },
            {
                "edge_id": "E-052-003",
                "src": "input:default_smooth_weight",
                "edge_type": "DEPENDS_ON",
                "dst": "beh:g2_smooth_corners",
                "operator": "AND(anim_level<3, default_smooth_weight!=200)",
                "phase": "process_clinit_cached",
                "scope": "android (framework)",
                "source_locator": "research.db:static_findings/F-3.1-09,F-3.3-06",
                "evidence_kind": "target_static_code",
                "confidence": "UNRESOLVED",
            },
        ],
        "edge_annotations": [
            {
                "edge_id_ref": cf["lhs_edge_id"],
                "conflict_id": cf["conflict_id"],
                "note": f"Đầu vào trái của xung đột {cf['conflict_id']}: {cf['title']}",
            }
            for cf in base_conflicts
        ],
    }
    (dep_dir / "graph-delta.json").write_text(
        json.dumps(delta_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )

    return {
        "identifiers": len(identifiers_out),
        "consumer_crosswalk": len(consumers_out),
        "evidence": len(evidence_out),
        "claims": len(claims_out),
        "conflicts": len(base_conflicts),
        "predicates": len(PREDICATES),
        "scenarios": len(scenarios),
        "results": len(results) * len(PREDICATES),
        "capabilities": len(CAPABILITIES),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Xây dựng dữ liệu kiểm chứng Phase 05.2.")
    parser.add_argument(
        "--input-root",
        type=Path,
        default=Path(__file__).resolve().parents[2],
        help="Thư mục gốc workspace coloros17-research (chỉ đọc).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Thư mục xuất phase-05-2-dependency-validation.",
    )
    args = parser.parse_args()
    counts = build(args.input_root, args.output_dir)
    for k, v in counts.items():
        print(f"{k}: {v}")


if __name__ == "__main__":
    main()
