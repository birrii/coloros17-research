# Tóm tắt điều hành (Executive Summary) — Phase 05.2

> **Giai đoạn:** Phase 05.2 — ColorOS 17 LightOS Dependency Resolution & Capability Validation  
> **Đối tượng:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), hồ sơ `GDPR_realme-Light`, SoC `MT6835` (Dimensity 6300, Mali-G57 MC2)  
> **Chế độ:** Chỉ đọc, kiểm định ngoại tuyến trên bằng chứng sẵn có — **không** triển khai, kích hoạt hay chạy `Stage 1g` (§18).  
> **Chính tả OEM gốc được giữ nguyên:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Số liệu kiểm định cốt lõi (`database/validation.db`)

- `identifiers`: **378** (`376` kế thừa Phase 05.1 + `2` bổ sung kiểm toán: `ro.oplus.memory.size`, `com.oplus.blur`).
- `consumer_crosswalk`: **63** dòng (`41` property + `22` feature; nhưng chỉ bao phủ **`39` định danh phân biệt**, `51` cặp `class.method`).
- `evidence`: **96** (`94` kế thừa + `EV-0095` kiểm toán RAM + `EV-0096` mô hình K3 ngoại tuyến).
- `claims`: **44** (giữ nguyên `original_confidence`, bổ sung `review_verdict` và `evidence_kind`).
- `conflicts`: **6** (`C1`–`C6`, bảo toàn ID gốc).
- `predicates`: **23** (logic 3 giá trị Kleene `TRUE`/`FALSE`/`UNKNOWN`).
- `scenarios`: **15** (bao phủ đủ **8 nhóm §13**), sinh **345** kết quả (`15 × 23`).
- `capabilities`: **12** (§14): `2` `READY FOR PHASE 05.3 DESIGN`, `2` `NEEDS FUTURE RUNTIME OBSERVATION`, `3` `NEEDS TARGET ARTIFACT`, `4` `CONTRADICTED ON THIS BUILD`, `1` `PRESERVE STOCK`.
- `inputs/manifest.jsonl`: **57** bản ghi SHA-256 (WAL/SHM = `false` trên cả 3 DB SQLite gốc).
- `animation/truth-table-delta.csv`: **344** dòng (`43 × 8`) — `287 CONFIRMED`, `34 NARROWED`, `22 UNRESOLVED`, `1 CONTRADICTED`.
- `rendering/blur-path-matrix.csv`: **9** bề mặt (`S01`–`S09`), **9** cột.
- Kiểm thử & tính tất định: `tests/test_validation.py` **7/7 OK**; rebuild sạch khớp **100% SHA-256** trên cả 7 tệp export và **10/10 bảng SQLite** khớp từng dòng.

---

## 2. Trả lời đầy đủ 12 câu hỏi bàn giao (§19, đúng thứ tự)

1. **LightOS là gốc runtime, gói build-time, mô hình lai hay chưa rõ theo từng hệ thống con?**  
   **Mô hình lai (`H3 = CONFIRMED`)**. `H1` (một gốc runtime trung tâm) bị **`CONTRADICTED` ở cấp toàn cục** (chỉ `NARROWED` bên trong `OplusPlatformLevelUtils` / `AdaptiveSmoothAnimUtils`). `H2` **`CONFIRMED` cho đồng chọn lọc SKU lúc build/provisioning** (`app_v2.xml`, `ro.*`, XML `my_product`/`my_stock`), nhưng chỉ `NARROWED` cho runtime. `H4` **`NARROWED`** (cache `<clinit>` cũ khuếch đại lệch pha lúc chạy, **không** giải thích việc vắng blur khi cold boot; giả thuyết lệch RRO bị `CONTRADICTED`). Riêng `ro.oplus.lightos.ams` không có dữ liệu trong repo (**`UNRESOLVED`**).

