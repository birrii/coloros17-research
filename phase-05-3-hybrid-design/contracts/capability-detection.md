# Hợp đồng phát hiện năng lực & quyết định 3 giá trị (Capability Detection Contract)

> **Giai đoạn:** Phase 05.3 — Blurnie | UI-only hybrid feasibility and capability contracts  
> **Trạng thái:** **Chỉ tài liệu thiết kế (`design requirement`)** — không chứa mã triển khai, không có cơ sở dữ liệu mới, không cấp phép kích hoạt runtime (`activation permission = DENIED`).  
> **Baseline kiểm soát:** `phase-05-2-dependency-validation/` (`reports/phase-05-3-proposal.md`, `reports/hybrid-readiness.md`, `dependencies/conflicts-C1-C6.md`, `model/minimal-requirements.md`).  
> **Thiết bị tham chiếu:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), `MT6835`, `GDPR_realme-Light`.  
> **Chính tả OEM giữ nguyên:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Đơn vị quyết định & Phạm vi quan sát

Một quyết định của Blurnie **không** được phép là cờ toàn cục cho cả thiết bị. Đơn vị quyết định tối thiểu là bộ ba:

$$\text{DecisionUnit} = (\text{capability}, \text{surface}, \text{transition})$$

Ví dụ: `(CAP-01, OplusLauncher, home-return gesture)` và `(CAP-04, WindowLeash, app-launch transition)` là **hai đơn vị độc lập**.

Mỗi bản ghi quyết định được gắn **5 trường định danh thế hệ (scoping tuple)**:

| Trường scope | Ý nghĩa thiết kế | Ai có thể quan sát trên máy đích? | Khả thi quan sát? | Nhãn bằng chứng |
|---|---|---|---|---|
| `build_id` | Fingerprint / `RMX3943_17.0.0.110(EX01)` | Mọi process qua `Build.FINGERPRINT` / `ro.build.display.id` | Có | `design requirement` / `inference` |
| `package_version` | `versionCode` + hash APK/DEX của process đích (vd. `OplusLauncher`, `SystemUI`, `com.oplus.blur`) | Process sở hữu (tự đọc `PackageManager`), hoặc thành phần ngoài có quyền query package | Một phần (ràng buộc package visibility) | `design requirement` |
| `process_generation` | Định danh tăng đơn điệu cho mỗi lần tiến trình khởi động (PID + thời điểm start / boot_id) | Chỉ nội bộ process đó (hoặc `system_server` nếu có kênh ủy quyền) | Giả định cho kênh liên-process (`hypothetical`) | `design requirement` / `unknown` |
| `config_generation` | Phiên bản snapshot của `persist.sys.*`, `AppFeature`, `Settings.System`, theme hiện hành | `Settings` qua observer; `AppFeature` **không** có sự kiện push được xác minh trong repo | **Một phần giả định (`hypothetical`)** cho `AppFeature` | `target static evidence` (`caching.md`) / `unknown` |
| `lifecycle_state` | `COLD_START`, `INITIALIZING`, `STEADY`, `IN_TRANSITION`, `BACKEND_LOST`, `STOPPED` | Chính chủ sở hữu bề mặt (`surface owner`) | Nội bộ process được; liên-process là **`hypothetical`** | `design requirement` |

> **Giới hạn quan trọng (`design requirement`):** Không được giả định một detector trong `OplusLauncher` có thể đọc tùy ý `<clinit>` cache của `SystemUI` hoặc `system_server`. Nếu không có kênh xác nhận liên-process đáng tin cậy, sự đồng bộ (`D4`) phải nhận giá trị `UNKNOWN` và quyết định phải giữ `stock`.

---

## 2. Bảy chiều kiểm định độc lập (Không được gộp)

Mỗi vị từ (predicate) phải ghi rõ thuộc đúng **1 trong 7 chiều**:

