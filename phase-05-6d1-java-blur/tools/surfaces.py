#!/usr/bin/env python3
"""Sinh data/blur-surfaces.csv từ xref.db (xem index.py). Cổng = tham chiếu tĩnh trong cùng lớp, không chứng minh luồng điều khiển."""
import csv, re, sqlite3, sys

db = sqlite3.connect(sys.argv[1])
GATES = {'isGaussBlurDisabled': 'gauss', 'isBPAnimLevel': 'BP(3)', 'isBAnimLevel': 'B(4)',
         'isLowGaussianLevel': 'low(>=3)', 'isHighGaussianLevel': 'high(1)', 'isMiddleGaussianLevel': 'mid(2)',
         'isMiddleOrHighAnimLevel': '<=2', 'isLightOsGaussianLevel': 'lightos(3)',
         'isSuperPowerSaveState': 'superpowersave', 'isWallpaperBlurDisable': 'wallpaperDisable'}
callers = db.execute("""select distinct k.tag, k.name from ref r join mth m on m.id=r.m join cls k on k.id=m.cls
    where r.kind='invoke' and (r.target like '%/ViewBlurProxy;->setBlurType(%'
    or r.target like '%/ViewBlurProxy;-><init>(%') and k.name not like '%/ViewBlurProxy;'""").fetchall()
with open(sys.argv[2], 'w', newline='') as f:
    w = csv.writer(f, lineterminator='\n')
    w.writerow(['dex', 'class', 'blur_types', 'gates'])
    for tag, name in sorted(callers, key=lambda x: x[1]):
        outer = name[:-1].split('$')[0]
        refs = [t for (t,) in db.execute("""select r.target from ref r join mth m on m.id=r.m join cls k on k.id=m.cls
            where k.name=? or k.name glob ?""", (outer + ';', outer + '$*'))]
        types = sorted({m.group(1) for t in refs for m in [re.search(r'BlurType\$BlurType(\w+);', t)] if m})
        gates = sorted({label for t in refs for key, label in GATES.items() if re.search(r'[>:]' + key + r'\b|->' + key, t)})
        w.writerow([tag, name[1:-1].replace('/', '.'), ' '.join(types), ' '.join(gates)])
