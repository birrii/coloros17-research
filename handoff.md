# Handoff — ColorOS 17 LightOS Research & Future Blurnie Rewrite

> **Cập nhật:** 2026-12-30  
> **Repository:** `https://github.com/birrii/coloros17-research` (local: `/home/antigravity/birrii/coloros17-research`)  
> **Branch / HEAD:** nhánh `main`, đã push `origin/main` (`1f79c09..e13d2b6`). HEAD khi viết handoff: `e13d2b6`; kiểm thực tế bằng `git log -1`. Commit từ đây ký GPG (`CF980DD362511B56`); 12 commit trước đó là **unsigned**.  
> **Trạng thái:** hoàn tất **Phase 01 → 05.6C Part 3**. Chưa viết code Blurnie, hook, preset, hay đảo ngược native. Phase kế: **05.6D.1**.  
> **Nguồn sự thật tri thức:** [`BLURNIE-KNOWLEDGE-INDEX.json`](BLURNIE-KNOWLEDGE-INDEX.json) + [`BLURNIE-KNOWLEDGE-CHECKLIST.md`](BLURNIE-KNOWLEDGE-CHECKLIST.md); sinh bằng `python3 tools/blurnie_knowledge.py generate`, kiểm bằng `validate`.  
> **Chính tả gốc OEM bắt buộc giữ nguyên (KHÔNG tự sửa):** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Mục tiêu dài hạn & Thiết bị đích

**Mục tiêu:** Thiết lập nền tảng kiến trúc dựa trên bằng chứng để viết lại **Blurnie** từ đầu cho ColorOS 17 — theo hướng an toàn, có kiểm tra năng lực 3 giá trị (`TRUE`/`FALSE`/`UNKNOWN`), có fallback đọc được ở mọi khung hình (*"không trong suốt mồ côi"*), và giữ nguyên các tối ưu nền của hệ thống (bộ nhớ, `OSense`, `Athena`, `Hans`/`OFreezer`, `NandSwap`, `FPSGO`/`oiface`, nguồn và nhiệt).

**Thiết bị / Firmware đích (cần tiếp tục đối chiếu khi có artifact mới, không thay bằng model/region khác):**
- Máy: `realme 14x 5G` (`RMX3943`, EU/EEA, `EUEX`)
- Codename: `RE6092`
- SoC: MediaTek Dimensity 6300 (`MT6835`, GPU Arm Mali-G57 MC2)
- Firmware: `RMX3943_17.0.0.110(EX01)` — ColorOS 17 (`V17.0.0`, `ro.build.version.oplus.api=40`, `sub_api=23`, Android 17 / API 37)
- Profile: `GDPR_realme-Light` (`ro.oplus.lightos=true`, `ro.oplus.os_type=light_low`, `ro.vendor.oplus.config.go=true`, `ro.oplus.gaussianlevel=1`, `ro.oplus.animationlevel` unset)
- Root context của chủ sở hữu: `KernelSU-Next` (chỉ là bối cảnh; **các pha vừa qua không dùng ADB/root**)
- Lưu ý RAM (**ĐÃ ĐÓNG `ME-10` ở Phase 05.4**): `cat /proc/meminfo` trả `MemTotal: 7828580 kB` (≈ **7.47 GiB**, lớp **8 GB RAM vật lý**), khớp **`getprop ro.oplus.memory.size` = `8`** (xác nhận trực tiếp qua `su` ở Phase 05.4) và **bác bỏ** ghi chú văn xuôi `"6 GB class"` của Phase 04 `F-4.01`. `SwapTotal: 7864316 kB` / `ZramUsed: 0 kB`. Các `ro.oplus.*` live khác đều khớp 100% baseline (`gaussianlevel=1`, `lightos=true`, `animationlevel` unset, `os_type=light_low`, `image.my_stock.type=GDPR_realme-Light`, `lightos.ams` unset). Cặp `memory="4,6,8"` vẫn khớp `8` nên `com.oplus.blur` vẫn bị PMS loại bỏ (`pm path com.oplus.blur` rỗng ở `anim_level=3`).