| Chiều | Câu hỏi kiểm định | Ví dụ trên `RMX3943` |
|---|---|---|
| **D1. Implementation present & reachable** | Mã thực thi có mặt và nhánh gọi có thể chạm tới trên đúng bản build/hash này không? | `ta.gdx` / `CustomRectFSpringAnim.gdw()` có mặt (`target static evidence`: `ws3.2-launcher.md`, `F-3.2-04`) |
| **D2. Applicable policy & user preferences** | SKU, `AppFeature`, `OplusFeature`, `Settings` (kể cả Reduced Motion / animator scale) có cho phép không? | `oplus.software.windowanimaiton.light=true` (`target static evidence`: `F-3.3-08`); `com.android.systemui.gauss_blur_disabled` (`archived runtime observation`: `F-4.02`) |
| **D3. Resources & required services** | Tài nguyên XML/shader, quyền và service nền cần thiết có tồn tại & bind được không? | `com.oplus.blur` vắng mặt trong PMS dù APK có trên `/system_ext/priv-app` (`archived runtime observation`: `F-4.01`, `F-4.05`) |
| **D4. Current readiness & synchronization** | Các bên liên quan đã khởi tạo xong và dùng chung `config_generation` hiện hành chưa? | `ScrimUtil.<clinit>` chạy sớm hơn `ServiceConnector.bindService()` (`archived runtime observation`: `S1c–S1d`, `inference`) |
| **D5. Isolation from unrelated decisions** | Đổi quyết định ở đơn vị này có chạm `ViewCache`, `NMS`, `DimmerExtImpl`, `OSense`, `Athena`, hoặc bề mặt khác không? | Đổi `persist.sys.oplus.anim_level=1` chạm `ViewCache` & `NMS` (`target static evidence`: `F-3.3-05`, `F-3.3-09`) |
| **D6. Performance evidence** | Có số đo thực tế trên `MT6835` (frame-time, jank, RAM, nhiệt) cho tuyến này chưa? | Chưa có benchmark 120 Hz nào cho `RMX3943` (`unknown`) |
| **D7. Fallback feasibility** | Có tồn tại đường lùi đọc được, nhất quán, không gây "trong suốt mồ côi" khi tuyến chính hỏng không? | Với `CAP-01`: fallback về `ta.gdc` (`target static evidence`). Với live blur: bắt buộc nền đặc/tô màu (`design requirement`) |

---

## 3. Logic 3 giá trị Strong Kleene (K3) & Siêu dữ liệu mâu thuẫn

### 3.1 Bảng chân trị K3 bắt buộc

| `A` | `B` | `AND(A, B)` | `OR(A, B)` | `NOT(A)` |
|---|---|---|---|---|
| `TRUE` | `TRUE` | `TRUE` | `TRUE` | `FALSE` |
| `TRUE` | `FALSE` | `FALSE` | `TRUE` | `FALSE` |
| `TRUE` | `UNKNOWN` | `UNKNOWN` | `TRUE` | `FALSE` |
| `FALSE` | `TRUE` | `FALSE` | `TRUE` | `TRUE` |
| `FALSE` | `FALSE` | `FALSE` | `FALSE` | `TRUE` |
| `FALSE` | `UNKNOWN` | `FALSE` | `UNKNOWN` | `TRUE` |
| `UNKNOWN` | `TRUE` | `UNKNOWN` | `TRUE` | `UNKNOWN` |
| `UNKNOWN` | `FALSE` | `FALSE` | `UNKNOWN` | `UNKNOWN` |
| `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` | `UNKNOWN` |

### 3.2 Quy tắc xử lý mâu thuẫn & Đánh giá tuyến độc lập

1. **Siêu dữ liệu mâu thuẫn (`contradiction_flag`):** Lưu **tách biệt** khỏi giá trị K3 (`NONE`, `ACTIVE_CONFLICT`, `DOC_CONFLICT`). Ví dụ: một vị từ bắt buộc vừa có nguồn báo `TRUE` vừa có nguồn báo `FALSE` mà chưa được giải quyết → giữ trạng thái `UNKNOWN` kèm `contradiction_flag=ACTIVE_CONFLICT`, **tuyệt đối không** cho phép chọn ứng viên (`design requirement`).
2. **Phân biệt 4 loại không-`TRUE`:**
   - **Absent evidence** (thiếu bằng chứng): ví dụ chưa có log `OplusDepthController` ở `anim_level=1` → `UNKNOWN` (`reason=NO_EVIDENCE`).
   - **Known negative** (âm tính đã xác minh): ví dụ `com.oplus.blur` vắng mặt trong PMS (`F-4.01`) → `FALSE` (`reason=VERIFIED_NEGATIVE`).
   - **Stale result** (kết quả hết hạn / thế hệ cũ): kết quả `TRUE` từ `process_generation` hoặc `config_generation` cũ → giáng cấp ngay về `UNKNOWN` (`reason=STALE_GENERATION`).
   - **Verified default** (mặc định đã xác minh trong code): ví dụ `com.oplus.appcompat.texture_effect.Enable` không khai báo và cả 5 reader dùng default `false` (`F-3.5-01`) → `FALSE` (`reason=VERIFIED_DEFAULT`), **không** nhầm với absent evidence.
