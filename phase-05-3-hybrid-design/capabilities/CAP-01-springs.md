# CAP-01 — Hợp đồng thiết kế khả năng: Advanced Springs (`OplusLauncher` home-return / app-close)

> **Phán quyết (Verdict):** **`DEFER FOR SPECIFIC EVIDENCE`**  
> **Thiết bị / Firmware mục tiêu:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), SoC `MT6835`, profile `GDPR_realme-Light` (`inherited report`).  
> **Phạm vi tài liệu:** Chỉ tài liệu thiết kế ngoại tuyến (§10). Không chứa mã nguồn, hook, patch, preset hay chỉ dẫn kích hoạt.

---

## 1. Tương tác duy nhất được chọn

- **Tương tác:** Cử chỉ **đóng ứng dụng / quay về màn hình chính (app-close / home-return gesture)** trong `com.android.launcher` (`SwipeToHomeAnimCreator` / `AppCloseAnimatorCreator` → `CustomRectFSpringAnim`) (`target static evidence` — `ws3.2-launcher.md` §2.1–2.2, `F-3.2-03`).
- **Lý do chọn tương tác này:** Đây là tương tác duy nhất trong `OplusLauncher` có đường rẽ bảng thông số lò xo (`ta.gdc` vs `ta.gdx`) được xác minh trực tiếp trong mã nguồn đã trích xuất mà **không** cần đụng tới pipeline blur của `SystemUI` hay `com.oplus.blur` (`inference`).

### Ràng buộc định danh bị làm rối (R8) với mã băm artifact

| Thành phần | Artifact | SHA-256 | Class / Method | Nhãn bằng chứng |
|---|---|---|---|---|
| Bộ nhớ đệm tier | `dump/com.android.launcher__system_ext__OplusLauncher.apk` (`classes2.dex`) | `5b18a28993d5eacc89610fbb46dfd53aa298bbc14f3aa75746e7d35be24c11ff` | `ui.gdg.gda()` / `gdg()` / `gdf(int)` / `gdi(Context)` | `target static evidence` (`F-3.2-01`, `F-3.2-02`) |
| Bộ chọn cấu hình lò xo | Cùng APK trên (`classes2.dex`) | `5b18a28993d5eacc89610fbb46dfd53aa298bbc14f3aa75746e7d35be24c11ff` | `ui.gdc.gdb()` / `gdf()` / `gdg()` / `gde()` / `gda()` | `target static evidence` (`F-3.2-03`) |
| Đối tượng hoạt ảnh | Cùng APK trên (`classes2.dex`) | `5b18a28993d5eacc89610fbb46dfd53aa298bbc14f3aa75746e7d35be24c11ff` | `CustomRectFSpringAnim.gdw()` (`CustomRectFSpringAnim.java:1510-1590`) | `target static evidence` (`F-3.2-03`) |
| Bảng thông số đích | Cùng APK trên (`classes2.dex`) | `5b18a28993d5eacc89610fbb46dfd53aa298bbc14f3aa75746e7d35be24c11ff` | `ta.gdc` (LightOS: `ti.gdb` open, `ti.gda` close) vs `ta.gdx` (Flagship: `ti.gdo` open, `ti.gdn` close) | `target static evidence` (`F-3.2-03`) |
| Bộ điều phối nền | Cùng APK trên (`classes2.dex`) | `5b18a28993d5eacc89610fbb46dfd53aa298bbc14f3aa75746e7d35be24c11ff` | `wi.gde` (`BaseAnimationEngine`), `wi.gdf` (`ContentAnimConfig`), `AbsAnimation<T>` | `target static evidence` (`F-3.2-07`, `F-3.2-08`) |
| Đối chiếu `OplusAnimationUtils` | `dump/framework/oplus-framework.jar` | `2a28d4afc87b29ec1185334be2f46f16f98a31460b3a3900abf8b9a43b5b6db7` | `OplusAnimationUtils.getPlatformAnimation()` | `target static evidence` (`F-3.5-03`) |

