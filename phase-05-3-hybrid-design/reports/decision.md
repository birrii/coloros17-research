# Quyết định điều hành (Decision Report) — Phase 05.3

> **Môi trường đích:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), SoC `MT6835`, Profile `GDPR_realme-Light`  
> **Chế độ (§10):** **Chỉ tài liệu (`documentation only`)** — không mã nguồn, không DB mới, không thực thi nhị phân, không ADB/thiết bị, không commit git. Mọi quyền kích hoạt giữ `activation_permission = DENIED`.  
> **Chính tả OEM gốc được giữ nguyên:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Kết luận chính thức (§9 — đúng 1 enum cho từng mục)

| Mục | Kết luận §9 | Bằng chứng mạnh nhất **chống lại** phương án | Quan sát / Artifact đầu tiên có thể đảo ngược kết luận |
|---|---|---|---|
| **`CAP-01` (Advanced springs — Launcher app-close / home-return)** | **`DEFER FOR SPECIFIC EVIDENCE`** | *(target static evidence + unknown)* Thiếu bytecode đầy đủ trong repo cho các trường quyết định của `CustomRectFSpringAnim` / `ta.gdx` / `ta.gdc` (`initial velocity`, `getRateStiffness()`, `termination threshold`, `coordinate space`, giới hạn overshoot, `cancellation/cleanup`), chưa xác minh `ta.gdx` là bất biến hay trạng thái chia sẻ có thể thay đổi, và **tạo ra xung đột `C4`** (`ta.gdx` d=0.84 trên `_low` 183 ms linear exit / Recents 250 ms). | Toàn bộ smali/Java của `CustomRectFSpringAnim`, `ta.gdc`, `ta.gdx`, và **tất cả** nơi gọi `ui.gdc.gdb()` trích xuất từ `OplusLauncher.apk` (`SHA-256: 5b18a289...c11ff`). |
| **`CAP-04` (Window corners)** | **`DEFER FOR SPECIFIC EVIDENCE`** | *(target static evidence + unknown)* Cổng WM duy nhất được biết là cờ toàn cục `oplus.software.windowanimaiton.light` (tác động cả rotation animation, back-color và `TransitionAnimationExtImpl` cho **mọi** cửa sổ). Không có cổng cục bộ theo từng transition hay hợp đồng đồng bộ liên tiến trình về đơn vị/scale/crop → **`C3`** (tạo ra hoặc không thể loại trừ). | Bytecode đầy đủ của `OplusWindowAnimationManager`, `TransitionAnimationExtImpl`, và `RectTransformHelper` (chuyển giao snapshot/leash) để kiểm chứng có tồn tại cổng góc cục bộ theo transition hay không. |
| **`CAP-01 + CAP-04` kết hợp** | **`DEFER FOR SPECIFIC EVIDENCE`** | *(inference)* Không có cạnh phụ thuộc được chứng minh giữa `CAP-01` và `CAP-04` ([`CAP-04-corners.md`](../capabilities/CAP-04-corners.md)), nhưng ghép hai ứng viên đều đang thiếu ranh giới an toàn làm đồng thời xuất hiện cả **`C4`** lẫn **`C3`** mà chưa có hợp đồng khôi phục. | Đóng cả hai điều kiện artifact ở hai dòng trên. |
| **`CAP-12` (COUI lighting)** | **`PRESERVE STOCK`** | *(target static evidence)* `com.oplus.appcompat.texture_effect.Enable` không được khai báo trên `RMX3943` (5 nơi đọc mặc định `false`) và `system_material_stroke_enable=0`. | Không mở rộng trong pha này (§10). |

> **Phạm vi ngoài thiết kế:** Live blur (`CAP-08`–`CAP-11`) và chuyển đổi LightOS toàn cục **nằm ngoài phạm vi Phase 05.3** (§10).  
> **Kỷ luật kiểm toán (§9):** Không trao điểm "PASS" kiểm toán cho bằng chứng còn thiếu hay các **design walkthrough** trên giấy ([`review/scenarios.md`](../review/scenarios.md), `SC-01`–`SC-13`).

---

## 2. Kiểm chứng các claim bàn giao từ Phase 05.2 (§2)

| Claim bàn giao từ Phase 05.2 | Trạng thái kiểm tra | Ghi chú & Nhãn bằng chứng |
|---|---|---|
| `72` seed bắt buộc (sửa lỗi cộng tay `69` ở Phase 05.1) | Xác nhận | *(inherited report — `phase-05-2-dependency-validation/inputs/baseline-reconciliation.md`)* `80 → 78 → 72`, `[]` seed bị rơi. |
| `39` ID phân biệt trong `63` dòng `consumers` | Xác nhận | *(inherited report)* Không được đồng nhất `63` dòng với `63` định danh. |
| `344` ô bảng sự thật (`287 CONFIRMED / 34 NARROWED / 22 UNRESOLVED / 1 CONTRADICTED`) | Xác nhận | *(inherited report — `animation/truth-table-delta.csv`)* |
| `23` token `UNKNOWN` gốc vs `22` kết quả `UNRESOLVED` | Xác nhận | *(inherited report)* Khác biệt là `1` ô `CONTRADICTED` (`TT-14__missing_empty_invalid`). |
| `C1 / C3 / C4` = `CONFIRMED`; `C2 / C5 / C6` = `NARROWED` | Xác nhận | *(inherited report — `dependencies/conflicts-C1-C6.md`)* |
| Kiểm tra bo góc đảo ngược (`InternalPopupWindowExtImpl.shouldUseSmoothCorner()`) | Xác nhận | *(target static evidence)* Điều kiện `> 3` (chỉ bật ở `anim_level = 4`), ngược với `OplusSmoothRoundedManager` / `RoundCornerUtil` (`< 3`). |
| Phạm vi snapshot `160/160 backgroundBlurRadius = 0` | Xác nhận | *(archived runtime observation)* Chụp ở `anim_level = 3` với trạng thái cảnh chưa log đủ; **không** chứng minh giới hạn phần cứng `MT6835` hay kết quả ở `anim_level = 1`. |