3. **Đánh giá tuyến thay thế độc lập:** Nếu một năng lực có `Route 1` và `Route 2` (`OR(Route1, Route2)`), một `UNKNOWN` trên `Route 2` **không** được phép chặn `Route 1` nếu `Route 1` đã đạt `TRUE` đầy đủ 7 chiều (theo bảng `OR(TRUE, UNKNOWN) = TRUE`). Ngược lại, **không** gộp `Path B` (`BlurService`) vào kiểm định `CAP-01` (springs).
4. **Ba trục trạng thái tách biệt (không cấp quyền kích hoạt):**
   - `research_confidence`: độ tin cậy nghiên cứu (`CONFIRMED` / `NARROWED` / `UNRESOLVED` / `CONTRADICTED`).
   - `design_eligibility`: đủ điều kiện thiết kế (`PROCEED TO DETAILED DESIGN` / `DEFER FOR SPECIFIC EVIDENCE` / `PRESERVE STOCK`).
   - `activation_permission`: quyền kích hoạt runtime — **cố định là `DENIED` trong toàn bộ Phase 05.3**.

---

## 4. Từ điển vị từ thiết kế cốt lõi

> Các ID `P-*` dưới đây tham chiếu trực tiếp `phase-05-2-dependency-validation/model/minimal-requirements.md` và mở rộng thêm chiều `D4`–`D7` theo hợp đồng Phase 05.3.