- **Chủ sở hữu (Owner):** Tiến trình `com.android.launcher` (`OplusLauncher.apk`).
- **Chuỗi gọi (Caller → Branch → Object):** `QuickstepTransitionManager` → `LightAnimInterceptor` (`ui.gdc.gda() == false` trên mọi mức `1`–`4` của `RMX3943`) → `AppCloseAnimatorCreator` / `SwipeToHomeAnimCreator` → `CustomRectFSpringAnim.gdw()` → `ui.gdc.gdb()` chọn bảng `wVar` (`ta.gdc` hoặc `ta.gdx`) (`target static evidence`).
- **Thuộc tính & bề mặt nhận (Animated property & receiving surface):** Tọa độ/kích thước khung `RectF` (`centerX`, `rectY`, `width`, `rectRadio`), bán kính góc (`radius`) và độ mờ (`alpha`) của cửa sổ ứng dụng đang thu về icon/workspace (`FloatingIconView` / leash surface) (`target static evidence` + `inherited report` từ Phase 01 `animation/spring-physics.md`).

---

## 2. So sánh toàn bộ trường thông số (`ta.gdc` vs `ta.gdx`)

| Trường thông số | `ta.gdc` (`anim_level` `3`/`4` — stock `RMX3943`) | `ta.gdx` (`anim_level` `1`/`2` — ứng viên) | Trạng thái bằng chứng |
|---|---|---|---|
| **Config holder (close)** | `ti.gda` | `ti.gdn` | `target static evidence` (`F-3.2-03`) |
| **Stiffness (`centerX/rectY/width/rectRadio`, close)** | `750.0f` (speed 0) / `550.0f` (speed 1) | `250.0f` (speed 0) / `160.0f` (speed 1) | `target static evidence` |
| **Damping ratio (close)** | `1.0f` (critically damped, không nảy) | `0.84f` (underdamped, dao động đàn hồi) | `target static evidence` |
| **Corner radius spring (close)** | Theo stiffness close | `400.0f` / `300.0f` | `target static evidence` |
| **Alpha stiffness & delay (close)** | `1000.0f`, delay `20 / 85 ms` | `3000.0f, d=1.0f`, delay `110 / 140 ms` | `target static evidence` |
| **Đơn vị đo (units)** | Float AndroidX `SpringForce` stiffness/damping | Tương tự | `inference` (từ Phase 01 `spring-physics.md`, chưa đối chiếu lại smali `RMX3943`) |
| **Vận tốc đầu (initial velocity)** | **`UNKNOWN`** | **`UNKNOWN`** | `unknown` |
| **Hệ số `getRateStiffness()` / time scaling** | **`UNKNOWN`** | **`UNKNOWN`** | `unknown` |
| **Ngưỡng kết thúc (termination threshold)** | **`UNKNOWN`** | **`UNKNOWN`** | `unknown` |
| **Hệ tọa độ (coordinate space)** | **`UNKNOWN`** | **`UNKNOWN`** | `unknown` |
| **Giới hạn overshoot** | Không overshoot (`d=1.0`) | Có overshoot (`d=0.84`), biên độ cụ thể **`UNKNOWN`** | `inference` / `unknown` |
| **Cập nhật mục tiêu (target updates / retarget)** | Qua `AbsAnimation<T>` (generic) | Qua `AbsAnimation<T>`, công thức cụ thể **`UNKNOWN`** | `target static evidence` / `unknown` |
| **Quyền hủy & dọn dẹp (cancellation / cleanup)** | **`UNKNOWN`** | **`UNKNOWN`** | `unknown` |
| **Nội suy phụ (interpolator)** | `RECENT_LAUNCH_TASK_INTERPOLATOR = gdp(0.5, 0.0)` | `gdp(0.7, 0.0)` (tại mức `1`/`2`) | `target static evidence` (`F-3.2-04`) |
| **Tiêu thụ thực tế trên home-return** | Đã xác minh đường gọi chọn `ta.gdc` qua `CustomRectFSpringAnim.gdw()` | Chưa có bằng chứng runtime xác nhận mọi trường của `ta.gdx` đều được tiêu thụ nguyên vẹn trong `RMX3943` | `target static evidence` / `unknown` |

