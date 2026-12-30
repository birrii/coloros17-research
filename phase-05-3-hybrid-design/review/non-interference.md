# Đánh giá Không Can Thiệp (`Non-Interference Review`) & Kiểm toán `C1`–`C6`

> **Phạm vi Phase 05.3:** Tài liệu đánh giá thiết kế chỉ đọc (documentation only). **Không** triển khai mã, **không** chạy thử nghiệm thiết bị, **không** đề xuất đổi `persist.sys.oplus.anim_level` hay bất kỳ `ro.*` / `AppFeature` / `app_v2.xml` nào. Mọi giá trị nền (`persist.sys.oplus.anim_level`, `ro.oplus.lightos`, `ro.oplus.lightos.ams`, `ro.oplus.animationlevel`, `ro.oplus.gaussianlevel`, feature toàn cục, policy gói, `AppFeature`) được giữ cố định ở trạng thái quan sát ban đầu (`RMX3943_17.0.0.110(EX01)`, `getprop` snapshot `anim_level=3`, **không** suy diễn giá trị xuất xưởng từ ảnh chụp màn hình).
>
> **Cảnh báo bắt buộc (§7):** *Chính sách cố định (fixed policy) ≠ tải GPU, băng thông bộ nhớ, frame pacing hay năng lượng giống hệt nhau.*
>
> **Nhãn bằng chứng chuẩn:** `target static evidence` | `archived runtime observation` | `inherited report` | `inference` | `design requirement` | `unknown`.

---

## 1. Ma trận không can thiệp (15 mục bắt buộc)

Quy ước đánh giá: **`unchanged by evidence`** (có bằng chứng không đọc cùng input/branch) | **`predicted change`** (có thể đổi do cùng branch hoặc tải rendering/physics) | **`unknown`** (thiếu bằng chứng hoặc thiếu reader) | **`outside reachable scope`** (nằm ngoài phạm vi thực thi của ứng viên).