---

## 2. Bản đồ Repository & Trạng thái các Phase

| Thư mục | Phase | Vai trò chính | Trạng thái |
|---|---|---|---|
| `README.md`, `findings-index.md`, `sources.md`, `research-log.md`, `architecture/`, `animation/`, `visual-effects/`, `customization/`, `device-capabilities/`, `performance/`, `ecosystem/`, `comparisons/`, `roadmap/` | Phase 01 | Tổng hợp nghiên cứu công khai ban đầu | Hoàn tất (read-only) |
| `phase-02-configuration-discovery/` | Phase 02 | `coloros17.db`, JSONL, đối chiếu `external_dumps/{PMX110, CPH2767, oplus_ossi_dump}` | Hoàn tất (read-only) |
| `phase-03-static-reverse-engineering/` | Phase 03 | `research.db`, `evidence.jsonl`, `workstream-reports/ws3.1..ws3.6`, `root-cause-report.md`, `animation-tier-matrix.md`, `catalogues/` | Hoàn tất (read-only) |
| `phase-04-runtime/` | Phase 04 | Ghi nhận runtime lịch sử (`F-4.01`–`F-4.07`, `evidence-log.md`, `experiment-plan.md`, `modules/coloros17-blur-enable-v1.zip` — **bị dừng trước `Stage 1g`**, xem như artifact lịch sử) | Lịch sử |
| `phase-05-lightos-architecture/` | Phase 05.1 | Kiến trúc phân tầng LightOS, `database/lightos.db`, `dependencies/graph.json`, 10 sơ đồ Mermaid, `animation/truth-table.md`, `blurnie/` (**58 file**) | Đã kiểm toán & push (`29888ce`) |
| `phase-05-2-dependency-validation/` | Phase 05.2 | Kiểm định độc lập, `database/validation.db`, evaluator logic Kleene 3 giá trị, `conflicts-C1-C6.md`, `truth-table-delta.csv`, `blur-path-matrix.csv`, `model/minimal-requirements.md`, **14 điểm hiệu chỉnh Phase 05.1**, test `7/7 OK` (**34 file**) | Đã kiểm toán & push (`29888ce`) |
| `phase-05-3-hybrid-design/` | Phase 05.3 | **Baseline thiết kế hiện hành (chỉ tài liệu, 8 file Markdown):** hợp đồng phát hiện K3, bất biến *"không trong suốt mồ côi"*, đánh giá `CAP-01`, `CAP-04`, ma trận không can thiệp, 13 walkthrough `SC-01`–`SC-13`, quyết định điều hành | Đã kiểm toán & push (`29888ce`) |
| `phase-05-4-owner-observations/` | Phase 05.4 | Bằng chứng runtime mới từ chủ sở hữu: output Termux đóng `ME-10` (8 GB RAM vật lý, `anim_level=3`, `pm path com.oplus.blur` rỗng), 7 giá trị `getprop ro.oplus.*` xác nhận qua `su`, + 2 ảnh đối chứng Control Center (`1–2` vs `3`) | Đã ghi nhận & push |
| `phase-05-6a-workspace-inventory/` | Phase 05.6A | Kiểm kê workspace, ánh xạ artifact ↔ phase, xác minh hash đầu vào | Đã push (`7bc1bb5`) |
| `phase-05-6b-launcher-springs/` | Phase 05.6B | Launcher: bytecode + jadx `CustomRectFSpringAnim`, 7 kênh lò xo, `ta.gdc`/`ta.gdx`, `inputs.csv` | Đã push |
| `phase-05-6c-framework-systemui/` | Phase 05.6C 1–3 | Framework + SystemUI: material matrix, Recents/leash (U3–U5), hình học C3, **kiểm kê đủ 9 DEX**, Group F, bảng chân trị Gaussian, evidence EV-001…EV-035 | Đã push |
| `tools/blurnie_knowledge.py` + `BLURNIE-KNOWLEDGE-*.{md,json}` | Tri thức | Checklist 184 mục (11 miền), 4 chiều độc lập, quy trình bảo trì 10 bước | Đã push |
| `LICENSE`, `.gitignore` | Metadata repo | Giấy phép nội dung **CC BY 4.0** (legal code chính thức, `sha256 9ba9550a…29411`; GitHub nhận diện `CC-BY-4.0`) và bộ lọc rác (firmware thô `*.apk`/`*.jar`/`*.so`, cây `dump/`/`decompiled/`/`resources/`/`smali/`, cache Python, journal SQLite, file OS/editor) — **không** lọc tài liệu, DB đã kiểm toán, ảnh bằng chứng hay module zip | Đã push (`5ffb0ad`) |