---

## 3. Phân tích hiệu ứng phụ anh em (Sibling Effects) & Trạng thái dùng chung

| Hiệu ứng phụ | Có bị kéo theo nếu chỉ đổi tham số riêng cho `CustomRectFSpringAnim`? | Có bị kéo theo nếu đổi `ui.gdg.gda()` / `persist.sys.oplus.anim_level=1`? | Bản chất chia sẻ | Nhãn bằng chứng |
|---|---|---|---|---|
| `ui.gdg.gdi()` → `OplusDepthController.setBlur()` (yêu cầu SF blur, bỏ `OplusStaticBlurView`) | **Không** (nếu giữ nguyên `ui.gdg`) | **Có** (kích hoạt `C2`, `C5`) | Shared lookup | `target static evidence` (`F-3.2-02`) |
| `com.android.launcher.light_weight_os` (Recents `250 ms`, folder, tắt wallpaper zoom-out) | **Không** | **Không** (bị khóa bởi XML) | Shared feature | `target static evidence` (`F-3.2-05`) |
| `OplusAnimationUtils` (`*_low`: `283/162/183 ms`, linear exit) | **Không** | **Không** (khóa bởi `ro.oplus.lightos=true`) | Shared platform API | `target static evidence` (`F-3.5-03`) |
| `OplusWindowAnimationManager.getWindowCornerRadius()` (`0.0f`) | **Không** | **Không** (khóa bởi `oplus.software.windowanimaiton.light`) | Shared feature | `target static evidence` (`F-3.3-08`) |
| `ui.gdc.gdb()` có caller nào khác ngoài `CustomRectFSpringAnim.gdw()` không? | **`UNKNOWN`** | **Có** | Shared lookup (chưa kiểm kê hết caller) | `unknown` |
| `ta.gdx` là đối tượng bất biến hay shared mutable state? | **`UNKNOWN`** | **`UNKNOWN`** | Cần kiểm tra bytecode `ta.gdx` | `unknown` |
| `SystemUI` (`MaterialColorManager`, `ScrimUtil`, `OplusBlurStartable`) | **Không** | **Có** (kích hoạt `C1`, `C6`) | Cross-process | `target static evidence` |
| `OplusViewCacheRusHelper` / `NMS.IS_LOW_ANIM_LEVEL` / `DimmerExtImpl` | **Không** | **Có** (tắt ViewCache ở `1`, mất UX boost ở `1`/`2`, ngừng bỏ dim) | Cross-process (`system_server`) | `target static evidence` (`F-3.3-04`, `F-3.3-05`, `F-3.3-10`) |

---

## 4. So sánh 3 phương án thiết kế khái niệm

| Tiêu chí | Phương án A: Giữ nguyên stock (`ta.gdc`) | Phương án B: Chỉ chọn bảng `ta.gdx` cho `CustomRectFSpringAnim` của một tương tác | Phương án C: Bật toàn bộ nhánh mức `1` (`anim_level=1`) — phản ví dụ |
|---|---|---|---|
| **Đầu vào thay đổi** | Không có | Chỉ đối tượng tham số per-animation (giả định) | `persist.sys.oplus.anim_level=1` toàn cục |
| **Bảng lò xo home-return** | `ta.gdc` (`550/750, d=1.0`) | `ta.gdx` (`160/250, d=0.84`, alpha `110–140 ms`) | `ta.gdx` |
| **Rủi ro `C1`–`C6`** | Không phát sinh mới (giữ `3`/`4` nhất quán) | Không tạo `C1`, `C2`, `C3`, `C5`, `C6`; **vẫn kế thừa `C4`** (lò xo flagship trên transition `_low` `183 ms` linear exit) | Kích hoạt đồng loạt **`C1`, `C2`, `C3`, `C4`, `C5`, `C6`** |
| **Tác động `ViewCache` / `NMS` / `DimmerExtImpl`** | Không đổi | Không đổi | Mất `ViewCache`, mất UX boost, ngừng bỏ dim |
| **Độ cô lập** | Hoàn chỉnh | **Cao nhất về mặt lý thuyết**, nhưng chưa chứng minh được `ta.gdx` không chia sẻ trạng thái mutable | **Thất bại hoàn toàn** |
| **Khả thi hiện tại** | Sẵn sàng (`PRESERVE STOCK`) | Chưa đủ bằng chứng bytecode để chốt thiết kế chi tiết | **Bị bác bỏ** |

