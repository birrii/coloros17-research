# Đề xuất Phase 05.3 — Ranh giới thiết kế & Điều kiện đầu vào

> **Giai đoạn:** Phase 05.2 → Phase 05.3  
> **Tuân thủ hạn chế (§14, §18):** Tài liệu này **chỉ** mô tả điều kiện đầu vào, bằng chứng cần thiết, điều kiện dừng và nhiệm vụ giới hạn đầu tiên cho Phase 05.3. **Không** chứa script module, property preset, hook, patch APK hay hướng dẫn thực thi trên thiết bị. **Không** chạy `Stage 1g`.

---

## 1. Khuyến nghị phạm vi cho Phase 05.3

Thay vì mở Phase 05.3 để viết lại toàn bộ Blurnie hoặc triển khai live blur ngay lập tức, Phase 05.3 nên được **mở theo phạm vi hẹp (selected capabilities / wait cho blur & lighting)**:

- **Đủ điều kiện thiết kế kiến trúc ngay:** Lớp **dò năng lực 9 chiều + engine fallback an toàn** (chỉ đọc/đánh giá trạng thái), bảo toàn toàn bộ chính sách non-UI gốc (`PRESERVE STOCK`), và hợp đồng giao diện cho trạng thái fallback đặc/tô màu tương phản cao khi backend blur chưa được xác nhận.
- **PHẢI CHỜ bằng chứng trước khi thiết kế triển khai:** Mọi năng lực phụ thuộc trực tiếp vào `com.oplus.blur`, `ro.oplus.gaussianlevel`, `com.oplus.appcompat.texture_effect.Enable`, hoặc đồng bộ hóa lại `OplusAnimationUtils` (`_low`) và `oplus.software.windowanimaiton.light` (`0.0f`).

---

## 2. Điều kiện đầu vào bắt buộc (Entry Criteria)

Phase 05.3 chỉ được phép mở rộng sang nhánh năng lực liên quan khi đạt tiêu chí tương ứng:

| Cổng | Tiêu chí đầu vào | Bằng chứng bắt buộc | Nếu chưa đạt |
|---|---|---|---|
| **EC-1 (Kiến trúc cốt lõi & Fallback)** | Baseline Phase 05.2 đã vượt qua đủ 10 kiểm tra §17, đặc biệt không còn mâu thuẫn đếm/FK và mọi tiền đề cốt lõi đều có `review_verdict`. | `reports/verification.md` + `database/validation.db` + `model/minimal-requirements.md` | Giữ Phase 05.3 ở trạng thái chờ |
| **EC-2 (Năng lực Blur thực)** | Hoàn tất kế hoạch quan sát không rủi ro (tách biệt với nghiên cứu ngoại tuyến này) để trả lời: `com.oplus.blur` có gắn kết hợp lệ như priv-app hay không, và `backgroundBlurRadius` có > 0 trên đúng cảnh shade mở hay không. | Log timestamp + process + user + scene + trạng thái `dumpsys SurfaceFlinger` + đo khung hình/RAM/nhiệt | Xếp live blur vào trạng thái chặn; chỉ giữ thiết kế fallback đặc/tĩnh |
| **EC-3 (Chính sách SKU / RAM / PMS)** | Đã kiểm chứng parser của `app_v2.xml` và cơ chế `exported=false` (`F-4.04`) trên đúng bản build `RMX3943_17.0.0.110(EX01)`, kèm đối chiếu `/proc/meminfo` vs `ro.oplus.memory.size`. | Trích xuất bytecode hợp lệ + ghi nhận RAM chỉ đọc | Không xây dựng logic dự đoán cài đặt gói từ tên XML suông |
| **EC-4 (Kiểm chứng mixed-mode & cache)** | Có đối chứng sạch `anim_level=1` vs `2` vs `3` vs `4` ở trạng thái cold boot đồng bộ để tách bạch lệch cache (**H4**) khỏi xung đột nhánh (**H3**). | Tập log đồng nhất điều kiện khởi động và cảnh quan sát | Duy trì khuyến nghị `anim_level=3/4` làm nền ổn định duy nhất |

---

## 3. Nhiệm vụ giới hạn đầu tiên của Phase 05.3 (First Bounded Task)

> **Nhiệm vụ đầu tiên:** **Đặc tả hợp đồng phát hiện năng lực & bảo vệ fallback (Capability Discovery & Fallback Contract Spec — chỉ tài liệu thiết kế, chưa viết mã triển khai Blurnie).**

Phạm vi của nhiệm vụ giới hạn đầu tiên:
1. Định nghĩa cấu trúc dữ liệu đầu ra cho 3 trạng thái logic (`TRUE`, `FALSE`, `UNKNOWN`) đối với 12 năng lực cốt lõi, tách rời 5 chiều: khai báo, hiện diện triển khai, chính sách, quan sát runtime, và hiệu năng.
2. Quy định bất biến **"Không trong suốt mồ côi" (No Orphan Transparency)** và **"Bảo toàn chính sách non-UI gốc" (Non-UI Invariant)** tại 4 điểm biên: cold start, late binding, backend loss và theme change.
3. Định nghĩa ma trận điều kiện dừng (stop conditions) nếu bất kỳ pha quan sát runtime tương lai nào gây mất khả năng đọc văn bản, crash SystemUI, giảm FPS đáng kể hoặc tăng nhiệt bất thường.

---

## 4. Những việc **ngoài phạm vi** Phase 05.3 cho đến khi EC-2/EC-3 đóng

- Viết mã nguồn Blurnie, LSPosed hook, module KernelSU/Magisk hoặc preset thuộc tính.
- Sửa đổi `config_feature.db`, `app_v2.xml`, APK/JAR/DEX hoặc cài đặt đè `BlurService.apk`.
- Can thiệp vào `OSense`, `Athena`, `Hans`/`OFreezer`, `OplusUIFirstManager`, nguồn hoặc nhiệt độ.
