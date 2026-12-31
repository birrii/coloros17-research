#!/usr/bin/env python3
"""Blurnie knowledge base generator/validator. JSON is the source of truth."""
import json, os, sys
from collections import Counter, OrderedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JSON_PATH = os.path.join(ROOT, "BLURNIE-KNOWLEDGE-INDEX.json")
MD_PATH = os.path.join(ROOT, "BLURNIE-KNOWLEDGE-CHECKLIST.md")
COMMIT = os.environ.get("BLURNIE_COMMIT", "b0f34b5")
FW = "RMX3943_17.0.0.110(EX01) / RE6092 / EUEX / Android 17 API 37 / GDPR_realme-Light"

SV, PU, NI, BR, BA = "STATICALLY_VERIFIED", "PARTIALLY_UNDERSTOOD", "NOT_INVESTIGATED", "BLOCKED_RUNTIME", "BLOCKED_MISSING_ARTIFACT"
DB, DC, MR, UN = "DIRECT_BYTECODE", "DIRECT_CONFIGURATION", "MULTIPLE_STATIC_REFERENCES", "UNKNOWN"

D = OrderedDict()
D["DEV"] = ("Device classification", "ro.* / oplus.software.* features", [
 ("Device identity", SV, DC, "RMX3943_17.0.0.110(EX01), RE6092, EUEX, API 37."),
 ("Physical RAM classification", SV, DC, "Đọc /proc/meminfo; ro.oplus.4gb_device=false."),
 ("LightOS architecture", SV, DC, "Feature oplus.software.windowanimaiton.light được khai báo."),
 ("SKU selection", PU, MR, "Thư mục my_stock/my_product/my_region quyết định tập cấu hình."),
 ("ro.oplus.lightos", NI, UN, "Chưa xác định reader."),
 ("ro.oplus.lightos.ams", NI, UN, "Chưa xác định reader."),
 ("ro.oplus.os_type", PU, MR, "Phân nhánh LightOS/FullOS ở vài lớp OEM."),
 ("ro.vendor.oplus.config.go", NI, UN, "Không thấy reader trong corpus."),
 ("Platform performance classification", PU, DB, "OplusPlatformLevelUtils cấp level."),
 ("FullOS comparison", PU, MR, "Nhánh FullOS tồn tại nhưng không chạy trên máy."),
 ("Build-time feature selection", SV, DC, "Feature nằm trong hai XML của my_product."),
 ("Runtime capability detection", PU, DB, "hasFeature đọc lúc clinit ⇒ cần restart tiến trình."),
])
D["CFG"] = ("Configuration infrastructure", "framework / SystemUI / oplus-services", [
 ("System properties", SV, DC, "persist.sys.oplus.anim_level=3, ro.oplus.gaussianlevel=1."),
 ("OPlus features", SV, DC, "Đọc qua OplusFeatureConfigManager.hasFeature."),
 ("AppFeatureProvider", SV, DB, "isFeatureSupport(cr, STATIC_COMPONENT, name)."),
 ("Configuration databases", PU, MR, "config_feature.db cấp dữ liệu runtime; chưa đọc trực tiếp."),
 ("app_v2.xml reachability", SV, DB, "Nạp qua quét thư mục /etc/config."),
 ("Priority resolution", PU, MR, "Số nhỏ thắng trong cùng map; chưa kiểm runtime."),
 ("Cross-partition precedence", PU, MR, "my_stock > my_product > my_region."),
 ("Package availability policy", SV, DB, "Disable-list theo RAM/tier (ví dụ com.oplus.blur)."),
 ("Resource overlays", PU, MR, "RRO đổi drawable theo SKU; chưa lập bảng."),
 ("Settings Provider", SV, DC, "system_material_stroke_enable=0."),
 ("Static initialization", SV, DB, "Nhiều cổng đọc trong clinit ⇒ cache suốt tiến trình."),
 ("Runtime refresh", PU, MR, "ContentObserver cập nhật một phần trạng thái material."),
 ("OEM remote configuration", NI, UN, "Chưa xác định kênh cấu hình từ xa."),
 ("Obsolete identifiers (Group F)", SV, DC, "8/8 không có consumer; xác nhận lại trên 9 DEX."),
])
D["LAU"] = ("Launcher animation", "com.android.launcher / com.android.quickstep", [
 ("CustomRectFSpringAnim", SV, DB, "Bảy kênh lò xo cho cử chỉ Home."),
 ("Seven spring channels", SV, DB, "Đã liệt kê đủ 7 kênh."),
 ("ta.gdc parameter table", SV, DB, "Bảng tham số theo tier."),
 ("ta.gdx parameter table", SV, DB, "Bảng tham số cấu hình cao."),
 ("Stiffness and damping", SV, DB, "Giá trị ghi trong spring-channels.csv."),
 ("Initial velocity", PU, DB, "Lấy từ VelocityTracker; ngưỡng kẹp chưa đọc hết."),
 ("Equilibrium thresholds", SV, DB, "Ngưỡng dừng đã ghi."),
 ("Duration scaling", SV, DB, "1.0f vs 0.8f theo feature rlm_c_animation_level."),
 ("P scaling", SV, DB, "P=1 vì feature cấp C vắng mặt."),
 ("Parameter table selection", SV, DB, "Chọn bảng theo P và tier."),
 ("App closing animation", PU, DB, "AppCloseAnimatorCreator đã xác định."),
 ("App opening animation", PU, DB, "Đi qua Shell; Launcher chỉ cấp target."),
 ("Gesture cancellation", PU, MR, "Có nhánh cancel; chưa truy đủ callback."),
 ("Dynamic retargeting", PU, MR, "Có ghi khi retarget; chưa đọc hết."),
 ("Velocity inheritance", NI, UN, "Chưa xác định công thức."),
 ("Rapid relaunch", NI, UN, "Chưa có trace."),
 ("Icon morphing", NI, UN, "Chưa điều tra."),
 ("Folder animation", NI, UN, "Chưa điều tra."),
 ("Widget animation", NI, UN, "Chưa điều tra."),
 ("Wallpaper zoom", PU, MR, "Có kênh trong 7 kênh; biên độ theo tier."),
 ("Wallpaper blur", BA, "INFERRED", "Launcher xin blur qua SF nhưng framework từ chối (C2)."),
])
D["SHL"] = ("WM Shell", "com.android.wm.shell / com.oplus.transition", [
 ("Shell containers", SV, DB, "28 lớp, 47k dòng smali."),
 ("Spring physics", SV, DB, "SpringForce 350, zeta 1.0, minimumVisibleChange 1.3."),
 ("Spring activation", SV, DB, "ENABLE_SPRING_SLIDE_ANIM && !LIGHT_OS_ANIM_LEVEL."),
 ("AdaptiveSmoothShellAnimManager", PU, DB, "Bọc getRoundedCornersIfNeed, chọn animation theo tier."),
 ("OplusShellLightOSTransition", SV, DB, "IS_LIGHTOS = hasFeature(...light) = true."),
 ("Continuous transitions", PU, DB, "ShellContinuousTransitionController 24k dòng."),
 ("Transition registration", PU, DB, "Chưa liệt kê đủ handler."),
 ("DefaultTransitionHandler", SV, DB, "Gọi getRoundedCornersIfNeed tại dòng 5473."),
 ("Remote transition selection", PU, DB, "Chọn theo type; chưa lập bảng."),
 ("LeashManager", SV, DB, "aj/gda giữ map taskId->leash."),
 ("Per-frame writers", PU, MR, "ea/m0 ghi; lb/p1 chưa định danh đầy đủ (U3 mở lại)."),
 ("Live versus snapshot", PU, DB, "Snapshot chỉ cho task pause khi cancel."),
 ("Finish callbacks", SV, DB, "Supplier luôn null ⇒ Shell tự new Transaction."),
 ("Transition merging", PU, MR, "Chưa đọc nhánh xung đột."),
 ("Interrupted transitions", NI, UN, "Chưa điều tra."),
 ("Predictive Back", PU, DB, "LauncherBackAnimationController, khác route Recents."),
 ("Rotation", NI, UN, "Chưa điều tra."),
 ("Split screen", NI, UN, "Chưa điều tra."),
 ("Floating windows", NI, UN, "Chưa điều tra."),
 ("Cross-process synchronization", PU, MR, "Thứ tự ghi leash vs áp start không bảo đảm tĩnh."),
])
D["GEO"] = ("Geometry", "oplus-framework / SystemUI", [
 ("OplusSmoothRoundedManager", SV, DB, "SMOOTH_ON=false ở mức 3."),
 ("SMOOTH_ON predicate", SV, DB, "Phụ thuộc anim_level/weight."),
 ("Zero-radius branch", SV, DB, "getRoundedCornersIfNeed trả 0f dưới IS_LIGHTOS."),
 ("IS_LIGHTOS origin", SV, DC, "Feature windowanimaiton.light trong oplus-feature.xml."),
 ("0x10000 flag", SV, DB, "FLAG_ALLOW_LIGHTOS_CORNER_RADIUS; không nơi nào OR cờ."),
 ("getRoundedCornersIfNeed", SV, DB, "Chuỗi DTH -> AdaptiveSmooth -> OplusAnimationController."),
 ("windowanimaiton.light", SV, DC, "Khai báo (giữ lỗi chính tả OEM)."),
 ("Coordinate transforms", NI, UN, "Chưa lập bảng không gian toạ độ."),
 ("Surface clipping", PU, MR, "Parent clipping có thể thay bán kính."),
 ("Snapshot geometry", NI, UN, "Chưa điều tra."),
 ("Icon continuity", NI, UN, "Chưa điều tra."),
 ("C3 verification", SV, DB, "Xác nhận tĩnh; chưa có frame runtime."),
 ("Popup corners", NI, UN, "Nhánh popup >3 chưa đọc."),
 ("Dynamic radius", NI, UN, "Chưa điều tra."),
])
D["SYS"] = ("SystemUI", "com.android.systemui / com.oplus.systemui", [
 ("MaterialColorManager", SV, DB, "Nguồn màu material."),
 ("Transparent color selection", SV, DB, "level<=2 ⇒ setCurrentMaterialColor(0)."),
 ("ScrimUtil", SV, DB, "isHigh=1, isMiddleOrHigh<=2, isLow>=3, isLightOs=isBP=3, isB=4."),
 ("ScrimController", PU, DB, "refreshBehindDrawable có nhánh tier; chưa đọc hết."),
 ("Notification backgrounds", SV, DB, "Chỉ tint khi alpha>0."),
 ("Control Center backgrounds", SV, DB, "Blur mix bật khi level<=2."),
 ("QS tiles", PU, MR, "apply_light_os_qs_tile=false; nền tile chưa truy hết."),
 ("Brightness slider", NI, UN, "Chưa điều tra."),
 ("Volume slider", PU, DC, "Prop disable_volume_blur=1 nhưng không có consumer."),
 ("Volume panel", NI, UN, "VolumeMaterialCapability chưa đọc."),
 ("Notification expansion", NI, UN, "Chưa điều tra."),
 ("Control Center expansion", NI, UN, "Chưa điều tra."),
 ("Lock screen material", PU, DB, "Nhánh keyguard trong setCurrentColorsByState."),
 ("Dark mode", PU, DB, "QsColorUtil phụ thuộc getWallpaperBlurDisable."),
 ("Dynamic color", PU, DB, "Material3ColorManager.getUxSn."),
 ("Theme compatibility", NI, UN, "isThirdTheme chưa đo."),
 ("Power-saving fallback", PU, DB, "isSuperPowerSaveState ép nhánh trong suốt."),
 ("C1 orphan transparency", SV, DB, "Chuỗi mất nền đã đóng; sửa mệnh đề level 3."),
 ("Final background writers", PU, MR, "Writer mức 3 cho notification-center chưa tìm ra."),
 ("Live Alert", NI, UN, "Chưa điều tra."),
])
D["BLR"] = ("Blur", "blurability / com.oplus.blur", [
 ("Path A", PU, MR, "Chưa phân định đầy đủ."),
 ("Path B", PU, MR, "Chưa phân định."),
 ("Path C", PU, MR, "Chưa phân định."),
 ("Path D", PU, MR, "Chưa phân định."),
 ("ViewBlurProxy", SV, DB, "Ctor thật 5 tham số; 0x18 là mask mặc định Kotlin."),
 ("BlurConfig", PU, DB, "Mang radius, stroke, corner, shadow, mix."),
 ("BlurTypePlatformStatic", PU, DB, "Blur tĩnh cho panel CC."),
 ("StaticBlurManager", NI, UN, "Chưa đọc thân."),
 ("ViewBlurManager", PU, DB, "isKeyguardMaterialColorState + 4 chỗ isBPAnimLevel."),
 ("QSBlurConfigProvider", PU, DB, "Cấp bán kính mặc định."),
 ("Gaussian classification", SV, DB, "Bảng chân trị trong gaussian-truth-table.md."),
 ("Dynamic blur", NI, UN, "persist.sys.oplus.systemui.dynamic_blur=false."),
 ("Static blur", PU, DB, "Chưa đọc pipeline."),
 ("Wallpaper blur", PU, DB, "WallpaperBlurDrawable/Manager tồn tại."),
 ("BlurService lifecycle", NI, UN, "Chưa điều tra."),
 ("Java-to-native boundary", PU, "INFERRED", "Dự kiến ViewBlurProxy -> librenderkit."),
 ("Blur radius", PU, DB, "Lấy từ QSBlurConfigProvider."),
 ("Blur fallback", PU, MR, "BlurTypeNon chưa truy nhánh."),
 ("Cross-window blur", NI, UN, "Chưa điều tra."),
 ("Runtime availability", SV, DC, "gauss_blur_disabled ⇒ blur tắt ở mức feature."),
])
D["GPU"] = ("Native rendering", "librenderkit.so / RenderEngine", [
 ("RenderKit symbols", NI, UN, "Chưa mở binary."),
 ("RenderEngine::blur", NI, UN, "Chỉ có tên hàm."),
 ("Kawase blur", NI, UN, "Chỉ là tên lớp."),
 ("Downsampling", NI, UN, "Chưa có bằng chứng."),
 ("Pass count", NI, UN, "Không suy từ tên."),
 ("Kernel offsets", NI, UN, "Chưa có."),
 ("Framebuffer dimensions", NI, UN, "Chưa có."),
 ("Texture formats", NI, UN, "Chưa có."),
 ("EGL lifecycle", NI, UN, "Chưa có."),
 ("EGL fences", NI, UN, "Chưa có."),
 ("Buffer reuse", NI, UN, "Chưa có."),
 ("Shaders", NI, UN, "Chưa có."),
 ("OEM RenderEngine extensions", NI, UN, "Chưa có."),
 ("Hardware classification", PU, DC, "Mali-G57 MC2, 8GB."),
 ("GPU workload", BR, UN, "Cần đo."),
 ("Mali-G57 compatibility", BR, UN, "Cần đo."),
])
D["MAT"] = ("Liquid Acrylic", "com.coui.appcompat / materialsdk", [
 ("COUI material state", PU, DB, "COUIMaterialStateManager + observer."),
 ("Material classification", PU, MR, "Chưa lập bảng."),
 ("Texture feature", SV, DC, "texture_effect.Enable vắng trên máy."),
 ("Texture implementation", NI, UN, "Chưa điều tra."),
 ("Spotlight", NI, UN, "Chưa điều tra."),
 ("Caustic shadow", NI, UN, "Chưa điều tra."),
 ("Stroke", SV, DC, "system_material_stroke_enable=0."),
 ("Refraction", NI, UN, "Chưa điều tra."),
 ("Dynamic lighting", NI, UN, "Chưa điều tra."),
 ("Dynamic shadows", NI, UN, "Chưa điều tra."),
 ("Glass distortion", NI, UN, "Chưa điều tra."),
 ("Elastic deformation", NI, UN, "Chưa điều tra."),
 ("Material shader", NI, UN, "Chưa điều tra."),
 ("Material transition", NI, UN, "Chưa điều tra."),
 ("Finger-responsive effects", NI, UN, "Chưa điều tra."),
 ("Complete Acrylic pipeline", NI, UN, "Chưa có bằng chứng pipeline đầy đủ."),
])
D["RUN"] = ("Runtime validation", "n/a", [
 ("Baseline", BR, UN, "Cần đo."), ("Animation level comparison", BR, UN, "Cần đo."),
 ("Frame pacing", BR, UN, "Cần FrameTimeline."), ("FrameTimeline", BR, UN, "Cần đo."),
 ("Gesture latency", BR, UN, "Cần đo."), ("GPU cost", BR, UN, "Cần đo."),
 ("CPU overhead", BR, UN, "Cần đo."), ("Memory overhead", BR, UN, "Cần đo."),
 ("Battery", BR, UN, "Cần đo."), ("Thermal", BR, UN, "Cần đo."),
 ("Visual regressions", BR, UN, "Cần so ảnh."), ("Interruption reliability", BR, UN, "Cần đo."),
 ("Backend recovery", BR, UN, "Cần đo."), ("OTA compatibility", BR, UN, "Cần OTA thật."),
 ("Cross-device compatibility", BR, UN, "Cần máy khác."), ("Accessibility", BR, UN, "Cần kiểm thử."),
])
D["BLN"] = ("Blurnie architecture", "n/a", [
 ("K3 capability detection", NI, UN, "Chưa thiết kế."),
 ("Readable fallback contract", PU, MR, "Hợp đồng no-orphan-transparency đã phát biểu."),
 ("Dependency graph", PU, "INFERRED", "tier -> material -> blur -> native."),
 ("Full visual profile", NI, UN, "Chưa định nghĩa."),
 ("Animation coordination", NI, UN, "Chưa thiết kế."),
 ("Rendering coordination", NI, UN, "Chưa thiết kế."),
 ("Configuration lifecycle", PU, MR, "Clinit cache vs observer refresh."),
 ("Compatibility", NI, UN, "Chưa thiết kế."),
 ("Backend fallback", NI, UN, "Chưa thiết kế."),
 ("Recovery", NI, UN, "Chưa thiết kế."),
 ("Diagnostics", NI, UN, "Chưa thiết kế."),
 ("Profile management", NI, UN, "Chưa thiết kế."),
 ("Implementation specification", NI, UN, "Chưa thể viết spec."),
 ("Validation framework", NI, UN, "Chưa thể viết."),
 ("Rewrite readiness", NI, UN, "Chưa sẵn sàng."),
])