---

## 5. Rà soát các tình huống biên cử chỉ (Edge Cases)

*(Yêu cầu thiết kế `design requirement` — chưa có bằng chứng runtime trên `RMX3943`.)*

| Tình huống | Yêu cầu liên tục & quyền sở hữu | Rủi ro khi dùng `ta.gdx` (`d=0.84`, alpha delay `110–140 ms`) | Mức bằng chứng |
|---|---|---|---|
| **Drag & release** | Bảo toàn vị trí và truyền vận tốc tay (velocity handoff) vào lò xo | `UNKNOWN` công thức vận tốc đầu | `unknown` |
| **Interrupted return & immediate relaunch** | Một chủ sở hữu hủy (cancel) duy nhất; dọn dẹp đúng một lần | Alpha delay dài (`110–140 ms`) có thể giữ lớp ứng dụng mờ đục lâu hơn khung `183 ms` `_low` khi mở lại tức thì | `inference` |
| **Direction reversal** | Không nhảy giật vị trí khi đảo chiều | Cần xác minh `AbsAnimation` / `CustomRectFSpringAnim` retarget | `unknown` |
| **Rotation** | Hủy hoặc đồng bộ lại tọa độ khi xoay màn hình | `oplus.software.windowanimaiton.light` dùng rotation animation nhẹ | `target static evidence` / `unknown` |
| **Target disappearance** | Rơi về vị trí workspace hợp lệ nếu icon/task biến mất | Chưa có bytecode cleanup | `unknown` |
| **Reduced motion / disabled animator** | Bắt buộc tôn trọng `animator_duration_scale=0` | `UNKNOWN` liệu `CustomRectFSpringAnim` có bỏ qua hay không | `unknown` |
| **Failure trước chuyển động vs trong chuyển động** | Trước motion → dùng thẳng `ta.gdc`; trong motion → hoàn tất/hủy sạch với `ta.gdc`, không ghi đè nửa chừng | Cần chứng minh đối tượng tham số per-animation không mutable dùng chung | `design requirement` |

---

## 6. Phản chứng mạnh nhất & Quan sát đầu tiên có thể đảo ngược phán quyết

- **Phán quyết cuối cùng cho `CAP-01`:** **`DEFER FOR SPECIFIC EVIDENCE`**
- **Bằng chứng mạnh nhất chống lại việc triển khai ngay (`PROCEED TO DETAILED DESIGN`):**
  1. Kho bằng chứng ngoại tuyến hiện **thiếu** các trường cốt lõi của `ta.gdx`/`ta.gdc` (`initial velocity`, `termination threshold`, `getRateStiffness()`, `coordinate space`, `cancellation/cleanup`) và chưa chứng minh được `ta.gdx` không phải **shared mutable state** hay `ui.gdc.gdb()` không có caller anh em khác.
  2. Kế thừa **mâu thuẫn `C4`** về mặt thiết kế: lò xo đàn hồi mềm `160/250, d=0.84` với alpha delay `110–140 ms` vẫn phải chạy cạnh `OplusAnimationUtils` `_low` (`183 ms`, `linear` exit) và Recents `250 ms` (`light_weight_os=true`).
- **Quan sát / artifact đầu tiên có thể đảo ngược sang `PROCEED TO DETAILED DESIGN`:** Trích xuất smali/Java đầy đủ của `CustomRectFSpringAnim`, `ta.gdc`, `ta.gdx` và mọi caller của `ui.gdc.gdb()` từ đúng `OplusLauncher.apk` (`SHA-256: 5b18a289...`) để xác minh: (a) bảng `ta.gdx` bất biến / per-animation, (b) toàn bộ field thông số & đường hủy sạch, và (c) không có nhánh phụ kéo theo blur hay Recents.