| ID | Chiều | Định nghĩa ngắn & Nguồn | Owner / Scope | Cực tính | Hết hạn (Expiry) | Phản ví dụ / Điều kiện sai | Fallback | Trạng thái trên `RMX3943` |
|---|---|---|---|---|---|---|---|---|
| `P-01` | D2 | `ro.oplus.lightos == false` (`my_product`/`my_stock/build.prop`) | `init` / boot | Dương | Reboot / OTA | `RMX3943` đặt `true` | Giữ `*_low` anim | `FALSE` (`target static evidence`) |
| `P-03` | D2 | `MaterialColorManager.access$shouldSetTransparentColors() == true` (`anim_level <= 2` hoặc điều kiện `3`) | `SystemUI` / process | **Nguy hiểm (rủi ro C1)** | Restart SystemUI / theme | `anim_level == 4` | Giữ nền đục | `FALSE` ở `3`(KG)/`4`; `TRUE` ở `1`/`2` (`target static evidence`) |
| `P-04` | D2 | `NOT GaussBlurUtils.isGaussBlurDisabled()` (`config_feature.db`) | `AppFeatureProvider` → `SystemUI` | Dương | Restart SystemUI / reboot | Row `_id=50` tồn tại | `BlurTypeNon` / nền đặc | `FALSE` (`archived runtime observation`: `F-4.02`) |
| `P-05` | D3 | `com.oplus.blur` đã đăng ký PMS và bind được (`BlurService`) | `PMS` / boot scan | Dương | Package scan / process death | `app_v2.xml` `memory="4,6,8"` | `WallpaperBlurDrawable` / solid | `FALSE` (`archived runtime observation`: `F-4.01`, `F-4.04`) |
| `P-06` | D3/D4 | `AND(P-04, P-05, backend_alive_for_frame)` (chỉ dùng cho tuyến Path B) | `SystemUI` / frame | Dương | **Per-frame** khi mất bind | Bind chậm hoặc die giữa chừng | Nền đặc/tint đọc được | `FALSE` (`inference` + `F-4.02`) |
| `P-08` | D1 | `ta.gdx` reachable qua nhánh chọn spring Launcher (`CustomRectFSpringAnim.gdw()`) | `OplusLauncher` / transition | Dương | OTA / đổi `package_version` | Thiếu call site sau cập nhật APK | `ta.gdc` | `TRUE` tại nhánh `anim_level<=2`; **`UNKNOWN`** cho cô lập hẹp (`target static evidence`: `F-3.2-04`) |
| `P-11` | D1/D2 | `OplusAnimationUtils` chọn bộ XML đầy đủ (không `_low`) | `oplus-framework` / boot | Dương | Reboot | `platformAnimationLevel()==1` | `*_low` (162–283 ms) | `FALSE` (`target static evidence`: `F-3.5-03`) |
| `P-12` | D2 | `oplus.software.windowanimaiton.light == true` (giữ nguyên chính tả!) | `OplusFeatureConfigManager` / boot | **Chặn bo góc (C3)** | Reboot / OTA | Khai báo `true` ở `my_product` | Giữ `0.0f` đồng nhất | `TRUE` (`target static evidence`: `F-3.3-08`) |
| `P-15` | D2 | `coui_blur_enable && NOT is_immersive_theme` (`bools.xml`) | `SystemUI` / process | Dương | Đổi theme / overlay | `is_immersive_theme=true` | Tắt base blur COUI | `TRUE` (`target static evidence`: `ws3.5:55-57`) |
| `P-16` | D2/D3 | `texture_effect.Enable=true && system_material_stroke_enable=1` | `AppFeature` + `Settings.System` | Dương | Đổi Setting / restart | Feature vắng mặt, stroke=`0` | `PRESERVE STOCK` (`CAP-12`) | `FALSE` (`target static evidence`: `F-3.5-01`) |
| `P-18` | D5 | `NMS.IS_LOW_ANIM_LEVEL` giữ hành vi UX binder stock (`>=3`) | `system_server` / boot | Dương (bảo toàn) | Reboot | `persist.sys.oplus.anim_level<=2` | Giữ `anim_level>=3` | `TRUE` ở `3`/`4` (`target static evidence`: `F-3.3-05`) |
| `P-19` | D5 | `OplusViewCacheRusHelper.isDeviceEnableViewCache()` giữ nguyên stock | `system_server` / boot | Dương (bảo toàn) | Reboot | `persist.sys.oplus.anim_level==1` | Giữ `anim_level!=1` | `UNKNOWN` runtime `sDebugViewCache` (`target static evidence`: `F-3.3-09`) |
| `P-D4` | D4 | Đồng bộ `config_generation` & `lifecycle_state == STEADY` | Owner bề mặt / transition | Dương | Bất kỳ đổi config / rotate / restart | Chưa có kênh xác nhận liên-process | Giữ `stock` | `UNKNOWN` cho liên-process (`design requirement`) |
| `P-D6` | D6 | Bằng chứng hiệu năng đạt ngưỡng trên `MT6835` | Benchmark độc lập | Dương | Đổi build/driver | Không có số đo | Giữ `stock` | `UNKNOWN` (`unknown`) |
| `P-D7` | D7 | Fallback đặc/nhất quán có sẵn trước khi đổi trạng thái | Owner bề mặt | Dương | Đổi layout/theme | Không có đường lùi đọc được | Từ chối nâng cấp | `TRUE` cho `CAP-01`; **`UNKNOWN`/`FALSE`** cho transparency mới (`design requirement`) |

---

## 5. Minh họa 8 tình huống vòng đời bắt buộc (§3)

| Tình huống | Điều gì xảy ra với tuple / K3 | Hành vi bắt buộc của hợp đồng |
|---|---|---|
| **1. Cold start** | `lifecycle_state=COLD_START`, `P-06=UNKNOWN` (dù `P-04` chưa biết hay `TRUE`) | **Deferred → Stock fallback.** Không cho phép `P-03` (trong suốt) dựa trên kỳ vọng bind thành công. |
| **2. Stale positive result** | Cache cũ trả `P-05=TRUE` nhưng `config_generation` hoặc `process_generation` đã tăng | Đánh dấu `STALE_GENERATION` → hạ ngay về `UNKNOWN` → rơi về `fallback`. |
| **3. Process restart** | `OplusLauncher` restart (`process_generation: g1 → g2`), `SystemUI`/`system_server` vẫn ở `g1` | Mọi bằng chứng gắn `g1` hết hiệu lực với Launcher; `P-D4=UNKNOWN` nếu cần đồng bộ với `SystemUI`/`system_server`. |
| **4. Version mismatch** | `package_version` sau OTA không khớp hash đã phân tích `ta.gdx` / `OplusAnimationUtils` | Vô hiệu hóa `P-08` (`UNKNOWN`, `reason=VERSION_MISMATCH`) → giữ `stock` cho tới khi kiểm toán lại artifact. |
| **5. Out-of-order replies** | Yêu cầu `req#2` (sau đổi theme) trả về `FALSE` trước; `req#1` (cũ) trả về `TRUE` sau | So sánh đơn điệu `(config_generation, request_seq)`. **Bỏ `req#1`**, giữ `FALSE` của `req#2`. |
| **6. Loss during gesture** | Trong khi `lifecycle_state=IN_TRANSITION`, backend/quyền mất (`P-06: TRUE → FALSE`) | **Không** giữ nền trong suốt mồ côi. Chuyển ngay về fallback đọc được cho phần còn lại của chuyển cảnh hoặc hủy an toàn + cleanup đúng 1 lần. |
| **7. Late reply from old generation** | `reply(gen=1, val=TRUE)` đến sau khi hệ thống đã chuyển sang `gen=2` (rotate/restart/OTA) | Bộ lọc thế hệ (`if reply.gen < current.gen: discard`) loại bỏ im lặng và ghi log `LATE_DISCARDED`. |
| **8. Timeout ≠ support** | Truy vấn `P-05` hoặc `P-D4` hết thời gian chờ | Kết quả là `UNKNOWN` (`reason=TIMEOUT`), **tuyệt đối không** mặc định là `TRUE` hay "chắc có hỗ trợ". |