**Lưu ý quan trọng về artifact trong repo:** Repo này **KHÔNG** chứa APK/JAR thô của `RMX3943` (không có `OplusLauncher.apk`, `services.jar`, `oplus-services.jar`, `SystemUI` APK, `BlurService.apk`, hay bản dump phân vùng gốc). Chỉ có DB đã trích xuất, index, báo cáo dịch ngược Phase 03.2, log Phase 04, và `external_dumps/` của các máy so sánh (`PMX110`, `CPH2767`, `oplus_ossi_dump`).

---

## 3. Những kết luận kiến trúc đã chốt (KHÔNG cần nghiên cứu lại từ đầu)

### 3.1. LightOS là mô hình lai (`H3 = CONFIRMED`)
- `H1` (một gốc runtime trung tâm): **`CONTRADICTED` toàn cục** (chỉ `NARROWED` bên trong `OplusPlatformLevelUtils` / `AdaptiveSmoothAnimUtils`).
- `H2` (gói cấu hình SKU lúc build/provisioning): **`CONFIRMED`** cho đồng chọn lọc (`app_v2.xml`, `ro.*`, XML `my_product`/`my_stock`), nhưng chỉ `NARROWED` cho runtime.
- `H3` (bộ phân loại runtime dùng chung cùng tồn tại với chính sách độc lập theo SKU, gói, framework, `AppFeature`, app-local): **`CONFIRMED`**.
- `H4` (cache cũ / khởi tạo lệch pha): **`NARROWED`** (cache `<clinit>` cũ khuếch đại lệch pha khi đổi prop và chỉ restart `SystemUI`, nhưng **không** giải thích việc mất blur khi cold boot; lệch RRO bị `CONTRADICTED`).

### 3.2. Chuỗi chặn Blur, SKU & `app_v2.xml`
- `/my_stock/etc/config/app_v2.xml` chứa `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` (duy nhất trên `RMX3943` trong 4 bản build kiểm tra; `PMX110`, `CPH2767`, `oplus_ossi_dump` không có quy tắc này). File `/system_ext/priv-app/BlurService/BlurService.apk` có mặt nhưng không được PMS đăng ký.
- `F-4.04`: khi cài `BlurService.apk` vào `/data/app`, `pm query-services` trả `exported=false` là **`CONFIRMED`**, nhưng quy kết *"PMS tự viết lại `exported=false`"* đã bị thu hẹp thành **`UNRESOLVED`** (chưa có bytecode PMS/OPlus gốc).
- `com.android.systemui.gauss_blur_disabled` (trong `AppFeatureProvider` / `/data/system/config_feature.db`, bảng `app_feature`) khiến `OplusBlurStartable.start()` bỏ qua `Blur.initBlur()`, `ScrimControllerExImp` ép `BlurTypeNon`, và `NotificationMaterialColorExImpl.isSupported()` trả `false` (`NO_BLUR_*`). Việc `ConfigManager.execAppFeatureInit()` có *luôn* ghi đè khi reboot hay không bị thu hẹp về **`UNRESOLVED`**.
- `com.oplus.appcompat.texture_effect.Enable`: **không được khai báo** trên `RMX3943` (5 nơi đọc mặc định `false`) và `system_material_stroke_enable=0` → `CAP-12` (COUI lighting) phải **`PRESERVE STOCK`**.
- **Chỉ Path B bắt buộc `com.oplus.blur`** (`BlurService.apk`/`librenderkit.so`). **Độc lập không cần `com.oplus.blur`:** Path A (`RenderNode.setBackgroundRenderEffect`/`libhwui.so`), Path C (`OplusBlurManager.setBackgroundBlurRadius`/`surfaceflinger`), Path D (`OplusMaterialUtil`), static/cached (`OplusStaticBlurView`, `WallpaperBlurDrawable`), `NO_BLUR_*`.
- **Snapshot `160/160 backgroundBlurRadius=0` (Phase 04):** chỉ chụp ở `anim_level=3` với trạng thái cảnh chưa log đủ — **không** chứng minh trần phần cứng `MT6835` hay kết quả ở `anim_level=1`.

