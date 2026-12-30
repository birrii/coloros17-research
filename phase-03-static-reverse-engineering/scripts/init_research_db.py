import json
import os
import subprocess

DB = r'coloros17-research\phase-03-static-reverse-engineering\research.db'
SQLITE = r'tools\sqlite3.exe'
MANIFEST = r'dump\metadata\manifest.json'

schema_sql = """
CREATE TABLE IF NOT EXISTS phase03_artifacts (
    artifact_id INTEGER PRIMARY KEY AUTOINCREMENT,
    local_path TEXT UNIQUE NOT NULL,
    device_path TEXT NOT NULL,
    category TEXT NOT NULL,
    package_name TEXT,
    partition TEXT,
    file_size INTEGER,
    sha256 TEXT NOT NULL,
    decompile_dir TEXT,
    smali_dir TEXT,
    resource_dir TEXT
);

CREATE TABLE IF NOT EXISTS static_findings (
    finding_id TEXT PRIMARY KEY,
    workstream TEXT NOT NULL,
    artifact_path TEXT NOT NULL,
    artifact_sha256 TEXT NOT NULL,
    dex_file TEXT,
    class_name TEXT NOT NULL,
    method_name TEXT,
    method_sig TEXT,
    target_symbol TEXT,
    branch_summary TEXT NOT NULL,
    java_excerpt TEXT,
    smali_excerpt TEXT,
    confidence TEXT NOT NULL,
    limitations TEXT
);

CREATE TABLE IF NOT EXISTS property_consumers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    prop_name TEXT NOT NULL,
    role TEXT NOT NULL, -- consumer / producer / bridge
    workstream TEXT NOT NULL,
    artifact_path TEXT NOT NULL,
    class_name TEXT NOT NULL,
    method_name TEXT,
    default_value TEXT,
    caching_behavior TEXT,
    condition_expr TEXT,
    confidence TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS feature_consumers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    feature_name TEXT NOT NULL,
    resolver_api TEXT,
    workstream TEXT NOT NULL,
    artifact_path TEXT NOT NULL,
    class_name TEXT NOT NULL,
    method_name TEXT,
    default_value TEXT,
    caching_behavior TEXT,
    precedence_note TEXT,
    confidence TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS tier_semantics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    component TEXT NOT NULL,
    tier_value INTEGER NOT NULL,
    property_or_gate TEXT NOT NULL,
    effective_behavior TEXT NOT NULL,
    companion_reqs TEXT,
    class_name TEXT,
    method_name TEXT,
    confidence TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS hypothesis_checks (
    hyp_id INTEGER PRIMARY KEY,
    question TEXT NOT NULL,
    verdict TEXT NOT NULL, -- STATICALLY VERIFIED / STRONG INFERENCE / UNVERIFIED / REFUTED
    evidence_summary TEXT NOT NULL,
    supporting_findings TEXT
);
"""

p = subprocess.run([SQLITE, DB], input=schema_sql, text=True, capture_output=True)
assert p.returncode == 0, p.stderr

with open(MANIFEST, encoding='utf-8') as f:
    m = json.load(f)

inserts = ["BEGIN;"]
for r in m['artifacts']:
    lp = r['local_destination_path'].replace("'", "''")
    dp = r['original_device_path'].replace("'", "''")
    cat = r['category'].replace("'", "''")
    pkg = ("'" + r['package_name'].replace("'", "''") + "'") if r.get('package_name') else "NULL"
    part = r['source_partition'].replace("'", "''")
    sz = int(r['file_size'])
    sha = r['sha256'].replace("'", "''")
    inserts.append(
        f"INSERT OR IGNORE INTO phase03_artifacts(local_path,device_path,category,package_name,partition,file_size,sha256) "
        f"VALUES('{lp}','{dp}','{cat}',{pkg},'{part}',{sz},'{sha}');"
    )
inserts.append("COMMIT;")
p2 = subprocess.run([SQLITE, DB], input='\n'.join(inserts), text=True, capture_output=True)
assert p2.returncode == 0, p2.stderr

p3 = subprocess.run([SQLITE, DB, "SELECT category, COUNT(*) FROM phase03_artifacts GROUP BY category;"], text=True, capture_output=True)
print(p3.stdout)
