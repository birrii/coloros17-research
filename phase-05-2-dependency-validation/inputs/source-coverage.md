# Phạm vi Nguồn Bằng chứng & Điểm mù (Source Coverage) — Phase 05.2

**Bối cảnh:** Giai đoạn 05.2 là điều tra **chỉ đọc ngoại tuyến (offline read-only)**. Không truy cập thiết bị trực tiếp, không kết nối ADB, không tải/chạy nhị phân firmware. Ngôn ngữ báo cáo: **Tiếng Việt**, giữ nguyên định danh và chính tả OEM gốc (`oplus.software.windowanimaiton.light`, `HIGN_END`).

---

## 1. Kiểm kê tài liệu nội bộ (có sẵn vs thiếu)

| Nhóm tài liệu | Trạng thái | Chi tiết / Quy mô | Ghi chú giới hạn |
|---|---|---|---|
| `phase-02-configuration-discovery/database/coloros17.db` | **CÓ** | `4,464,640` bytes (`3,757` properties, `1,503` features, `875` configurations, `10,935` occurrences, `290` overlays, `344` packages, `5` firmware_builds) | Không kèm `-wal`/`-shm`. |
| `phase-03-static-reverse-engineering/research.db` | **CÓ** | `4,775,936` bytes (`41` static_findings, `41` property_consumers, `22` feature_consumers, `112` tier_semantics, `10` hypothesis_checks, `7` runtime_findings, `8` runtime_evidence, `496` phase03_artifacts) | Lưu kết quả phân tích tĩnh, **không** kèm APK/JAR/DEX thô. |
| `phase-03-static-reverse-engineering/evidence.jsonl` & báo cáo WS 3.1–3.6 | **CÓ** | Đầy đủ mã băm, tóm tắt nhánh, trích đoạn smali/java rút gọn | Phụ thuộc độ đầy đủ trích đoạn đã lưu ở Phase 03. |
| `phase-04-runtime/` (`findings.md`, `evidence-log.md`, `experiment-plan.md`, `module.md`) | **CÓ** | Phiên runtime 2026-12-30 trên RMX3943 | Lưu kết quả trích xuất; `prop.txt` / `getprop.txt` gốc đầy đủ **không** có mặt trực tiếp trong repo. |
| `phase-05-lightos-architecture/` | **CÓ** | `58` tệp (`lightos.db`, `graph.json`, `7` tệp `.jsonl`, tài liệu báo cáo) | Chỉ đọc. |
| `external_dumps/` (`phase-02-configuration-discovery/source-acquisition/external_dumps/`) | **CÓ** | `CPH2767/` (`266` tệp), `PMX110/` (`249` tệp), `oplus_ossi_dump/` (`190` tệp) | **Chỉ là nhóm so sánh (comparison cohorts)**, không phải bản dựng mục tiêu `RMX3943_17.0.0.110(EX01)`. |
| APK/JAR/DEX thô của `RMX3943_17.0.0.110(EX01)` (`SystemUI.apk`, `OplusLauncher.apk`, `BlurService.apk`, `framework.jar`, `oplus-framework.jar`, `oplus-services.jar`, `services.jar`) | **THIẾU** | Không được kiểm tra vào repository | Không thể tự giải dịch lại bytecode, offset smali, hoặc kiểm tra parser `app_v2.xml` / cơ chế `exported=false` (`F-4.04`). |
| Thư viện gốc (native `.so` / ELF: `surfaceflinger`, `librenderkit.so`, `libdisplayppex.so`, `libgui.so`) | **THIẾU** | Không có trong repository | Không thể kiểm tra độc lập nhánh AOSP QPR2 blur hoặc người đọc thuộc tính native. |
| Bản OTA / ảnh phân vùng gốc `RMX3943_17.0.0.110(EX01)` và `dump/` gốc Phase 03 | **THIẾU** | Không có trong repository | Không thể kiểm tra lại toàn bộ `build.prop` / `my_stock/etc/config/app_v2.xml` nguyên bản ngoài trích đoạn đã lưu. |

---

## 2. Phạm vi tìm kiếm & điểm mù cho cả 8 định danh Group F

Theo nguyên tắc §6: **“không tìm thấy consumer trong corpus này” KHÔNG đồng nghĩa với mã chết, lỗi thời hoặc vô hiệu toàn cục.**