### 3.3. Thang số nghịch đảo & Điểm khởi phát *"trong suốt mồ côi"*
- `persist.sys.oplus.anim_level`: thang **giảm dần** (`1`=A+/`HIGN_END`, `2`=A/`MID_END`, `3`=B+/`LOW_END`, `4`=B/`ULTRA_LOW_END`; stock `4`, snapshot live `3`).
- `ro.oplus.animationlevel` / `getPlatformAnimationLevel()` và `ro.oplus.gaussianlevel`: thang **tăng dần đảo ngược** (`1`=LOW). `ro.oplus.lightos=true` + `ro.oplus.animationlevel` unset → `getPlatformAnimationLevel()==1` cố định → `OplusAnimationUtils` ép transition `_low` (`283/162/183 ms`, thoát `linear`). `ro.oplus.gaussianlevel=1` → `OplusBlurViewUtils.isSupportBlur()` luôn `false`.
- `InternalPopupWindowExtImpl.shouldUseSmoothCorner()` có điều kiện đảo ngược `> 3` (chỉ bật ở `anim_level=4`), ngược với `OplusSmoothRoundedManager`/`RoundCornerUtil` (`< 3`).
- **Điểm đầu tiên gây *"trong suốt mồ côi"* ở `anim_level=1`:** `MaterialColorManager.access$shouldSetTransparentColors()` kết hợp `ScrimControllerExImp.refreshBehindDrawable()` ngay sau `ScrimUtil.<clinit>` ghi màu fill=`0` và nhả `WallpaperBlurDrawable` mà **không** kiểm tra `gauss_blur_disabled` hay khả dụng của `com.oplus.blur`.
- **Tác dụng phụ ngoài UI ở `anim_level=1/2`:** `OplusViewCacheRusHelper` tắt `ViewCache` duy nhất ở mức `1`; `NotificationManagerService.IS_LOW_ANIM_LEVEL` mất `OplusUIFirstManager` UX binder boost ở `1`/`2`; `DimmerExtImpl` mất bỏ qua dim trên starting surface ở `1`/`2`.

### 3.4. Phán quyết Phase 05.3 (§9) — Baseline hiện hành
Xem chi tiết tại `phase-05-3-hybrid-design/reports/decision.md`:

| Hạng mục | Verdict chính thức | Lý do chính |
|---|---|---|
| **`CAP-01` (Advanced springs — Launcher app-close / home-return)** | **`DEFER FOR SPECIFIC EVIDENCE`** | Thiếu bytecode đầy đủ của `CustomRectFSpringAnim`, `ta.gdc`, `ta.gdx`, và tất cả caller của `ui.gdc.gdb()` (`OplusLauncher.apk` SHA-256 `5b18a28993d5eacc89610fbb46dfd53aa298bbc14f3aa75746e7d35be24c11ff`); chưa xác minh `ta.gdx` bất biến hay trạng thái chia sẻ; tạo xung đột **`C4`** với `_low` (`183 ms` linear exit / Recents `250 ms`). |
| **`CAP-04` (Window corners)** | **`DEFER FOR SPECIFIC EVIDENCE`** | Cổng WM duy nhất được biết là cờ toàn cục `oplus.software.windowanimaiton.light` (tác động mọi cửa sổ, rotation, back-color); thiếu cổng cục bộ theo transition và hợp đồng đồng bộ liên tiến trình (`C3`). |
| **`CAP-01 + CAP-04` kết hợp** | **`DEFER FOR SPECIFIC EVIDENCE`** | Không có cạnh phụ thuộc giữa hai năng lực, nhưng ghép lại phát sinh đồng thời **`C4` + `C3`**. |
| **`CAP-12` (COUI lighting)** | **`PRESERVE STOCK`** | `texture_effect.Enable` không khai báo và `system_material_stroke_enable=0`. |
| **Live blur (`CAP-08`–`CAP-11`) & chuyển đổi LightOS toàn cục** | Ngoài phạm vi | Không được thiết kế/kích hoạt trước khi đóng đủ bằng chứng runtime & artifact gốc. |