---

## 6. Bảng quyết định (Decision Table), Latching & Điều kiện tái đánh giá

| Trạng thái quyết định | Điều kiện K3 | Điều kiện mâu thuẫn | Quyết định đầu ra | Khi nào chốt (Latch)? | Khi nào phải tái đánh giá? |
|---|---|---|---|---|---|
| **`STOCK`** | `D1..D7` chưa được đề nghị thay đổi, hoặc `D2=FALSE` (chính sách cấm) | Bất kỳ | Giữ nguyên hành vi OEM stock | Suốt `config_generation` hiện hành | OTA, đổi `package_version`, đổi `Settings`/user pref, hoặc có hợp đồng mới |
| **`ELIGIBLE CANDIDATE`** *(chỉ ở mức thiết kế, chưa kích hoạt)* | `D1=TRUE AND D2=TRUE AND D3=TRUE AND D4=TRUE AND D5=TRUE AND D6=TRUE AND D7=TRUE` | `NONE` | Đủ điều kiện thiết kế chi tiết (`activation_permission` vẫn `DENIED`) | Chỉ chốt cho 1 `transition` sau khi khởi đầu gesture (`IN_TRANSITION`) nếu an toàn về mặt gián đoạn | Trước mỗi `transition` mới, khi đổi `config_generation`, rotate, restart, hoặc mất bất kỳ điều kiện D3/D4 nào |
| **`DEFERRED DECISION`** | Có ít nhất một chiều bắt buộc là `UNKNOWN` (absent/timeout/cold start) và không chiều nào là `FALSE` | `NONE` | Giữ `STOCK` tạm thời, ghi rõ blocker | Không latch `TRUE`; giữ `STOCK` cho đến khi có bằng chứng mới | Khi có tín hiệu hoàn tất khởi tạo, bản vá/artifact mới, hoặc hết chờ trong pha tương lai |
| **`FALLBACK`** | `D3=FALSE` hoặc `D4=FALSE` hoặc `D6=FALSE` trong khi ứng viên có `D7=TRUE` | Bất kỳ | Chạy đường lùi đã kiểm chứng (vd. `ta.gdc` cho spring, nền đặc cho surface) | Latch trong phần còn lại của khung hình/transition hiện tại để tránh nhấp nháy | Ở `transition` kế tiếp hoặc khi backend hồi phục về `STEADY` ở `config_generation` mới |
| **`INVALIDATED EVIDENCE`** | `contradiction_flag=ACTIVE_CONFLICT` **hoặc** `STALE_GENERATION` **hoặc** `VERSION_MISMATCH` | `ACTIVE_CONFLICT` hoặc hết hạn | **Tước quyền ứng viên → `STOCK`**, ghi nhận `blocker` | Vô hiệu hóa ngay lập tức cho thế hệ cũ | Chỉ sau khi mâu thuẫn được giải quyết hoặc re-verify trên đúng build/version |

> **Quy tắc khóa chéo (`design requirement`):** Nếu tính nhất quán liên-process (`P-D4`) không thể xác lập được bằng bằng chứng thực tế, **giữ `STOCK`** và ghi lại đúng blocker thiếu kênh đồng bộ.
