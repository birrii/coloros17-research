#!/usr/bin/env python3
"""Phase 03.2 / WS 3.5 — RRO overlay inventory from binary AndroidManifest.xml.

Reads every APK in dump/, parses res/xml-based binary AndroidManifest.xml (AXML),
and extracts <manifest package> plus <overlay targetPackage/priority/isStatic/category>
when present. Merges activation state from dump/config/overlay_list.txt.

Outputs:
  catalogues/overlays.json   (machine readable)
  catalogues/overlays.md     (markdown table for the report)

Usage: python3 overlay_inventory.py [dump_dir] [out_dir]
"""
import json
import os
import re
import struct
import sys
import zipfile

RES_STRING_POOL_TYPE = 0x0001
RES_XML_TYPE = 0x0003
RES_XML_START_ELEMENT_TYPE = 0x0102
RES_XML_RESOURCE_MAP_TYPE = 0x0180
UTF8_FLAG = 1 << 8
TYPE_STRING = 0x03
TYPE_INT_DEC = 0x10
TYPE_INT_HEX = 0x11
TYPE_INT_BOOLEAN = 0x12


def _decode_pool(buf, off):
    header_size, = struct.unpack_from("<H", buf, off + 2)
    size, = struct.unpack_from("<I", buf, off + 4)
    count, = struct.unpack_from("<I", buf, off + 8)
    flags, = struct.unpack_from("<I", buf, off + 16)
    strings_start, = struct.unpack_from("<I", buf, off + 20)
    utf8 = bool(flags & UTF8_FLAG)
    offsets = struct.unpack_from("<%dI" % count, buf, off + header_size)
    base = off + strings_start
    out = []
    for o in offsets:
        p = base + o
        if utf8:
            # utf16 length (varint), then utf8 byte length (varint)
            n = buf[p]
            p += 1
            if n & 0x80:
                p += 1
            n = buf[p]
            p += 1
            if n & 0x80:
                n = ((n & 0x7F) << 8) | buf[p]
                p += 1
            out.append(buf[p:p + n].decode("utf-8", "replace"))
        else:
            n, = struct.unpack_from("<H", buf, p)
            p += 2
            if n & 0x8000:
                n = ((n & 0x7FFF) << 16) | struct.unpack_from("<H", buf, p)[0]
                p += 2
            out.append(buf[p:p + n * 2].decode("utf-16-le", "replace"))
    return out, off + size


def parse_axml(buf):
    """Return {element_name: {attr_name: value}} for the first occurrence of each tag."""
    if len(buf) < 8 or struct.unpack_from("<H", buf, 0)[0] != RES_XML_TYPE:
        raise ValueError("not AXML")
    strings = []
    res_map = []
    tags = {}
    off = struct.unpack_from("<H", buf, 2)[0]
    total = struct.unpack_from("<I", buf, 4)[0]
    while off < total:
        ctype, hsize, csize = struct.unpack_from("<HHI", buf, off)
        if csize == 0:
            break
        if ctype == RES_STRING_POOL_TYPE:
            strings, _ = _decode_pool(buf, off)
        elif ctype == RES_XML_RESOURCE_MAP_TYPE:
            n = (csize - hsize) // 4
            res_map = list(struct.unpack_from("<%dI" % n, buf, off + hsize))
        elif ctype == RES_XML_START_ELEMENT_TYPE:
            ext = off + hsize
            ns, name_idx, attr_start, attr_size, attr_count = struct.unpack_from("<IIHHH", buf, ext)
            name = strings[name_idx] if name_idx < len(strings) else "?"
            attrs = {}
            for i in range(attr_count):
                a = ext + attr_start + i * attr_size
                _ans, aname, raw, _vsize, _res0, dtype, data = struct.unpack_from("<IIIHBBI", buf, a)
                key = strings[aname] if aname < len(strings) else ("res0x%04x" % (res_map[aname] if aname < len(res_map) else 0))
                if dtype == TYPE_STRING:
                    val = strings[data] if data < len(strings) else None
                elif dtype == TYPE_INT_BOOLEAN:
                    val = bool(data)
                elif dtype == TYPE_INT_HEX:
                    val = "0x%x" % data
                elif dtype == TYPE_INT_DEC:
                    val = data
                else:
                    val = data
                attrs[key] = val
            tags.setdefault(name, attrs)
        off += csize
    return tags