---

### 3.5. Phase 05.6C — bốn kết luận mới đã chốt (tĩnh)

- **Mất nền mức 1–2 = một dòng gán màu 0, không phải blur hỏng.** `anim_level <= 2` → `ScrimUtil.isMiddleOrHighAnimLevel` → `shouldSetTransparentColors` → `setCurrentMaterialColor(0)`; `NotificationBackgroundViewExtImp` chỉ tint khi `Color.alpha > 0`; lớp thay thế bị `com.android.systemui.gauss_blur_disabled` tắt.
- **U5 đóng:** `setFinishTransactionSupplier` **không có caller** trong cả 9 DEX SystemUI ⇒ supplier luôn `null` ⇒ Shell luôn `new SurfaceControl$Transaction()`.
- **U4 một phần:** snapshot chỉ lấy cho task bị pause khi huỷ (`TaskSnapshotManager.takeTaskSnapshot` → `IRecentsAnimationRunner.onAnimationCanceled(int[], TaskSnapshot[])`); route vuốt liên tục không chụp snapshot trong Shell.
- **C3 đóng ở mức chuỗi quyết định:** `IS_LIGHTOS = hasFeature("oplus.software.windowanimaiton.light")` = **true** trên máy; `FLAG_ALLOW_LIGHTOS_CORNER_RADIUS` (`0x10000`) **không nơi nào được OR** ⇒ `getRoundedCornersIfNeed` trả **0f** cho mọi transition thường. Chưa có frame chứng minh.
- **`0x18` không phải cờ render:** `ViewBlurProxy` có constructor thật 5 tham số; bản 4 tham số là synthetic của Kotlin default args (`and-int/lit8`), `0x18` = mask mặc định.
- **Group F 8/8 giữ nguyên** trên corpus đầy đủ; `"sys.oplus.anim_level"` chính xác = 0 lần (16 khớp là `persist.sys.oplus.anim_level`).

## 4. Số liệu chuẩn & 14 Hiệu chỉnh Phase 05.1 (KHÔNG dùng lại số cũ sai!)

Dùng **`phase-05-2-dependency-validation/`** làm nguồn chuẩn (`database/validation.db` đã kiểm toán `PRAGMA integrity_check=ok`, `PRAGMA foreign_key_check=[]`):
- `identifiers`: **378** (`376` từ Phase 05.1 + `ro.oplus.memory.size`, `com.oplus.blur`).
- Seed bắt buộc Groups A–F: **`72`** (80 bullet → 2 trùng A/B & A/C → 78 chuỗi → trừ 6 classification literals = **`72`**, 0 seed bị rơi). **KHÔNG dùng số `69` cũ của Phase 05.1.**
- `consumer_crosswalk`: **63** dòng (`41` property + `22` feature), nhưng chỉ bao phủ **`39` ID phân biệt** (`51` cặp `class.method`). **KHÔNG đồng nhất `63` dòng với `63` ID.**
- `evidence`: **96** | `claims`: **44** | `conflicts`: **6** (`C1`–`C6`: `C1`/`C3`/`C4` = `CONFIRMED`; `C2`/`C5`/`C6` = `NARROWED` sau khi sửa lỗi `E-0084`, `E-0086`, `E-0090`, `E-0091`/`E-0092`).
- `animation/truth-table-delta.csv`: **344** dòng (`43 × 8`) — `287 CONFIRMED`, `34 NARROWED`, `22 UNRESOLVED`, `1 CONTRADICTED` (`TT-14__missing_empty_invalid`). Thực tế có **`23` token `UNKNOWN` gốc** (**KHÔNG phải `21`**; sót `TT-14__missing_empty_invalid` và `TT-15__2`).
- `model`: **23** predicate Kleene K3, **15** scenario (bao phủ 8 nhóm §13), **345** kết quả (`15 × 23`).
- `capabilities` (§14): **12** năng lực (`2 READY FOR PHASE 05.3 DESIGN`, `2 NEEDS FUTURE RUNTIME OBSERVATION`, `3 NEEDS TARGET ARTIFACT`, `4 CONTRADICTED ON THIS BUILD`, `1 PRESERVE STOCK`).
- Group F: **8/8** chưa tìm thấy consumer trong corpus hiện có (đã loại dương tính giả substring `sys.oplus.anim_level` khớp `persist.sys.oplus.anim_level`).
- Chi tiết toàn bộ 14 hiệu chỉnh: `phase-05-2-dependency-validation/reports/phase-05-1-corrections.md`.