2. **Những quyết định UI nào sẽ thay đổi theo thay đổi phân loại và những quyết định nào vẫn độc lập?**  
   - **Thay đổi theo `persist.sys.oplus.anim_level`:** `MaterialColorManager`, `ScrimControllerExImp`, `RenderNode.setBackgroundRenderEffect`, `COUIMaterialStateManager.isLowAnimationLevel()`, `OplusSmoothRoundedManager`/`RoundCornerUtil`, Launcher `ui.gdg`/`ui.gdc` (`ta.gdx` vs `ta.gdc`), `AdaptiveSmoothAnimUtils`, `OplusViewSeamlessTransition`, `VolumeMaterialCapability`, `QSPanelAnimatorManager`, `SpringScrollHelper`, `InternalPopupWindowExtImpl`.  
   - **Vẫn độc lập hoàn toàn:** `com.oplus.blur` trong `app_v2.xml`, `com.android.systemui.gauss_blur_disabled`, `ro.oplus.gaussianlevel=1` (`OplusBlurViewUtils.isSupportBlur()=false`), `ro.oplus.lightos=true` / `ro.oplus.animationlevel` (`OplusAnimationUtils` `_low` 283/162/183 ms), `oplus.software.windowanimaiton.light` (`0.0f`), `com.android.launcher.light_weight_os`, `com.oplus.appcompat.texture_effect.Enable` (chưa khai báo), và `TileDeformOutlineProvider` (`qs_deform_enable` là cờ mồi).

3. **Quyết định nào đầu tiên cho phép độ trong suốt mà không có fallback hình ảnh được bảo đảm?**  
   **`MaterialColorManager.access$shouldSetTransparentColors()` kết hợp với `ScrimControllerExImp.refreshBehindDrawable()`** ngay sau khi `ScrimUtil.<clinit>` nạp `persist.sys.oplus.anim_level=1` mà **không** kiểm tra `gauss_blur_disabled` hay trạng thái khả dụng của `com.oplus.blur`. Hệ quả là ghi màu vật liệu về `0` (trong suốt) và thả bỏ `WallpaperBlurDrawable` trước khi có backend blur được xác nhận.

4. **Đường render nào chứng minh được là cần `BlurService` (`com.oplus.blur`)? Đường nào hoạt động độc lập?**  
   - **Bắt buộc `com.oplus.blur`:** **Chỉ Path B** (`BlurService.apk` / `librenderkit.so` → offscreen `ScreenCapture` + Kawase 1/16 → `ContinuousBlurDrawable` / `PlatformBlurHelper` qua `Blur.initBlur()`).  
   - **Độc lập (không cần `com.oplus.blur`):** **Path A** (`RenderNode.setBackgroundRenderEffect` → `libhwui.so`), **Path C** (`OplusBlurManager.setBackgroundBlurRadius` → `surfaceflinger` / `librenderengineextimpl.so`), **Path D** (`OplusMaterialUtil`), static/cached (`OplusStaticBlurView`, `WallpaperBlurDrawable`), và `NO_BLUR_*`.  
   - **Chưa rõ (`UNRESOLVED`):** backend thực tế của `OplusViewSeamlessTransition` A+ blur và phần thân `BlurUtils.isMaterialBlurJumpSupported`.

5. **Bằng chứng hiện có xác lập được gì về chọn RAM, loại trừ gói và trạng thái `exported`?**  
   - **Loại trừ gói (`CONFIRMED` hiệu ứng, `UNRESOLVED` parser):** `/my_stock/etc/config/app_v2.xml` có `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` — duy nhất trên `RMX3943` trong 4 bản build kiểm tra (`PMX110`, `CPH2767`, `oplus_ossi_dump` không có quy tắc này). Parser Java và vai trò `nandswap` chưa có trong repo (`UNRESOLVED`).  
   - **RAM:** Có mâu thuẫn `ro.oplus.memory.size=8` (`prop.txt`) vs `"6 GB class"` (văn bản Phase 04 `F-4.01`), nhưng **bất biến** vì cả `6` lẫn `8` đều nằm trong `memory="4,6,8"`; thiếu `/proc/meminfo` để chốt RAM vật lý thật.  
   - **`exported=false` (`F-4.04`):** Kết quả `pm query-services` trả `exported=false` khi cài `BlurService.apk` vào `/data/app` là **`CONFIRMED`**, nhưng quy kết *"PMS tự viết lại `exported=false`"* bị hạ xuống **`UNRESOLVED`** do thiếu bytecode PMS/OPlus gốc trong repo.