| # | Hệ thống / Chính sách bảo vệ | `CAP-01` đơn lẻ (Advanced springs — chỉ **1** tương tác Launcher) | `CAP-04` đơn lẻ (Window corners — phối hợp `SmoothRounded` + `windowanimaiton.light`) | `CAP-01` + `CAP-04` kết hợp | Lý do & Bằng chứng |
|---|---|---|---|---|---|
| 1 | **`ViewCache`** (`OplusViewCacheRusHelper`) | `unchanged by evidence` *(chỉ nếu KHÔNG đổi `persist.sys.oplus.anim_level`)* | `unchanged by evidence` | `unchanged by evidence` | `OplusViewCacheRusHelper` đọc `persist.sys.oplus.anim_level` trong `<clinit>` (`oplus-services.jar`, tắt duy nhất ở `1`) (`target static evidence`, `F-3.3-09`). Không đổi property toàn cục → policy giữ nguyên. *(Lưu ý: `sDebugViewCache` runtime là `unknown`.)* |
| 2 | **`NMS` UX binder behavior** (`NotificationManagerService.IS_LOW_ANIM_LEVEL`) | `unchanged by evidence` | `unchanged by evidence` | `unchanged by evidence` | Đọc `persist.sys.oplus.anim_level >= 3` trong `services.jar:<clinit>` (`target static evidence`, `F-3.3-05`). Không đổi property → giữ nguyên `OplusUIFirstManager` UX boost. |
| 3 | **`DimmerExtImpl`** (`shouldSkipDimAnimation`) | `unchanged by evidence` | `unchanged by evidence` | `unchanged by evidence` | Đọc `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` (`oplus-services.jar:<clinit>`) (`target static evidence`). Giữ nguyên skip dim khi property không đổi. |
| 4 | **Activity / window timing** (`OplusAnimationUtils` `_low` 283/162/183 ms) | `unchanged by evidence` *(nhưng lệch nhịp `C4`!)* | `unchanged by evidence` | `unchanged by evidence` *(lệch nhịp `C4`!)* | `OplusAnimationUtils.getPlatformAnimation()` ghim theo `OplusPlatformLevelUtils.getPlatformAnimationLevel()==1` (`ro.oplus.lightos=true`) (`target static evidence`, `F-3.3-02`, `F-3.5-03`). **Cảnh báo:** `CAP-01` dùng `ta.gdx` (kéo dài alpha delay 110–140 ms) cạnh `_low` ngắn tạo ra **`C4`**! |
| 5 | **`WallpaperBlurDrawable`** (`ScrimControllerExImp`) | `unchanged by evidence` | `unchanged by evidence` | `unchanged by evidence` | `ScrimControllerExImp` thuộc `SystemUI.apk`, đọc `ScrimUtil.isLowGaussianLevel()` (`target static evidence`, `F-3.1-07`). |
| 6 | **Scrims** (`OverviewState` / `BackgroundAppState` / SystemUI scrims) | `predicted change` *(nếu đổi `ui.gdc` rộng)* / `unchanged by evidence` *(nếu chỉ đổi bảng spring `ta.gdx`)* | `unchanged by evidence` | `predicted change` *(tùy ranh giới `CAP-01`)* | Nếu chọn toàn bộ nhánh `ui.gdc` bậc cao hơn, `OverviewState` / `BackgroundAppState` và scrim fade (`SwipeToHomeAnimCreator:664`) sẽ đổi theo (`target static evidence`, `ws3.2` §1.3). |
| 7 | **Launcher wallpaper requests** (`OplusDepthController.setBlur` / `ui.gdg.gdi()`) | `unchanged by evidence` *(nếu CHỈ thay `ta.gdx`)* / **`predicted change`** *(nếu mở nhánh `ui.gdg.gdf(1)`)* | `unchanged by evidence` | **`predicted change`** *(tùy ranh giới `CAP-01`)* | `OplusDepthController.setBlur` kiểm tra `ui.gdg.gdi()` (chỉ `true` ở `anim_level==1`, `target static evidence`, `F-3.2-02`). **Mở rộng nhánh `CAP-01` lên `gdf(1)` sẽ kéo theo yêu cầu SF blur và bỏ `OplusStaticBlurView` (`C2`/`C5`).** |
| 8 | **Package availability** (`/my_stock/etc/config/app_v2.xml`, `com.oplus.blur`) | `outside reachable scope` | `outside reachable scope` | `outside reachable scope` | Quyết định lúc quét gói/boot (`archived runtime observation`, `F-4.01`). |
| 9 | **`OSense`** (`persist.sys.oplus.osense.version=3.00`) | `unchanged by evidence` *(policy)*; **`unknown`** *(phản ứng tải frame)* | `unchanged by evidence` *(policy)* | `unchanged by evidence` *(policy)*; **`unknown`** *(tải)* | Không thấy consumer `anim_level` trong `OSense` XML (`inherited report`, `non-ui-impact.md`), nhưng `sys_osense_scene_event_config.xml` chưa được đọc đầy đủ (`unknown`). |
| 10 | **`Athena`** (`com.oplus.athena`) | `unchanged by evidence` | `unchanged by evidence` | `unchanged by evidence` | Dựa vào `athena.*` app-features (`athena.ams.max.cached.processes`, `athena.kill.light.os`) (`inherited report`, `occurrences.jsonl`). |
| 11 | **`Hans` / `OFreezer`** (`OplusHansManager`) | `unchanged by evidence` | `unchanged by evidence` | `unchanged by evidence` | Độc lập (`oplus.software.hans_ab_kill_policy`, `cgroup.freeze`) (`inherited report`). |
| 12 | **`NandSwap`** (`persist.sys.oplus.nandswap`) | `unchanged by evidence` | `unchanged by evidence` | `unchanged by evidence` | Độc lập (`cfg=4,6,10`, `swapsize=10`) (`archived runtime observation` / `inherited report`). |
| 13 | **`FPSGO` / `oiface`** (`init.svc.fpsgo`, `init.svc.oiface`) | `unchanged by evidence` *(policy)*; **`predicted change`** *(frame pacing/boost)* | `unchanged by evidence` *(policy)*; **`unknown`** *(clipping GPU cost)* | **`predicted change`** *(pacing)* / **`unknown`** *(GPU)* | Policy giữ nguyên, nhưng spring `ta.gdx` (`d=0.84`, alpha delay `110–140ms`) kéo dài thời gian chuyển động và có thể thay đổi chu kỳ boost `FPSGO`/`oiface` (`inference`). |
| 14 | **Power policies** | `unchanged by evidence` *(policy)*; **`unknown`** *(năng lượng thực)* | `unchanged by evidence` *(policy)*; **`unknown`** *(GPU overdraw)* | `unchanged by evidence` *(policy)*; **`unknown`** *(tổng năng lượng)* | Không đổi chính sách pin, nhưng chưa có số đo mAh/frame trên `MT6835` (`unknown`). |
| 15 | **Thermal policies** | `unchanged by evidence` *(policy)*; **`unknown`** *(nhiệt duy trì)* | `unchanged by evidence` *(policy)*; **`unknown`** *(nhiệt GPU)* | `unchanged by evidence` *(policy)*; **`unknown`** *(nhiệt duy trì)* | Không đổi ngưỡng nhiệt, nhưng kéo dài animation/clipping bo góc có thể ảnh hưởng sustained perf (`unknown`). |