---

## 5. Tài liệu bắt buộc đọc đầu tiên cho Agent mới

1. `phase-05-3-hybrid-design/reports/decision.md` — phán quyết hiện hành & bước kế tiếp.
2. `phase-05-3-hybrid-design/README.md` — bản đồ 8 tệp Phase 05.3 & 15 SHA-256 kiểm chứng.
3. `phase-05-3-hybrid-design/capabilities/CAP-01-springs.md` & `capabilities/CAP-04-corners.md`.
4. `phase-05-3-hybrid-design/contracts/capability-detection.md` & `contracts/no-orphan-transparency.md`.
5. `phase-05-3-hybrid-design/review/non-interference.md` & `review/scenarios.md`.
6. `phase-05-2-dependency-validation/reports/missing-evidence.md` — danh sách đầy đủ `ME-01`–`ME-15`.
7. `phase-05-2-dependency-validation/reports/phase-05-1-corrections.md` & `dependencies/conflicts-C1-C6.md`.

*(Có thể dùng `python3 -m unittest discover -s phase-05-2-dependency-validation/tests -v` và `python3 phase-05-2-dependency-validation/scripts/validate_outputs.py` để kiểm tra lại mô hình K3 ngoại tuyến nếu cần — cả hai hiện PASS.)*

---

## 6. Ranh giới an toàn / Điều cấm (trừ khi chủ sở hữu cấp quyền mới tường minh)

- **Không** tự ý sửa các tệp thuộc Phase 01–05.3 (tất cả đều đã kiểm toán và commit tại `29888ce`). Tạo thư mục mới cho pha kế tiếp.
- **Không** kết nối thiết bị/ADB, không chạy `Stage 1g`, không `setprop`/`resetprop`, không sửa `config_feature.db`, không cài/gỡ module hay flash firmware.
- **Không** chạy nhị phân firmware trích xuất, không sửa/patch APK/JAR/DEX.
- **Không** bắt đầu code Blurnie, hook, script hay preset trước khi đóng đủ bằng chứng chặn cho năng lực tương ứng.
- **Không** bịa đặt số dòng, thân hàm, kết quả đo hay tự chấm điểm `PASS` cho bằng chứng còn thiếu/walkthrough chưa chạy.
- **Luôn** bảo toàn `oplus.software.windowanimaiton.light` và `HIGN_END`, gắn nhãn mức bằng chứng rõ ràng, và viết báo cáo kỹ thuật bằng **tiếng Việt**.
- **Luôn** giữ nguyên (`PRESERVE STOCK`): `OSense 3.00`, `Athena`, `Hans`/`OFreezer`, `NandSwap`, `FPSGO`/`oiface`, `iopgp_v2`, `hmbird.manager.enable=0`, chính sách nguồn và nhiệt.

---

## 7. Việc tiếp theo cụ thể (Next Bounded Task)

