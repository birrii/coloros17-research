# Đánh giá mức độ sẵn sàng của hồ sơ lai (Hybrid Readiness) — Phase 05.2

> **Giai đoạn:** Phase 05.2 — ColorOS 17 LightOS Dependency Resolution & Capability Validation  
> **Môi trường đích:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), Firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), Profile `GDPR_realme-Light`, SoC `MT6835` (Dimensity 6300, Mali-G57 MC2)  
> **Phạm vi:** Đánh giá kiến trúc ngoại tuyến (bản nháp ban đầu trước khi tích hợp đầu ra kiểm định từ các workstream song song). **Không** triển khai, kích hoạt hay đề xuất script/module/hook/preset trong Phase 05.2 (§14, §18).

---

## 1. Câu hỏi cốt lõi

*Một hồ sơ lai chỉ nâng cấp UI (UI-only hybrid profile) có đủ cơ sở bằng chứng để bước sang thiết kế Phase 05.3 hay không, trong khi giữ nguyên toàn bộ chính sách bộ nhớ, nguồn, nhiệt và nền gốc của `RMX3943`?*

### Kết luận đã đồng bộ với `database/validation.db` và `model/minimal-requirements.md`

**CHỈ SẴN SÀNG CÓ CHỌN LỌC (`proceed only for selected capabilities`)** — **chưa** sẵn sàng cho live Gaussian blur hay hiệu ứng chiếu sáng/chất liệu COUI.

Phân nhóm chính xác cho **12 năng lực (§14)** từ mô hình logic 3 giá trị ngoại tuyến:

| Nhóm khuyến nghị (§14) | Số lượng | Năng lực cụ thể | Ghi chú cốt lõi |
|---|---|---|---|
| **`READY FOR PHASE 05.3 DESIGN`** | **2** | `CAP-01` (Advanced springs), `CAP-04` (Window corners) | `CAP-01` không phụ thuộc blur (fallback `ta.gdc`). `CAP-04` **chỉ** nhất quán khi đồng bộ cả hai phía `OplusSmoothRoundedManager` và `oplus.software.windowanimaiton.light` (tránh `C3`). |
| **`NEEDS FUTURE RUNTIME OBSERVATION`** | **2** | `CAP-02` (Launch/exit transitions), `CAP-05` (Recents) | Cần đối chứng runtime `anim_level=1..4` đồng bộ trạng thái khởi động. |
| **`NEEDS TARGET ARTIFACT`** | **3** | `CAP-03` (Gesture interruption), `CAP-06` (Folders), `CAP-07` (Wallpaper) | Tập tiền điều kiện hiện ở mức `PROVISIONAL`; cần kiểm chứng APK/config gốc của đúng bản build. |
| **`CONTRADICTED ON THIS BUILD`** | **4** | `CAP-08` (Shade), `CAP-09` (Quick Settings), `CAP-10` (Notification material), `CAP-11` (Gaussian blur) | Bị chặn bởi `app_v2.xml` (`com.oplus.blur` vắng trong PMS), `gauss_blur_disabled=true` và `ro.oplus.gaussianlevel=1`; dễ kích hoạt `C1` (trong suốt mồ côi). |
| **`PRESERVE STOCK`** | **1** | `CAP-12` (COUI lighting: spotlight/caustic/stroke) | `com.oplus.appcompat.texture_effect.Enable` không khai báo và `system_material_stroke_enable=0`; giữ nguyên stock. |

---

## 2. Nguyên tắc thiết kế fallback an toàn (§14)

Bất kỳ ứng viên năng lực nào liên quan đến độ trong suốt hoặc làm mờ đều phải đáp ứng **4 kịch bản fallback** để giữ nội dung luôn đọc được:

1. **Khởi động lạnh (cold start):** Không được phép chọn nền trong suốt (`MaterialColorManager` color = `0`) trước khi backend xác nhận khả dụng. Nếu trạng thái chưa xác nhận → dùng nền đặc (opaque) hoặc tô màu tương phản an toàn (tinted fallback).
2. **Gắn kết dịch vụ trễ (late binding):** Khi `OplusBlurStartable` / `ServiceConnector.bindService()` chưa hoàn tất hoặc trễ sau `SystemUI` init, bề mặt phải giữ fallback đặc/tĩnh (`WallpaperBlurDrawable` hoặc solid color) thay vì lộ nền trong suốt rỗng.
3. **Mất backend khi đang chạy (backend loss):** Nếu `com.oplus.blur` dừng hoặc bị hệ thống thu hồi, không được để nền trong suốt "kẹt" lại (persistence-after-loss). Phải thu hồi về fallback đặc/tĩnh.
4. **Thay đổi giao diện / chủ đề (theme changes):** Thay đổi `is_immersive_theme`, chủ đề bên thứ ba (`ScrimControllerEx.isThirdTheme`), chế độ tiết kiệm pin (`super_powersave_mode_state`) hoặc `system_material_*` phải luôn giữ độ tương phản chữ dễ đọc.

---

## 3. Ràng buộc bảo toàn chính sách gốc (Non-UI Invariants)

Mọi phương án lai đều phải xem các chính sách sau là **bất biến (`PRESERVE STOCK`)**:

- `OSense` (`persist.sys.oplus.osense.version=3.00`, các cảnh bộ nhớ/CPU/IO và `skipLimitRefreshList`).
- `Athena` (`com.oplus.athena`) và `Hans`/`OFreezer` (quản lý bộ nhớ và đóng băng tiến trình nền).
- `OplusUIFirstManager` (`uaf_enable=true`, `uaf_key_thread_enable=true`).
- `OplusViewCacheRusHelper` (`ViewCache` — bị tắt duy nhất ở `anim_level=1`).
- `NotificationManagerService.IS_LOW_ANIM_LEVEL` UX binder boost (mất ở `anim_level=1` và `2`).
- Cơ chế bảo vệ nguồn, pin và nhiệt độ (tuyệt đối không can thiệp per §18).

---

## 4. Nguồn kiểm định liên kết

- `model/minimal-requirements.md` & `model/results.jsonl` (`12` năng lực, `15` kịch bản K3, `345` kết quả).
- `dependencies/conflicts-C1-C6.md` & `rendering/blur-path-matrix.csv` (`S01`–`S09`, tách rõ Path B vs Paths A/C/D).
- `architecture/non-ui-impact.md` & `architecture/sku-ram-and-package-policy.md` (`H1`–`H4`, `app_v2.xml`, bất biến RAM, `F-4.04`).
- `animation/truth-table-delta.csv` (`344` dòng) & `animation/mixed-mode-timeline.md`.