> **Lưu ý về `ro.oplus.lightos.ams`:** **0 kết quả** trong toàn bộ repo và `external_dumps/` (`unknown`). Do đó **không** có tuyên bố cô lập nào dựa trên việc "không thấy consumer".

---

## 2. Kiểm tra lại `C1`–`C6` (dùng đúng định nghĩa hiệu chỉnh của Phase 05.2)

| Conflict | Mô tả chuẩn Phase 05.2 | `CAP-01` đơn lẻ | `CAP-04` đơn lẻ | `CAP-01` + `CAP-04` | Phân tích |
|---|---|---|---|---|---|
| **C1** | `MaterialColorManager` ghi fill=`0` ở `1`/`2` (hoặc `3` ngoài keyguard) khi `gauss_blur_disabled=true` & `com.oplus.blur` thiếu | **`avoids`** (mới) / **`inherits`** (nếu baseline đã là `3` ngoài keyguard hoặc `1`/`2`) | **`avoids`** (mới) / **`inherits`** (baseline) | **`inherits`** (baseline) | Không chạm `SystemUI` `MaterialColorManager` nếu giữ nguyên `persist.sys.oplus.anim_level`. |
| **C2** | Launcher `ui.gdg::gdi()` gửi yêu cầu SF blur CHỈ ở `anim_level==1` trong khi `OplusBlurViewUtils.isSupportBlur()==false` | **`avoids`** *(chỉ nếu thay `ta.gdx`)* / **`creates`** *(nếu mở rộng `ui.gdg.gdf(1)`!)* | **`avoids`** | **`cannot exclude`** *(nếu `CAP-01` chạm `ui.gdg`)* | Ranh giới an toàn phụ thuộc việc `CAP-01` **không** được đụng tới `ui.gdg.gdf(1)` / `gdi()`. |
| **C3** | `OplusSmoothRoundedManager`/`RoundCornerUtil` bật G2 smooth corners (`<3`) khi `OplusWindowAnimationManager` ép `0.0f` (`oplus.software.windowanimaiton.light`) | **`avoids`** *(nếu không đổi `OplusSmoothRoundedManager`)* | **`creates`** *(nếu chỉ đổi 1 phía!)* / **`cannot exclude`** *(nếu thiếu đồng bộ 2 tiến trình)* | **`creates`** / **`cannot exclude`** | **Điểm yếu chí tử của `CAP-04`:** không thể phối hợp chỉ bằng một cờ cục bộ mà không đổi `oplus.software.windowanimaiton.light` hoặc thêm đồng bộ liên tiến trình chưa được kiểm chứng. |
| **C4** | Launcher `ta.gdx` (250/160, `d=0.84`, delay `110–140 ms`) ghép với `OplusAnimationUtils` `_low` (`162–283 ms`, linear exit) | **`creates`** *(trực tiếp!)* | **`avoids`** | **`creates`** *(trực tiếp!)* | **Phát hiện loại trừ (disqualifying/narrowing) cho `CAP-01`:** ngay cả khi cô lập hoàn toàn `ta.gdx` ở đúng 1 tương tác Launcher, đường cong/damping/duration của `ta.gdx` **vẫn đối lập** với `_low` (`162–283 ms`) của `OplusAnimationUtils`! |
| **C5** | Launcher bỏ `OplusStaticBlurView` ở `anim_level==1` (Path C — `doc_inconsistency` ở RHS Phase 05.1) | **`avoids`** *(chỉ `ta.gdx`)* / **`creates`** *(nếu mở `ui.gdg.gdi()`)* | **`avoids`** | **`cannot exclude`** *(nếu chạm `ui.gdg`)* | Chỉ phát sinh nếu `CAP-01` dùng nhánh `ui.gdg.gdf(1)`. |
| **C6** | `COUIMaterialStateManager` bật một phần (`MATERIAL_BLUR_ENABLE=true`, `stroke_enable=0`, `texture_effect.Enable=false`) khi `1<=level<3` | **`avoids`** (mới) / **`inherits`** (nếu baseline `1`/`2`) | **`avoids`** (mới) / **`inherits`** | **`inherits`** (baseline) | Độc lập với spring và corner nếu không đổi `persist.sys.oplus.anim_level`. |

