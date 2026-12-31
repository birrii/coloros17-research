#!/usr/bin/env python3
"""Blurnie knowledge base renderer/validator.

BLURNIE-KNOWLEDGE-INDEX.json is the source of truth: edit entries there.
Research status and design readiness are independent; readiness is never derived.
"""
import json, os, sys
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "BLURNIE-KNOWLEDGE-INDEX.json")
MD_PATH = os.path.join(ROOT, "BLURNIE-KNOWLEDGE-CHECKLIST.md")
SV, PU, NI = "STATICALLY_VERIFIED", "PARTIALLY_UNDERSTOOD", "NOT_INVESTIGATED"
BR, BA = "BLOCKED_RUNTIME", "BLOCKED_MISSING_ARTIFACT"
DOMAINS = OrderedDict([("DEV", 12), ("CFG", 14), ("LAU", 21), ("SHL", 20), ("GEO", 14),
                       ("SYS", 20), ("BLR", 20), ("GPU", 16), ("MAT", 16), ("RUN", 16), ("BLN", 15)])
READY = "READY_FOR_DETAILED_DESIGN"


def dash(items):
    c = Counter(i["research_status"] for i in items)
    return {"total": len(items), "by_domain": dict(Counter(i["domain"] for i in items)),
            "static_verified": c[SV], "runtime_verified": c["RUNTIME_VERIFIED"],
            "partial": c[PU], "not_investigated": c[NI], "contradicted": c["CONTRADICTED"],
            "blocked_artifact": c[BA], "blocked_runtime": c[BR],
            "design_ready": sum(1 for i in items if i["design_readiness"].startswith("READY")),
            "status_counts": dict(c),
            "evidence_counts": dict(Counter(i["evidence_level"] for i in items)),
            "availability_counts": dict(Counter(i["implementation_availability"] for i in items)),
            "readiness_counts": dict(Counter(i["design_readiness"] for i in items))}


def gen():
    doc = json.load(open(JSON_PATH))
    items = doc["items"]
    doc["dashboard"] = d = dash(items)
    json.dump(doc, open(JSON_PATH, "w"), ensure_ascii=False, indent=1)
    L = ["# Blurnie — Knowledge Checklist\n",
         "> Sinh tự động từ `BLURNIE-KNOWLEDGE-INDEX.json` bằng `python3 tools/blurnie_knowledge.py generate`. Không sửa tay.\n",
         f"**Firmware:** {doc['firmware']}\n", "## Dashboard\n", "| Chỉ số | Giá trị |", "|---|---|",
         f"| Tổng mục tri thức | **{d['total']}** |",
         f"| Đã xác minh tĩnh | {d['static_verified']} |",
         f"| Đã xác minh runtime | {d['runtime_verified']} |",
         f"| Hiểu một phần | {d['partial']} |",
         f"| Chưa điều tra | {d['not_investigated']} |",
         f"| Bị phản bác | {d['contradicted']} |",
         f"| Chặn do thiếu artifact | {d['blocked_artifact']} |",
         f"| Chặn do thiếu runtime | {d['blocked_runtime']} |",
         f"| Sẵn sàng thiết kế chi tiết | {d['design_ready']} |", "",
         "### Theo miền\n", "| Miền | Số mục | Tĩnh | Một phần | Chưa điều tra |", "|---|---|---|---|---|"]
    names = {i["domain"]: i["domain_name"] for i in items}
    for dom, name in names.items():
        sub = [i for i in items if i["domain"] == dom]
        L.append(f"| {dom} — {name} | {len(sub)} | "
                 f"{sum(1 for i in sub if i['research_status']==SV)} | "
                 f"{sum(1 for i in sub if i['research_status']==PU)} | "
                 f"{sum(1 for i in sub if i['research_status']==NI)} |")
    L += ["", "### Phân bố theo chiều độc lập\n",
          "- Trạng thái: `" + json.dumps(d["status_counts"], ensure_ascii=False) + "`",
          "- Mức bằng chứng: `" + json.dumps(d["evidence_counts"], ensure_ascii=False) + "`",
          "- Khả dụng triển khai: `" + json.dumps(d["availability_counts"], ensure_ascii=False) + "`",
          "- Sẵn sàng thiết kế: `" + json.dumps(d["readiness_counts"], ensure_ascii=False) + "`", ""]
    for dom, name in names.items():
        L += [f"### {dom} — {name}\n",
              "| ID | Tiêu đề | Trạng thái | Bằng chứng | Sẵn sàng | Hiểu biết |",
              "|---|---|---|---|---|---|"]
        for i in items:
            if i["domain"] == dom:
                L.append(f"| `{i['id']}` | {i['title']} | {i['research_status']} | "
                         f"{i['evidence_level']} | {i['design_readiness']} | {i['current_understanding']} |")
        L.append("")
    L += ["## Quy trình bảo trì bắt buộc\n",
          "Mỗi phase về sau phải: đọc checklist trước khi bắt đầu; xác định ID bị ảnh hưởng; "
          "rà bằng chứng; cập nhật mục cũ; thêm mục mới; ghi lại kết luận bị sửa hoặc phản bác; "
          "cập nhật phụ thuộc; chạy lại `generate`; chạy `validate`; và đưa phần chênh lệch tri thức "
          "vào báo cáo cuối phase.\n"]
    open(MD_PATH, "w").write("\n".join(L))
    print("generated", len(items))


def validate():
    doc = json.load(open(JSON_PATH))
    items = doc["items"]
    ids = [i["id"] for i in items]
    ok = True
    if len(ids) != len(set(ids)):
        print("FAIL duplicate ids"); ok = False
    mand = []
    for dom, n in DOMAINS.items():
        mand += [f"{dom}-{i:02d}" for i in range(1, n + 1)]
    miss = [m for m in mand if m not in ids]
    if miss:
        print("FAIL missing", miss[:8]); ok = False
    for i in items:
        for d in i["dependencies"]:
            if d not in ids:
                print("FAIL dep", i["id"], d); ok = False
    for i in items:
        if i["research_status"] == SV and not i["evidence_locators"]:
            print("FAIL verified without locator", i["id"]); ok = False
        if i["design_readiness"] == READY and not (
                i.get("readiness_justification") and i["evidence_locators"] and not i["remaining_questions"]):
            print("FAIL unjustified readiness", i["id"]); ok = False
    if doc["dashboard"] != dash(items):
        print("FAIL stale dashboard"); ok = False
    md = open(MD_PATH).read()
    absent = [i for i in ids if f"`{i}`" not in md]
    if absent:
        print("FAIL md missing", absent[:5]); ok = False
    if f"**{len(items)}**" not in md:
        print("FAIL md total"); ok = False
    print("OK" if ok else "FAILED", len(items), "items /", len(mand), "mandatory")
    return 0 if ok else 1


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "generate"
    gen() if cmd == "generate" else sys.exit(validate())