6. **Các mức `1–4` khác nhau ra sao theo consumer, và khác biệt biểu kiến nào phụ thuộc tuổi thọ cache?**  
   - **Mức `1` (A+):** bật HWUI backdrop, COUI base blur, `ta.gdx` (`d=0.84`), `SMOOTH_ON`, `ui.gdg.gdi()=true` (gọi SF blur & bỏ `OplusStaticBlurView`), `ViewSeamless` A+, nhưng **tắt `ViewCache` duy nhất ở mức `1`**, mất `NMS` UX boost và mất bỏ qua dim `DimmerExtImpl`.  
   - **Mức `2` (A):** giống `1` về HWUI/COUI/`ta.gdx`/`SMOOTH_ON` nhưng **giữ `ViewCache` BẬT**, **`ui.gdg.gdi()=false`** (tránh `C2`/`C5`), và `ViewSeamless` A (`dim 0.5`). Vẫn mất `NMS` UX boost và dim skip.  
   - **Mức `3` (B+ LightOS high):** `ta.gdc` (`d=1.0`), `WallpaperBlurDrawable` đỡ cho màu trong suốt ở shade (trừ keyguard material state), giữ `ViewCache`, `NMS` UX boost, và dim skip.  
   - **Mức `4` (B LightOS low):** tương tự `3` nhưng `MaterialColorManager` chọn màu đặc (opaque), `ShellContinuousTransitionUtils` tắt, và `InternalPopupWindowExtImpl.shouldUseSmoothCorner()` đảo ngược (`>3` nên CHỈ bật ở `4`).  
   - **Phụ thuộc tuổi thọ cache (`H4`):** Khi `persist.sys.oplus.anim_level` đổi mà **chỉ** khởi động lại `SystemUI`, các `<clinit>` cache trong `SystemUI` đọc giá trị mới còn `Launcher` và `system_server` vẫn giữ cache cũ → gây lệch pha liên tiến trình ngoài xung đột tĩnh cố hữu.

7. **Bao nhiêu ô `UNKNOWN` gốc và xung đột gốc được giải quyết, thu hẹp, bác bỏ hoặc để mở?**  
   - **Ô `UNKNOWN` trong bảng sự thật:** Phase 05.1 báo `21` nhưng bảng thực tế chứa **`23`** token `UNKNOWN` (`TT-14__missing_empty_invalid` và `TT-15__2` bị sót trong tổng hợp). Kết quả rà soát: **`0` giải quyết, `22 UNRESOLVED`, `1 CONTRADICTED`** (`TT-14__missing_empty_invalid`). Ngoài ra **`34` ô đã điền bị hạ xuống `NARROWED`** do độ chắc chắn chưa đủ (`287 CONFIRMED`).  
   - **6 xung đột `C1`–`C6`:** **`3 CONFIRMED`** (`C1`, `C3`, `C4`) và **`3 NARROWED`** (`C2` chỉ `anim_level == 1`, `C5` chỉ `anim_level == 1` & lỗi gộp Path C/Path B, `C6` chỉ `1 <= anim_level < 3` & lỗi gộp `stroke_enable=0` với `texture_effect.Enable`). `0` bị bác bỏ hoàn toàn, `0` tạo mới mã `C1`–`C6`.

8. **Những khẳng định nào của Phase 05.1 cần hiệu chỉnh? Định danh mới nào thay đổi mô hình?**  
   Xem chi tiết đầy đủ tại [phase-05-1-corrections.md](phase-05-1-corrections.md). Tiêu biểu: **`72` seed cấu hình (không phải `69`)**, **`23` token `UNKNOWN` (không phải `21`)**, **`39` ID phân biệt trong `consumers` (không phải `63`)**, sửa `C2`/`C3`/`C5`/`C6` (`E-0084`, `E-0086`, `E-0090`, `E-0091`/`E-0092`), tách `oplus-feature`/`oplus_feature`, loại bỏ false positive chuỗi con `sys.oplus.anim_level`, và thu hẹp `F-4.04` (cơ chế PMS) cùng `execAppFeatureInit()` (ghi đè mỗi boot) về `UNRESOLVED`. Hai định danh bổ sung vào `validation.db` là **`ro.oplus.memory.size`** và **`com.oplus.blur`**.