---

## 3. Kịch bản bác bỏ (Falsifying Scenarios) cho từng tuyên bố cô lập

1. **Tuyên bố cô lập `CAP-01` ("chỉ đổi spring table cho 1 tương tác home-return"):**
   - *Kịch bản bác bỏ:* Kiểm tra tĩnh hoặc runtime cho thấy `CustomRectFSpringAnim.gdw()` lấy bảng `ta.gdx` từ một **biến static/singleton mutable dùng chung** (hoặc nhánh `ui.gdc.gdb()` đồng thời thay đổi `OverviewState` scrim / `SwipeToHomeAnimCreator:664` / `Interpolators.gdp`) → mọi chuyển động mở/đóng/Recents khác đều đổi theo, **bác bỏ tuyên bố cô lập**.
2. **Tuyên bố cô lập `CAP-04` ("đồng bộ bo góc chỉ trên 1 transition"):**
   - *Kịch bản bác bỏ:* Bất kỳ cửa sổ nền, popup (`InternalPopupWindowExtImpl.shouldUseSmoothCorner()` đảo ngược `>3`), snapshot task leash, hoặc ứng dụng bên ngoài transition đó bị đổi bán kính hoặc lộ góc vuông (`0.0f` vs G2 smooth) → **bác bỏ tuyên bố cô lập**.
3. **Tuyên bố không ảnh hưởng Non-UI ("`OSense`/`Athena`/`NMS`/`ViewCache` giữ nguyên"):**
   - *Kịch bản bác bỏ:* Để đổi `ta.gdx` hoặc `SMOOTH_ON`, cơ chế bắt buộc phải sửa `persist.sys.oplus.anim_level` hoặc `ro.oplus.lightos` → `NMS.IS_LOW_ANIM_LEVEL` mất UX boost, `ViewCache` tắt ở `1`, `DimmerExtImpl` đổi ngay → **bác bỏ tuyên bố cô lập**.

---

## 4. Kết luận phản biện chéo hệ thống con

- **`CAP-01`:** **Không** chạm `C1`/`C6`/`ViewCache`/`NMS`/`DimmerExtImpl` nếu giữ nguyên `persist.sys.oplus.anim_level`, **nhưng trực tiếp tạo ra `C4`** (lệch vocabulary giữa `ta.gdx` và `_low` `162–283 ms`) và phải tránh hoàn toàn nhánh `ui.gdg.gdf(1)` (để không tạo `C2`/`C5`).
- **`CAP-04`:** **Không** đạt cô lập an toàn trên bằng chứng hiện có vì **`OplusWindowAnimationManager.getWindowCornerRadius()` phụ thuộc feature toàn cục `oplus.software.windowanimaiton.light` (`0.0f`)**, tạo rủi ro **`C3`** nếu chỉ thay 1 phía; chưa có cơ chế đồng bộ liên tiến trình đã được kiểm chứng.