---

## 3. Ranh giới hợp đồng đã thiết lập sẵn cho tương lai

1. **Hợp đồng phát hiện năng lực K3 (`contracts/capability-detection.md`):** Đơn vị quyết định `(capability, surface, transition)`, 5 trường scope, 7 chiều tách biệt (`D1`–`D7`), bảng chân trị Strong Kleene K3, 15 vị từ cốt lõi và 5 trạng thái quyết định.
2. **Bất biến "không trong suốt mồ côi" (`contracts/no-orphan-transparency.md`):** Tách rõ 5 giai đoạn (`color selection` → `drawable swap` → `effect request` → `delivery` → `actual composition`), cấm phát sinh độ trong suốt mới nếu chưa bảo đảm fallback đọc được ở cấp khung hình.
3. **Ma trận không can thiệp (`review/non-interference.md`):** Giữ cố định `persist.sys.oplus.anim_level`, `ro.oplus.lightos`, `ro.oplus.lightos.ams`, `ro.oplus.animationlevel`, `ro.oplus.gaussianlevel`, feature toàn cục, chính sách gói và `AppFeature` ở trạng thái quan sát ban đầu (`anim_level = 3`). Lưu ý: chính sách cố định **không** đồng nghĩa GPU/bộ nhớ/frame-pacing/năng lượng y hệt.

---

## 4. Nhiệm vụ giới hạn tiếp theo (Next Bounded Task)

**Thu thập và kiểm định ngoại tuyến (chỉ đọc)** toàn bộ smali/Java của:
1. **`CustomRectFSpringAnim`**, **`ta.gdc`**, **`ta.gdx`**, và **mọi caller của `ui.gdc.gdb()`** từ đúng `OplusLauncher.apk` (`SHA-256: 5b18a289...c11ff`) để quyết định dứt điểm liệu `CAP-01` có thể cô lập an toàn khỏi hiệu ứng phụ và xung đột `C4` hay không.
2. *(Nếu muốn xét lại `CAP-04`)*: **`OplusWindowAnimationManager`**, **`TransitionAnimationExtImpl`**, và **`RectTransformHelper`** để kiểm tra có tồn tại cổng góc cục bộ theo transition hay không.

*(Không thực hiện triển khai, hook, module, preset hay thử nghiệm runtime cho tới khi nhiệm vụ trên hoàn tất và có ủy quyền riêng.)*

---

## 5. Trả lời ngắn trực tiếp cho chủ sở hữu (§9)

> **1. Blurnie có thể cải thiện trực quan trên một tương tác đơn lẻ trong khi giữ nguyên phân loại toàn cục, hành vi nền và các chính sách không liên quan hay không?**  
> **Chưa đủ bằng chứng để khẳng định an toàn thiết kế ngay hôm nay.** Về mặt lý thuyết kiến trúc, `CAP-01` (lò xo đóng app/về Home của Launcher) là ứng viên cô lập nhất vì không chạm tới blur, `ViewCache`, `NMS`, `DimmerExtImpl`, `OSense` hay `Athena` — **nhưng** hiện vẫn thiếu bytecode đầy đủ để xác nhận nó không dùng chung trạng thái biến đổi hay gây giật/cắt cụt do xung đột **`C4`** (`ta.gdx` trên chuyển cảnh `_low`).
>
> **2. Nhận định nào đã được hỗ trợ, nhận định nào vẫn là giả thuyết?**  
> - **Đã được hỗ trợ:** `CAP-01` và `CAP-04` **không** phụ thuộc nhau; `C1`/`C3`/`C4` đã `CONFIRMED` trên mã tĩnh; `CAP-12` phải giữ `PRESERVE STOCK`; mọi độ trong suốt đều không được bật nếu thiếu bảo đảm fallback theo khung hình; và `persist.sys.oplus.anim_level=1` toàn cục gây xung đột chéo và mất tối ưu `ViewCache`/`NMS` UX boost.  
> - **Vẫn là giả thuyết (`unknown` / `inference`):** Rằng việc chỉ thay tham số lò xo trong `CustomRectFSpringAnim` sẽ không ảnh hưởng caller chị em hay bộ nhớ/frame-pacing; và rằng có thể đồng bộ góc cửa sổ `CAP-04` cục bộ mà không đụng cờ toàn cục `oplus.software.windowanimaiton.light`.
>
> **3. Pha tiếp theo nên làm gì đầu tiên?**  
> Kiểm tra **ngoại tuyến, chỉ đọc** đầy đủ smali/Java của `CustomRectFSpringAnim`, `ta.gdc`, `ta.gdx` và tất cả caller của `ui.gdc.gdb()` trên `OplusLauncher.apk` gốc (`5b18a289...c11ff`) trước khi cấp phép bất kỳ thiết kế chi tiết hay triển khai nào.