> Các ưu tiên cũ (`CAP-01`, `CAP-04`, `ME-01`–`ME-15`) đã **đóng hoặc thay thế**: `CAP-01` xong ở 05.6B (jadx + bytecode Launcher), `CAP-04` được trả lời ở 05.6C-3 bằng chuỗi `getRoundedCornersIfNeed` + cờ `0x10000`, `ME-03` đóng một phần (Group F).

### Ưu tiên 1 — Phase 05.6D.1: kiến trúc blur phía Java (chỉ đọc, không mở binary)
Điểm vào: `ViewBlurProxy` (không phải `RenderEngine::blur`), vì blur bị chặn **trước** compositor.
1. `BlurConfig`: bán kính nào được truyền khi `isGaussBlurDisabled = true`? Có nhánh rẽ không?
2. `BlurTypePlatformStatic` + `StaticBlurManager`: ảnh tĩnh lấy từ đâu (WallpaperBlurManager? SurfaceControl capture?)
3. `ViewBlurProxy` gọi JNI trực tiếp hay đi qua `RenderEffect` của framework?
4. `BlurService` / `OplusBlurStartable.start()` — thân hàm và điều kiện khởi tạo.
5. `QSBlurConfigProvider.getDefaultBlurRadius()` trả giá trị nào trên tier 3.

### Ưu tiên 2 — Đóng ba khoảng trống tĩnh còn lại (cùng corpus, không cần máy)
- `NotificationMaterialColorExImpl.isSupported()` + các nhánh `NO_BLUR_*` — **writer màu notification-center ở mức 3 chưa được xác định**, đây là gap lớn nhất của SYS.
- `SepQSTileResInteractor.startHighLightTileBackgroundCollection` — nguồn nền tile QS.
- `AdaptiveSmoothShellAnimManager:1924` — nghĩa của `p3`/`p4` và việc ghi `setCornerRadius(0f)`.
- Route vuốt thường: `TaskViewSimulator`/`TransformParams` trong jadx Launcher (U3 per-frame).

### Ưu tiên 3 — Chỉ khi được ủy quyền runtime
Đo RUN-01…RUN-16 (frame pacing, latency, GPU cost, thermal) và chụp frame chứng minh C3. Không thực hiện trong phase này.

### Điều kiện để bắt đầu viết code Blurnie
Giữ nguyên như cũ: chỉ mở thiết kế chi tiết khi (1) năng lực đạt `READY_FOR_DETAILED_DESIGN` trong checklist, (2) mọi vị từ K3 không còn `UNKNOWN` mâu thuẫn, (3) có hợp đồng fallback đọc được ở cấp khung hình.

## 8. Giấy phép & quy ước commit

- **Nội dung nghiên cứu** (Markdown, DB trích xuất, JSONL/CSV, script kiểm định, ảnh bằng chứng): **CC BY 4.0** — xem [`LICENSE`](LICENSE) (legal code chính thức, `sha256 9ba9550ad48438d0836ddab3da480b3b69ffa0aac7b7878b5a0039e7ab429411`), © 2026 `birrii`. Khi dùng lại phải ghi công theo Section 3(a): tên tác giả, liên kết repository, liên kết giấy phép, ghi rõ nếu sửa đổi.
- **Ngoại lệ:** APK/JAR, nhị phân firmware, dump phân vùng và tài sản bên thứ ba (OPPO / realme / OnePlus / MediaTek, các dự án trong [`sources.md`](sources.md)) **không** thuộc phạm vi giấy phép này.
- **`.gitignore`** lọc firmware thô và cây giải mã (`dump/`, `decompiled/`, `resources/`, `smali/`, `*.apk`, `*.jar`, `*.so`, …), cache Python, journal SQLite (`*.db-wal`/`-shm`/`-journal`), file OS/editor. **Không** lọc tài liệu, `*.db` đã kiểm toán, ảnh bằng chứng hay `phase-04-runtime/modules/*.zip`.
- **Commit:** ký GPG bắt buộc (`commit.gpgsign=true`, key `6E54F75AC3A45A00966C5AD8B4562BE3CFDFE85F`, GitHub báo `verified`), push qua SSH (`git@github.com:birrii/coloros17-research.git`), nhánh `main`.
