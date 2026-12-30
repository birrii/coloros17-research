import hashlib
import os
import subprocess
import sys

ROOT = os.path.abspath('.')
P3 = os.path.join(ROOT, 'coloros17-research', 'phase-03-static-reverse-engineering')
DB = os.path.join(P3, 'research.db')
SQLITE = os.path.join(ROOT, 'tools', 'sqlite3.exe')
JADX = os.path.join(ROOT, 'tools', 'jadx-1.5.7', 'bin', 'jadx.bat')
BAKSMALI = os.path.join(ROOT, 'tools', 'baksmali-3.0.10-fat-release.jar')

def get_sha(local_rel):
    p = subprocess.run([SQLITE, DB, f"SELECT sha256 FROM phase03_artifacts WHERE local_path='{local_rel}';"],
                       text=True, capture_output=True)
    sha = p.stdout.strip()
    if not sha:
        h = hashlib.sha256(open(local_rel, 'rb').read()).hexdigest()
        return h
    return sha

def decompile_apk_or_jar(local_rel, tag, no_res=True):
    sha = get_sha(local_rel)
    short = sha[:12]
    out_dir = os.path.join(P3, 'decompiled', f"{short}__{tag}")
    marker = os.path.join(out_dir, '.done')
    if os.path.exists(marker):
        print(f"[CACHE HIT] {local_rel} -> {out_dir}")
        return out_dir
    os.makedirs(out_dir, exist_ok=True)
    src_dir = os.path.join(out_dir, 'sources')
    cmd = [JADX, '-ds', src_dir, '-j', '4', '--comments-level', 'warn', '--show-bad-code']
    if no_res:
        cmd.append('--no-res')
    else:
        cmd.extend(['-dr', os.path.join(out_dir, 'resources')])
    cmd.append(os.path.join(ROOT, local_rel))
    env = os.environ.copy()
    env['JAVA_OPTS'] = '-Xmx6g'
    print(f"[JADX START] {local_rel} -> {out_dir}", flush=True)
    p = subprocess.run(cmd, env=env, text=True, capture_output=True, encoding='utf-8', errors='replace')
    with open(os.path.join(out_dir, 'jadx.log'), 'w', encoding='utf-8') as f:
        f.write(p.stdout + '\n===STDERR===\n' + p.stderr)
    # Mark done if sources/ exists and has files
    java_count = sum(len(fs) for _, _, fs in os.walk(src_dir)) if os.path.exists(src_dir) else 0
    if java_count > 0:
        open(marker, 'w').write(f"rc={p.returncode}\nfiles={java_count}\nsha256={sha}\n")
        rel_out = os.path.relpath(out_dir, ROOT).replace('\\', '/')
        subprocess.run([SQLITE, DB, f"UPDATE phase03_artifacts SET decompile_dir='{rel_out}' WHERE sha256='{sha}';"])
    print(f"[JADX DONE] rc={p.returncode} files={java_count} -> {out_dir}", flush=True)
    return out_dir

if __name__ == '__main__':
    for arg in sys.argv[1:]:
        rel, tag = arg.split('|', 1)
        decompile_apk_or_jar(rel, tag, no_res=True)