READY = {SV: "READY_FOR_DETAILED_DESIGN", "RUNTIME_VERIFIED": "READY_FOR_PROTOTYPE_REVIEW",
         PU: "RESEARCH_REQUIRED", "DISCOVERED": "RESEARCH_REQUIRED", NI: "NOT_READY",
         BA: "NOT_READY", BR: "NOT_READY", "CONTRADICTED": "NOT_READY", "RETIRED": "NOT_READY"}
AVAIL = {SV: "PRESENT", "RUNTIME_VERIFIED": "PRESENT", PU: "PARTIAL", "DISCOVERED": "PARTIAL",
         NI: "UNKNOWN", BA: "ABSENT_FROM_INSPECTED_SCOPE", BR: "EXTERNAL_DEPENDENCY",
         "CONTRADICTED": "PARTIAL", "RETIRED": "UNKNOWN"}


def build():
    out = []
    for dom, (name, pkg, rows) in D.items():
        for i, (title, st, ev, und) in enumerate(rows, 1):
            out.append({
                "id": f"{dom}-{i:02d}", "title": title, "domain": dom, "domain_name": name,
                "research_status": st, "evidence_level": ev,
                "implementation_availability": AVAIL[st],
                "runtime_validation": "NOT_VALIDATED",
                "design_readiness": READY[st], "target_firmware": FW,
                "applicable_packages": pkg, "classes": [], "methods": [], "identifiers": [],
                "dependencies": [], "conflicts": [],
                "source_documents": ["phase-05-6c-framework-systemui/"],
                "evidence_locators": [], "current_understanding": und,
                "known_limitations": "", "remaining_questions": "", "next_investigation": "",
                "first_discovered_phase": "05.x", "last_reviewed_phase": "05.6C-3",
                "last_updated_commit": COMMIT,
            })
    return out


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
    items = build()
    doc = {"schema": 1, "project": "Blurnie", "firmware": FW,
           "generated_by": "tools/blurnie_knowledge.py", "commit": COMMIT,
           "dashboard": dash(items), "items": items}
    json.dump(doc, open(JSON_PATH, "w"), ensure_ascii=False, indent=1)
    d = doc["dashboard"]
    L = ["# Blurnie — Knowledge Checklist\n",
         "> Sinh tự động từ `BLURNIE-KNOWLEDGE-INDEX.json` bằng `python3 tools/blurnie_knowledge.py generate`. Không sửa tay.\n",
         f"**Firmware:** {FW}\n", "## Dashboard\n", "| Chỉ số | Giá trị |", "|---|---|",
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
    for dom, (name, _, rows) in D.items():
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
    for dom, (name, _, _) in D.items():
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
    if len(items) != 184:
        print("FAIL count", len(items)); ok = False
    mand = []
    for dom, n in [("DEV", 12), ("CFG", 14), ("LAU", 21), ("SHL", 20), ("GEO", 14),
                   ("SYS", 20), ("BLR", 20), ("GPU", 16), ("MAT", 16), ("RUN", 16), ("BLN", 15)]:
        mand += [f"{dom}-{i:02d}" for i in range(1, n + 1)]
    miss = [m for m in mand if m not in ids]
    if miss:
        print("FAIL missing", miss[:8]); ok = False
    for i in items:
        for d in i["dependencies"]:
            if d not in ids:
                print("FAIL dep", i["id"], d); ok = False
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