def manifest_info(apk_path):
    try:
        with zipfile.ZipFile(apk_path) as z:
            raw = z.read("AndroidManifest.xml")
            has_arsc = "resources.arsc" in z.namelist()
    except Exception as e:  # unreadable / not a zip
        return {"error": str(e)}
    try:
        tags = parse_axml(raw)
    except Exception as e:
        return {"error": "axml: %s" % e}
    man = tags.get("manifest", {})
    ov = tags.get("overlay", {})
    return {
        "package": man.get("package"),
        "targetPackage": ov.get("targetPackage"),
        "priority": ov.get("priority"),
        "isStatic": ov.get("isStatic"),
        "category": ov.get("category"),
        "has_resources": has_arsc,
    }


def load_overlay_states(cfg):
    states = {}
    order = []
    cur = None
    for line in open(cfg, encoding="utf-8", errors="replace"):
        s = line.rstrip("\n")
        if not s.strip():
            continue
        m = re.match(r"^\[(x| )\]\s+(\S+)$", s)
        if m:
            states[m.group(2)] = "ENABLED" if m.group(1) == "x" else "DISABLED"
            cur = None
            continue
        m = re.match(r"^---\s+(\S+)$", s)
        if m:
            states[m.group(1)] = "NOT_INSTALLED"
            cur = None
            continue
        cur = s.strip()
        order.append(cur)
    return states, order


def main():
    dump = sys.argv[1] if len(sys.argv) > 1 else "dump"
    out = sys.argv[2] if len(sys.argv) > 2 else "."
    cfg = os.path.join(dump, "config", "overlay_list.txt")
    states, target_order = load_overlay_states(cfg) if os.path.exists(cfg) else ({}, [])

    rows = []
    for name in sorted(os.listdir(dump)):
        if not name.endswith(".apk"):
            continue
        path = os.path.join(dump, name)
        info = manifest_info(path)
        info["file"] = name
        info["size"] = os.path.getsize(path)
        pkg = info.get("package")
        info["state"] = states.get(pkg, "UNLISTED") if pkg else "UNLISTED"
        info["is_rro"] = bool(info.get("targetPackage"))
        rows.append(info)

    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "overlays.json"), "w", encoding="utf-8") as f:
        json.dump({"overlays": rows, "overlay_list_order": target_order}, f, indent=1)

    rros = [r for r in rows if r["is_rro"]]
    by_target = {}
    for r in rros:
        by_target.setdefault(r.get("targetPackage") or "?", []).append(r)
    summary = {
        "apk_total": len(rows),
        "rro_total": len(rros),
        "non_rro": len(rows) - len(rros),
        "enabled": sum(1 for r in rros if r["state"] == "ENABLED"),
        "disabled": sum(1 for r in rros if r["state"] == "DISABLED"),
        "not_installed": sum(1 for r in rros if r["state"] == "NOT_INSTALLED"),
        "unlisted": sum(1 for r in rros if r["state"] == "UNLISTED"),
        "parse_errors": [r["file"] for r in rows if r.get("error")],
        "targets": {k: len(v) for k, v in sorted(by_target.items(), key=lambda kv: -len(kv[1]))},
    }
    print(json.dumps(summary, indent=1))

    md = os.path.join(out, "overlays.md")
    with open(md, "w", encoding="utf-8") as f:
        f.write("# WS 3.5 — RRO overlay inventory (parsed from AndroidManifest.xml)\n\n")
        f.write("| # | Overlay package | Target | Priority | Static | State | APK |\n")
        f.write("|---|---|---|---|---|---|---|\n")
        for i, r in enumerate(sorted(rros, key=lambda x: (x.get("targetPackage") or "", x.get("package") or "")), 1):
            f.write("| %d | `%s` | `%s` | %s | %s | %s | `%s` |\n" % (
                i, r.get("package"), r.get("targetPackage"), r.get("priority"),
                r.get("isStatic"), r["state"], r["file"]))
    print("wrote", md)


if __name__ == "__main__":
    main()
