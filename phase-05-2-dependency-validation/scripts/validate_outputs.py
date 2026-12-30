#!/usr/bin/env python3
"""
Kiểm tra toàn vẹn đầu ra Phase 05.2: SQLite integrity, foreign keys,
khớp số lượng bản ghi giữa DB và JSONL/CSV, JSON/JSONL hợp lệ và chính tả OEM gốc.
"""

from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
from pathlib import Path


def validate(out_dir: Path) -> list[str]:
    errors: list[str] = []
    db_path = out_dir / "database" / "validation.db"
    if not db_path.exists():
        return [f"Thiếu tệp DB: {db_path}"]

    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    cur = conn.cursor()

    integ = cur.execute("PRAGMA integrity_check").fetchone()[0]
    if integ != "ok":
        errors.append(f"PRAGMA integrity_check thất bại: {integ}")

    fk_errs = cur.execute("PRAGMA foreign_key_check").fetchall()
    if fk_errs:
        errors.append(f"PRAGMA foreign_key_check có {len(fk_errs)} lỗi: {fk_errs[:5]}")

    expected_tables = {
        "metadata", "identifiers", "consumer_crosswalk", "claims",
        "evidence", "predicates", "scenarios", "results", "conflicts", "capabilities",
    }
    actual_tables = {r[0] for r in cur.execute("SELECT name FROM sqlite_master WHERE type='table'")}
    missing_tables = expected_tables - actual_tables
    if missing_tables:
        errors.append(f"Thiếu bảng: {sorted(missing_tables)}")

    def tbl_count(name: str) -> int:
        return int(cur.execute(f'SELECT COUNT(*) FROM "{name}"').fetchone()[0])

    # Kiểm tra khớp số lượng DB ↔ JSONL
    jsonl_map = {
        "database/claims.jsonl": "claims",
        "model/predicates.jsonl": "predicates",
        "model/scenarios.jsonl": "scenarios",
        "model/results.jsonl": "scenarios",
    }
    for rel, tbl in jsonl_map.items():
        p = out_dir / rel
        if not p.exists():
            errors.append(f"Thiếu JSONL: {rel}")
            continue
        lines = p.read_text(encoding="utf-8").splitlines()
        for idx, line in enumerate(lines, 1):
            try:
                json.loads(line)
            except json.JSONDecodeError as e:
                errors.append(f"JSONL lỗi cú pháp {rel}:{idx}: {e}")
        if len(lines) != tbl_count(tbl):
            errors.append(f"Lệch số dòng {rel} ({len(lines)}) vs bảng {tbl} ({tbl_count(tbl)})")

    # Kiểm tra khớp số lượng DB ↔ CSV
    csv_map = {
        "database/identifier-review.csv": "identifiers",
        "database/consumer-crosswalk.csv": "consumer_crosswalk",
    }
    for rel, tbl in csv_map.items():
        p = out_dir / rel
        if not p.exists():
            errors.append(f"Thiếu CSV: {rel}")
            continue
        with p.open("r", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        if len(rows) != tbl_count(tbl):
            errors.append(f"Lệch số dòng {rel} ({len(rows)}) vs bảng {tbl} ({tbl_count(tbl)})")

    # Kiểm tra graph-delta.json
    gd_path = out_dir / "dependencies" / "graph-delta.json"
    if not gd_path.exists():
        errors.append("Thiếu dependencies/graph-delta.json")
    else:
        gd = json.loads(gd_path.read_text(encoding="utf-8"))
        for k in ("schema_version", "base_graph", "added_nodes", "added_edges", "edge_annotations"):
            if k not in gd:
                errors.append(f"graph-delta.json thiếu khóa: {k}")

    # Kiểm tra bảo toàn chính tả OEM
    has_win_typo = cur.execute(
        "SELECT COUNT(*) FROM identifiers WHERE identifier = 'oplus.software.windowanimaiton.light'"
    ).fetchone()[0]
    if has_win_typo != 1:
        errors.append("Không tìm thấy tên OEM gốc oplus.software.windowanimaiton.light trong identifiers")

    conn.close()
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description="Kiểm tra đầu ra Phase 05.2.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Thư mục đầu ra phase-05-2-dependency-validation.",
    )
    args = parser.parse_args()
    errs = validate(args.output_dir)
    if errs:
        for e in errs:
            print(f"FAIL: {e}", file=sys.stderr)
        sys.exit(1)
    print(f"PASS: Tất cả kiểm tra toàn vẹn đều đạt tại {args.output_dir}")


if __name__ == "__main__":
    main()
