import struct, sys, zipfile

def strpool(buf, off):
    hdr, = struct.unpack_from("<H", buf, off+2)
    size, = struct.unpack_from("<I", buf, off+4)
    count, = struct.unpack_from("<I", buf, off+8)
    flags, = struct.unpack_from("<I", buf, off+16)
    sstart, = struct.unpack_from("<I", buf, off+20)
    utf8 = bool(flags & (1<<8))
    offs = struct.unpack_from("<%dI" % count, buf, off+hdr)
    base = off + sstart
    out = []
    for o in offs:
        p = base + o
        if utf8:
            n, = struct.unpack_from("<H", buf, p); p += 2
            n2, = struct.unpack_from("<B", buf, p); p += 1 if n & 0x80 else 0
            if n & 0x80:
                n = ((n & 0x7f) << 8) | n2
            out.append(buf[p:p+n].decode("utf-8", "replace"))
        else:
            n, = struct.unpack_from("<H", buf, p); p += 2
            out.append(buf[p:p+n*2].decode("utf-16-le", "replace"))
    return out

def elements(buf):
    t, hsz, size = struct.unpack_from("<HHI", buf, 0)
    pool = None
    i = hsz
    while i < size:
        ct, chs, csz = struct.unpack_from("<HHI", buf, i)
        if csz == 0: break
        if ct == 0x0001:
            pool = strpool(buf, i)
        elif ct == 0x0102 and pool is not None:
            ns_i, name_i, astart, asize, acount = struct.unpack_from("<IIHHH", buf, i+16)
            attrs = {}
            p = i + 16 + astart
            for _ in range(acount):
                ans, an, raw, vsize, res0, dtype, data = struct.unpack_from("<IIIHBBI", buf, p)
                key = pool[an] if an < len(pool) else str(an)
                if dtype == 0x03:
                    val = pool[data] if data < len(pool) else str(data)
                elif dtype in (0x10, 0x11):
                    val = data
                elif dtype == 0x12:
                    val = bool(data)
                elif dtype == 0x01:
                    val = f"@{data:#010x}"
                else:
                    val = data
                attrs[key] = val
                p += 20
            yield pool[name_i] if name_i < len(pool) else "?", attrs
        i += csz

APK = "/workspace/project/magiskboot/dump/oplus__system_ext__oplus-framework-res.apk"
z = zipfile.ZipFile(APK)
names = sorted(n for n in z.namelist() if n.startswith("res/anim") and n.endswith(".xml"))
want = sys.argv[1:] if len(sys.argv) > 1 else None
for n in names:
    if want and not any(w in n for w in want):
        continue
    data = z.read(n)
    try:
        els = list(elements(data))
    except Exception as e:
        print(n, "PARSE-ERR", e); continue
    print("##", n)
    for name, attrs in els:
        keep = {k: v for k, v in attrs.items() if k in ("duration", "interpolator", "startOffset", "valueFrom", "valueTo", "fromAlpha", "toAlpha", "fromXDelta", "toXDelta", "fromYDelta", "toYDelta", "startDelay", "repeatCount", "fillAfter")}
        print("   ", name, keep)
