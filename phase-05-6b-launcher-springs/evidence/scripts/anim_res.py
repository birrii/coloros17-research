import sys, zipfile, re
sys.path.insert(0, "/workspace/project/magiskboot/coloros17-research/phase-03-static-reverse-engineering/scripts")
from overlay_inventory import parse_axml
APK = "/workspace/project/magiskboot/dump/oplus__system_ext__oplus-framework-res.apk"
z = zipfile.ZipFile(APK)
names = [n for n in z.namelist() if n.startswith("res/anim") and n.endswith(".xml")]
print("anim xml count:", len(names))
# android attr resource ids
DURATION_ATTR = 0x01010095
INTERP_ATTR = 0x0101009b
out=[]
for n in sorted(names):
    try:
        root = parse_axml(z.read(n))
    except Exception as e:
        continue
    txt = json_dump = None
    # parse_axml returns dict; we need elements with attrs; fallback: scan raw for attr ids
    data = z.read(n)
    # crude: find attribute values of duration (int) by scanning typed values following attr id
    durs = []
    i = 0
    while True:
        i = data.find(b"\x08\x00\x00\x01", i)  # attribute ext type
        if i < 0: break
        i += 4
        break
    out.append(n)
print("\n".join(out[:80]))
