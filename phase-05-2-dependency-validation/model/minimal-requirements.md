# Yêu cầu tối thiểu nhất quán (Minimal Consistent Requirements) — Phase 05.2

Đối tượng: **realme 14x 5G** (`RMX3943` / `RE6092`), firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), hồ sơ `GDPR_realme-Light`.

Tài liệu này được sinh dựa trên cùng dữ liệu đã kiểm duyệt với bảng `capabilities` trong `database/validation.db` và mô hình logic 3 giá trị ngoại tuyến (`scripts/evaluate_model.py`, `model/predicates.jsonl`, `model/scenarios.jsonl`, `model/results.jsonl`).

> **Quy ước:** Các bộ tiền điều kiện tối thiểu bên dưới chỉ chứng minh **đủ trong mô hình ngoại tuyến** (`PROVEN_IN_MODEL` hoặc `PROVISIONAL`), **KHÔNG** thay thế bằng chứng thực thi trên phần cứng thật. Không cung cấp preset property, module script, hook hay hướng dẫn vá theo ràng buộc §14 & §18.
> Giữ nguyên chính tả OEM gốc: `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Bảng tổng hợp 12 năng lực (§14)

| ID | Năng lực | Tập tiền điều kiện tối thiểu | Tính tối thiểu tập con | Fallback đục / pha màu | Khuyến nghị kỹ thuật |
|---|---|---|---|---|---|
| **CAP-01** | Advanced springs | `persist.sys.oplus.anim_level<=2` (Launcher) | `PROVEN_IN_MODEL` (gỡ đi làm `P-08=FALSE`) | Không phụ thuộc blur; fallback an toàn về `ta.gdc` khi `anim_level>=3`. | `READY FOR PHASE 05.3 DESIGN` |
| **CAP-02** | Launch / exit transitions | `ro.oplus.lightos=false`, `ro.oplus.animationlevel>1`, `persist.sys.oplus.anim_level<=2` | `PROVEN_IN_MODEL` (`P-11` phụ thuộc `P-01`) | Giữ XML `_low` (162–283 ms) nếu không đổi `ro.oplus.lightos`. | `NEEDS FUTURE RUNTIME OBSERVATION` |
| **CAP-03** | Gesture interruption | `persist.sys.oplus.anim_level<=2` (Launcher), `com.android.launcher.light_weight_os=false` | `PROVISIONAL` | Giữ đường dẫn `light_weight_os` stock khi thiếu dữ liệu. | `NEEDS TARGET ARTIFACT` |
| **CAP-04** | Window corners | `persist.sys.oplus.anim_level<3`, `oplus.software.windowanimaiton.light=false`, `persist.sys.oplus.default_smooth_weight!=200` | `PROVEN_IN_MODEL` (thiếu `windowanimaiton.light=false` giữ `P-12=TRUE`, gây C3) | Giữ góc `0.0f` đồng nhất ở tier 3/4 để tránh lệch góc (C3). | `READY FOR PHASE 05.3 DESIGN` |
| **CAP-05** | Recents | `com.android.launcher.light_weight_os=false`, `persist.sys.oplus.anim_level<=2` | `PROVISIONAL` | Recents `light_weight_os` stock (250 ms, tắt blur preview). | `NEEDS FUTURE RUNTIME OBSERVATION` |
| **CAP-06** | Folders | `com.android.launcher.light_weight_os=false`, `persist.sys.oplus.anim_level<=2` | `PROVISIONAL` | Nền đặc / bán trong suốt không blur. | `NEEDS TARGET ARTIFACT` |
| **CAP-07** | Wallpaper (zoom / blur) | `com.android.launcher.light_weight_os=false`, `com.oplus.wallpapers.wallpaper_blur>0` | `PROVISIONAL` | Giữ wallpaper tĩnh không zoom/blur. | `NEEDS TARGET ARTIFACT` |
| **CAP-08** | Shade (scrim / notification shade) | `NOT gauss_blur_disabled`, `com.oplus.blur` installed & bindable, `persist.sys.oplus.anim_level<=2` | `PROVEN_IN_MODEL` (gỡ `P-04`/`P-05` gây `P-06=FALSE` & `P-21/C1`) | **BẮT BUỘC** nền mờ đục / pha màu đọc được (tier 4) khi blur không xác nhận. | `CONTRADICTED ON THIS BUILD` |
| **CAP-09** | Quick Settings | `NOT gauss_blur_disabled`, `com.oplus.blur` installed & bindable, `com.android.systemui.apply_light_os_qs_tile=false` (layout) | `PROVEN_IN_MODEL` (dùng chung `P-06`) | Nền đặc QS stock (tier 3/4) đảm bảo độ tương phản chữ. | `CONTRADICTED ON THIS BUILD` |
| **CAP-10** | Notification material | `NOT gauss_blur_disabled`, `com.oplus.blur` installed & bindable, `1<=anim_level<=2` | `PROVEN_IN_MODEL` (`P-03 AND NOT P-06 => P-21/C1`) | Màu thẻ đặc (tier 4); tránh `color=0` trong suốt khi `P-06!=TRUE`. | `CONTRADICTED ON THIS BUILD` |
| **CAP-11** | Gaussian blur (system-wide) | `ro.oplus.gaussianlevel>1`, `ro.surface_flinger.supports_background_blur==1`, `NOT gauss_blur_disabled`, `com.oplus.blur` installed & exported | `PROVEN_IN_MODEL` | Tắt hoàn toàn blur (`BlurTypeNon`) và giữ nền đặc. | `CONTRADICTED ON THIS BUILD` |
| **CAP-12** | COUI lighting (spotlight / caustic / stroke) | `com.oplus.appcompat.texture_effect.Enable=true`, `system_material_stroke_enable=1`, `1<=anim_level<3`, `coui_blur_enable=true`, `NOT is_immersive_theme` | `PROVEN_IN_MODEL` (`P-16` cần cả `texture_effect.Enable` & `stroke_enable=1`) | Tắt spotlight/caustic/stroke nhưng giữ nền đọc được. | `PRESERVE STOCK` |

---

## 2. Phân tích Fallback theo vòng đời (cold start, late binding, backend loss, theme change)

- **Cold start:** Ở SystemUI, `ScrimUtil.<clinit>` đọc và cache `persist.sys.oplus.anim_level` sớm hơn thời điểm `ServiceConnector.bindService()` xác nhận `com.oplus.blur`. Do đó, nếu thiết kế Blurnie tương lai cho phép trong suốt trước khi xác nhận `P-06=TRUE`, lỗi **C1** (trong suốt không có blur) sẽ xảy ra ngay từ khung hình đầu tiên.
- **Late binding / Backend loss (`S7_backend_loss_after_transparent`):** Trong mô hình K3, ngay cả khi cổng `P-04=TRUE` (SystemUI mở), việc mất dịch vụ nền (`P-05=FALSE`) kéo `P-06=FALSE` trong khi `P-03=TRUE` vẫn giữ nguyên — kích hoạt tức thời `P-21=TRUE` (C1). Mọi thiết kế tương lai phải có cơ chế hạ cấp về **nền mờ đục/pha màu đọc được** khi mất xác nhận backend.
- **Thay đổi theme (`is_immersive_theme`):** Khi `is_immersive_theme=true`, `P-15` chuyển `FALSE` bất kể `anim_level`, giúp COUI tự hạ cấp base blur nhưng không tự động sửa độ trong suốt của `MaterialColorManager`.
- **Ràng buộc ngoài UI phải giữ nguyên stock:** `OplusViewCacheRusHelper` (`P-19`, bị tắt duy nhất ở `anim_level=1`), `NotificationManagerService.IS_LOW_ANIM_LEVEL` (`P-18`, thay đổi ở `1/2` so với `3/4`), cùng toàn bộ chính sách bộ nhớ/năng lượng/nhiệt OSense/Athena stock.

---

## 3. Phân nhóm khuyến nghị

- **`READY FOR PHASE 05.3 DESIGN` (2):** `CAP-01` (Advanced springs), `CAP-04` (Window corners — với điều kiện đồng bộ cả hai phía tránh C3).
- **`NEEDS FUTURE RUNTIME OBSERVATION` (2):** `CAP-02` (Launch/exit transitions), `CAP-05` (Recents).
- **`NEEDS TARGET ARTIFACT` (3):** `CAP-03` (Gesture interruption), `CAP-06` (Folders), `CAP-07` (Wallpaper).
- **`CONTRADICTED ON THIS BUILD` (4):** `CAP-08` (Shade), `CAP-09` (Quick Settings), `CAP-10` (Notification material), `CAP-11` (Gaussian blur).
- **`PRESERVE STOCK` (1):** `CAP-12` (COUI lighting).