9. **Những hành vi ngoài UI nào có thể thay đổi nếu phân loại LightOS đổi toàn cục?**  
   - Chắc chắn bị tác động nếu hạ `persist.sys.oplus.anim_level`: **`OplusViewCacheRusHelper`** (tắt `ViewCache` ở mức `1`), **`NotificationManagerService.IS_LOW_ANIM_LEVEL`** (mất `OplusUIFirstManager` UX binder boost ở `1`/`2`), **`DimmerExtImpl`** (chạy dim khi mở app ở `1`/`2`), **`LiteOSAnimController`**, **`ActivityRecordExtImpl`**.  
   - Độc lập / cần giữ nguyên (`PRESERVE STOCK`): `OSense 3.00`, `Athena`, `Hans`/`OFreezer`, `NandSwap`, `FPSGO`/`oiface`, `iopgp_v2`, `hmbird.manager.enable=0`, nguồn và nhiệt. Ảnh hưởng của **`ro.oplus.lightos.ams`** chưa rõ (`UNRESOLVED`).

10. **Năng lực UI nào có luận cứ mạnh nhất cho thiết kế cô lập trong khi giữ nguyên chính sách stock?**  
    Hai năng lực đạt **`READY FOR PHASE 05.3 DESIGN`** trong mô hình ngoại tuyến: **`CAP-01` (Advanced springs)** (không phụ thuộc blur, có fallback `ta.gdc`) và **`CAP-04` (Window corners)** (chỉ khi đồng bộ **cả hai** phía `OplusSmoothRoundedManager` và `oplus.software.windowanimaiton.light` để tránh `C3`). `CAP-12` (COUI lighting) giữ **`PRESERVE STOCK`**.

11. **Artifact còn thiếu hoặc quan sát tương lai giàu thông tin nhất là gì, và nó phân biệt giả thuyết nào?**  
    - **Về mặt runtime (tương lai):** Chụp đối chứng `dumpsys SurfaceFlinger` + log `ServiceConnector` ở **đúng cảnh shade mở** sau khi xác nhận `com.oplus.blur` priv-app (tách biệt lỗi vắng dịch vụ/policy khỏi giới hạn `librenderkit.so` trên `MT6835`, đồng thời kiểm định giá trị thật của snapshot `160/160 = 0` vốn chỉ chụp ở `anim_level=3`).  
    - **Về mặt artifact ngoại tuyến:** Bộ JAR/APK gốc **`services.jar` / `oplus-services.jar`** của `RMX3943_17.0.0.110(EX01)` để chốt parser `app_v2.xml`, cơ chế `F-4.04` (`exported=false`), và `execAppFeatureInit()`.

12. **Phase 05.3 có nên tiến hành, chỉ tiến hành cho một số năng lực chọn lọc, hay chờ?**  
    **Chỉ tiến hành cho một số năng lực chọn lọc (`proceed only for selected capabilities`) — CHƯA làm live blur hay COUI lighting.**  
    - **Entry criteria:** Đạt EC-1 (Phase 05.2 vượt đủ 10 kiểm tra §17) cho hợp đồng thiết kế **Capability Discovery & Fallback**; bắt buộc đóng EC-2 (runtime blur), EC-3 (`app_v2.xml` + `F-4.04` + `/proc/meminfo`) và EC-4 (đối chứng cold-boot `1–4`) trước khi mở rộng sang `CAP-02`, `CAP-03`, `CAP-05`–`CAP-11`.  
    - **Nhiệm vụ giới hạn đầu tiên:** Đặc tả hợp đồng phát hiện năng lực 3 giá trị (`TRUE`/`FALSE`/`UNKNOWN`) và bất biến fallback **"Không trong suốt mồ côi"** (chỉ tài liệu thiết kế — chưa viết mã Blurnie, hook, module hay preset).