| # | Định danh Group F | Kết quả trong `research.db` / `coloros17.db` | Kết quả trong `external_dumps/` (705 tệp) | Đánh giá trung thực & điểm mù |
|---|---|---|---|---|
| 1 | `sys.oplus.anim_level` | `1` tại runtime (`RMX3943`); `0` consumer, `0` producer trong `property_consumers` | **`0` khớp chính xác** *(chú ý: grep chuỗi con bắt nhầm `persist.sys.oplus.anim_level` trong 3 tệp `build.prop`, đã loại bỏ sau khi kiểm tra dòng)* | **Không có consumer trong corpus được kiểm tra.** Điểm mù: nhị phân native, APK bên thứ ba, hoặc APK không thuộc tập Phase 03. |
| 2 | `sys.oplus.blur.level` | `3` tại runtime (`RMX3943`); `0` consumer, `0` producer | `0` tệp | **Không có consumer trong corpus được kiểm tra.** Điểm mù tương tự. |
| 3 | `sys.oplus.device_level` | `3` tại runtime (`RMX3943`); `0` consumer, `0` producer | `0` tệp | **Không có consumer trong corpus được kiểm tra.** Điểm mù tương tự. |
| 4 | `sys.oplus.high_end_device` | `true` tại runtime (`RMX3943`); `0` consumer, `0` producer | `0` tệp | **Không có consumer trong corpus được kiểm tra.** Điểm mù tương tự. |
| 5 | `debug.renderengine.graphite` | `false` tại runtime (`vendor/build.prop`: `true:66`, `false:262`); `0` consumer trong SF (`F-3.5-05`) | `0` tệp | **Không có consumer trong tập đã giải dịch.** Điểm mù: không có ELF `surfaceflinger` thô để tự tái kiểm tra. |
| 6 | `ro.oplus.display.disable.volume_blur` | `1` tại runtime (`RMX3943`); chỉ là hằng số tại `VolumeFeatureOption:22`, `0` điểm đọc (`F-3.5-05`) | `0` tệp | **Khai báo không có điểm đọc trong corpus.** Điểm mù: các nhị phân/APK ngoài tập Phase 03. |
| 7 | `com.android.systemui.disable_volume_blur` | Khai báo trên `RMX3943` & `OPLUS_OSSI_C15_LIGHT`; hằng số `FeatureOption:60`, `0` điểm đọc (`F-3.5-05`) | `1` tệp: `oplus_ossi_dump/my_product/etc/extension/realme_product_rom_extend_feature_24700.xml` | **Khai báo không có điểm đọc trong corpus.** |
| 8 | `com.android.systemui.qs_deform_enable` | `boolean:true` trên `RMX3943`; `0` điểm đọc (`TileDeformOutlineProvider` chỉ dùng hình học thuần, `F-3.1-13`) | `0` tệp | **Khai báo không có điểm đọc trong corpus.** |

---

## 3. Trạng thái xác minh nguồn công khai (bao gồm Android 17 QPR2 blur)

| Chủ đề / Nguồn | Trạng thái | Chi tiết / Blocker |
|---|---|---|
| **Thay đổi compositor background blur trên Android 17 QPR2 (AOSP)** | **UNRESOLVED (cần kiểm chứng nguồn gốc AOSP + ELF mục tiêu)** | Trong workspace hiện chỉ có ghi chú thứ cấp tại `findings-index.md` dòng 15 (*“deprecated/removed in Android 17 QPR2; Stock RMX3943 still sets `1`”*). **Chưa** có bản chụp/commit AOSP gốc và **không** có nhị phân `surfaceflinger` của RMX3943 trong repo để xác định nhánh AOSP/OEM thực tế. Do đó không được dùng API level 37 để suy diễn nhánh RenderEngine. |
| **Bản dựng công khai đối chứng (`PMX110`, `CPH2767`, `oplus_ossi_dump`)** | **CÓ (ngoại tuyến)** | Có sẵn `705` tệp XML/prop trong `external_dumps/`; luôn giữ tách biệt làm **comparison build**, không nâng lên thành bằng chứng runtime của RMX3943. |
| **Mã nguồn cộng đồng (Blurnie, Matte, What-Color-OS, ONextBox, v.v.)** | **THAM CHIẾU** | Chỉ dùng làm `community report` / đầu mối tìm kiếm, không phải bằng chứng triển khai OEM. |

---

## 4. Hạng mục thiếu hụt thu hẹp nhất làm thay đổi quyết định

1. **Nhỏ nhất & quyết định nhất cho `F-4.04` và `app_v2.xml`:** Tệp `services.jar` / `oplus-services.jar` của đúng bản `RMX3943_17.0.0.110(EX01)` để kiểm tra bytecode bộ phân tích `app_v2.xml` (cách tính bucket `memory="4,6,8"`) và đoạn mã đặt `exported=false` khi cài `/data/app`.
2. **Cho `truth-table` (23 ô `UNKNOWN`):** Smali đầy đủ của `SystemUI.apk` (`VolumeMaterialCapability`, `ShellContinuousTransitionUtils`), `SystemUIPlugin.apk` (`Capsule util a()/b()`, `SpringOverScroller`), `OplusLauncher.apk` (`OverviewState`, `Interpolators`), và `oplus-framework.jar` (`SpringScrollHelper`).
3. **Cho `RenderEngine` / QPR2 blur:** Nhị phân `surfaceflinger` và `dumpsys SurfaceFlinger` gốc có ngữ cảnh cảnh hiển thị (không chỉ đếm `160/160` dòng `backgroundBlurRadius=0`).
