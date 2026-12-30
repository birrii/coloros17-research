# Kiểm toán Xung đột C1–C6 (Phase 05.2)

> **Quy tắc kiểm toán:** Giữ nguyên ID gốc `C1`–`C6` từ `phase-05-lightos-architecture/dependencies/conflicts.md`, `database/lightos.db` (`conflicts`), và `dependencies/graph.json` (`E-0104`–`E-0109`). Không gán `C1`–`C6` cho giả thuyết mới. Báo cáo **sai lệch của Phase 05.1 trước** khi diễn giải từng xung đột.

---

## 0. Các sai lệch của Phase 05.1 phát hiện trước khi diễn giải

| # | Xung đột | Sai lệch trong Phase 05.1 (`conflicts.md` / `lightos.db` / `graph.json`) | Bằng chứng gốc Phase 03/04 | Cách hiệu chỉnh |
|---|---|---|---|---|
| D1 | **C2** (`E-0084`) | Ghi trigger `persist.sys.oplus.anim_level <= 2` và `src_node_id = ui.gdg::gda`. | `ws3.2-launcher.md` §1.1 & §2.3 (baksmali): `ui.gdg.gdj()` gọi `ui.gdg.gdf(1)` (**CHỈ `anim_level == 1`**). Hàm kiểm tra ở `OplusDepthController` là `ui.gdg::gdi`, không phải `gda`. | **Thu hẹp (NARROWED):** C2 chỉ xảy ra ở `anim_level == 1`, **không** xảy ra ở `anim_level == 2`. |
| D2 | **C5** (`E-0090`) | (a) Ghi trigger `anim_level in {1, 2}`. (b) Ghép Launcher bỏ `OplusStaticBlurView` với **SystemUI** bỏ `Blur.initBlur()` / `com.oplus.blur`. | (a) `OplusDepthController.setBlur` chỉ bỏ `mStaticBlurView.setAlpha(f9)` khi `ui.gdg.gdi() == true` (**CHỈ `anim_level == 1`**). (b) `OplusDepthController` gọi `OplusBlurManager.setBackgroundBlurRadius()` (Path C — **SurfaceFlinger**), KHÔNG đi qua `com.oplus.blur` (Path B). | **Thu hẹp + Tách đường dẫn (NARROWED / DOC_INCONSISTENCY ở RHS):** C5 chỉ reachable ở `anim_level == 1` và RHS thực sự gây nghi vấn là `OplusBlurViewUtils.isSupportBlur()=false` / khả năng SF nhận `OplusBlurParam`, không phải `SystemUI Blur.initBlur`. |
| D3 | **C1** (`E-0080`/`E-0081`) | `conflicts.md` trích dẫn `160/160 layer backgroundBlurRadius = 0` như bằng chứng trực tiếp của C1; đồng thời gộp `"3 outside keyguard"` ngang hàng với `1`/`2`. | `evidence-log.md` (`S0.2`, `S1d`) chụp `160/160 = 0` ở **`anim_level = 3`** (không ghi cảnh hiển thị). `ws3.6` R7 chứng minh tier `3` vẫn giữ `WallpaperBlurDrawable` bên dưới ở `ScrimControllerExImp`. | **Thu hẹp (NARROWED):** C1 nghiêm trọng nhất ở `anim_level in {1, 2}`; ở tier `3` cần phân biệt rõ có `WallpaperBlurDrawable` lót. Snapshot `160/160` chỉ là bối cảnh ở tier `3`. |
| D4 | **C3** (`E-0086`) | `graph.json` ghi điều kiện `DEFAULT_G1_WEIGHT != 200`. | `ws3.3-framework.md` §3.5 smali so sánh float `DEFAULT_G1_WEIGHT:F` với `0x40000000` (`2.0f`). (`200` là hệ số nhân 100 của ColorOS 15 `RoundCornerUtil`, giá trị property `170`.) | **Sửa tài liệu (doc inconsistency nhỏ):** giữ kết luận `SMOOTH_ON == true` ở `1`/`2`, chuẩn hóa biểu thức thành `!= 2.0f`. |
| D5 | **C6** (`E-0091`/`E-0092`) | Bỏ sót điều kiện **`1 <= anim_level < 3`** và `system_material_blur_enable == 1` ở `E-0091`; gộp spotlight (flag 4) + caustic/stroke (flag 8) vào chỉ `texture_effect.Enable` ở `E-0092`. | `ws3.5-overlays-config.md` §2: `COUIMaterialStateManager` return sớm ở `3`/`4`. Ngoài ra `system_material_stroke_enable == 0` tự tắt riêng `MATERIAL_STROKE_ENABLE` và caustic shadow (flag 8). | **Thu hẹp (NARROWED):** C6 chỉ kích hoạt khi `1 <= anim_level < 3`; nguyên nhân tắt flag 4/8 là kép (`texture_effect.Enable` + `stroke_enable=0`). |
| D6 | **Tất cả `graph.json`** | Nhãn `src_label`/`dst_label` trong `E-0104`–`E-0109` bị cắt cụt ở 80 ký tự. | `dependencies/graph.json`. | Dùng bản đầy đủ từ `lightos.db` và báo cáo gốc Phase 03/04. |

---

## 1. Bảng tổng hợp Verdict C1–C6

| ID | Tiêu đề gốc (Phase 05.1) | Verdict Phase 05.2 | Trạng thái §11 | Ghi chú ngắn |
|---|---|---|---|---|
| **C1** | Transparent material fills without live blur | **CONFIRMED** (với lưu ý phạm vi `1`/`2` vs `3`) | `reachable` (ở `1`/`2`); `conditional` (ở `3`) | Đã xác minh cả nhánh fill=0 lẫn việc `Blur.initBlur` bị skip + `com.oplus.blur` thiếu; `160/160` là snapshot tier `3`. |
| **C2** | Launcher requests SF realtime blur while framework denies blur support | **NARROWED** | `conditional` (CHỈ `anim_level == 1`) | Sai lệch Phase 05.1 ghi `<= 2`; thực tế `ui.gdg.gdj()` kiểm tra `gdf(1)`. Chưa có runtime trace `OplusDepthController` ở `1`. |
| **C3** | G2 smooth corners enabled in framework while WindowManager zeroes window corner radius | **CONFIRMED** | `reachable` (ở `1`/`2`) | Chính xác về bản chất; chỉ sửa `200` → `2.0f` trong `E-0086`. |
| **C4** | Flagship Launcher spring physics paired with low-end framework window transitions | **CONFIRMED** | `reachable` (ở `1`/`2`) | `ta.gdx` (`1`/`2`) đối lập với `_low` (`162–283ms`) do `ro.oplus.lightos=true` ghim `platformLevel=1`. |
| **C5** | Static blur fallback dropped when live blur is unavailable | **NARROWED** | `predicted` / `doc_inconsistency` ở RHS | Chỉ ở `anim_level == 1` (không phải `2`). Phase 05.1 ghép sai RHS Path B (`SystemUI Blur.initBlur`) vào Path C (`OplusDepthController`). |
| **C6** | COUI material base blur enabled while texture/lighting feature is undeclared | **NARROWED** | `reachable` (CHỈ `1 <= anim_level < 3`) | Phase 05.1 bỏ sót gate `isLowAnimationLevel()` và độc lập giữa `texture_effect.Enable` (flag 4/8) vs `stroke_enable=0` (flag 8). |

---

## 2. Phân tích chi tiết từng xung đột (đủ trường §11)

### **C1** — Transparent material fills without live blur (`CONFIRMED` — `reachable` ở `1`/`2`, `conditional` ở `3`)
- **Trigger:** `persist.sys.oplus.anim_level in {1, 2}` (hoặc `3` ngoài keyguard khi `!isKeyguardMaterialColorState()`).
- **Actor & bề mặt bị ảnh hưởng:** `com.android.systemui` — nền notification cards, capsule, buttons, behind scrim.
- **Bất biến kỳ vọng (expected invariant):** Không được đặt màu nền về `0` (trong suốt) nếu không có lớp blur/wallpaper mờ xác thực phía dưới.
- **Quan sát thực tế:** Owner báo nền trong suốt thiếu blur ở `anim_level = 1`; ổn định hơn ở `3`/`4`. (Lưu ý: snapshot `160/160 backgroundBlurRadius=0` ở Phase 04 `S0.2`/`S1d` chụp ở `anim_level = 3`, chỉ xác nhận không có SF blur ở tier `3`.)
- **Nhánh phân kỳ sớm nhất:** `MaterialColorManager.access$shouldSetTransparentColors()` trả về `true` → ghi `currentMaterialColor = 0` **mà không** chờ kết quả `OplusBlurStartable` / `Blur.initBlur()` / `GaussBlurUtils.isGaussBlurDisabled()`.
- **Cặp đường dẫn producer → consumer có nguồn:**
  - *LHS:* `my_product/build.prop` / runtime `persist.sys.oplus.anim_level=1|2` → `ScrimUtil.<clinit>` (`F-3.1-01`) → `MaterialColorManager.access$shouldSetTransparentColors()` (`F-3.1-04`) → fill `0`.
  - *RHS:* `my_product/etc/extension/com.oplus.app-features.xml:41` (`com.android.systemui.gauss_blur_disabled`) → `config_feature.db` row `_id=50` → `OplusBlurStartable.start()` (`F-3.1-05`) skip `Blur.initBlur()` **+** `/my_stock/etc/config/app_v2.xml:20` `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>` (`F-4.01`) → `bindService` thất bại (`F-4.02`).
- **Điều kiện:**
  - *Cần (necessary):* `anim_level <= 2` (hoặc `3 && !isKeyguardMaterialColorState()`), và đường dẫn blur không render được.
  - *Đủ (sufficient) trên RMX3943:* `anim_level in {1, 2}` (vì `gauss_blur_disabled=true` và `com.oplus.blur` vắng mặt sẵn).
  - *Tùy chọn (optional):* `isThirdTheme` (có thể làm `MaterialColorManager` chọn nhánh trong suốt độc lập).
  - *Chưa giải quyết (unresolved):* Kết quả hiển thị thực tế của `ScrimBlurStateUtilsExImpl` (`BlurTypePlatformStatic`) ở `anim_level=1`.
- **Phản ví dụ offline tối thiểu:** Đặt `anim_level = 4` (tắt `isMiddleOrHighAnimLevel` và `isBPAnimLevel`) → `MaterialColorManager` không ghi `0`. Hoặc ở `anim_level = 3`, `ScrimControllerExImp` vẫn giữ `WallpaperBlurDrawable`.
- **Bằng chứng nhỏ nhất có thể bác bỏ:** Runtime screenshot + `dumpsys` ở `anim_level = 1` cho thấy notification cards vẫn đục hoặc có backdrop blur rõ nét khi `gauss_blur_disabled=true` và `com.oplus.blur` vắng mặt.
- **Yêu cầu fallback & rủi ro tồn dư cho Blurnie:** Bắt buộc giữ màu nền đục hoặc tint bán trong suốt đọc được cho tới khi có xác nhận backend blur thực sự đã bind & render. Rủi ro tồn dư: biến động `isThirdTheme` của theme bên thứ ba.

### **C2** — Launcher requests SF realtime blur while framework denies blur support (`NARROWED` — `conditional`, CHỈ `anim_level == 1`)
- **Trigger:** `persist.sys.oplus.anim_level == 1` *(sửa từ `<= 2`)* `AND` `Settings.System.animationBlurrySwitch == 1` `AND` `ro.oplus.gaussianlevel == 1`.
- **Actor & bề mặt bị ảnh hưởng:** `com.android.launcher` (`OplusDepthController`) vs `oplus-services.jar` (`OplusBlurViewUtils`).
- **Bất biến kỳ vọng:** Hợp đồng hỗ trợ blur giữa Launcher và framework phải thống nhất.
- **Quan sát thực tế:** Chưa có runtime log `OplusDepthController` ở `anim_level == 1` trên RMX3943.
- **Nhánh phân kỳ sớm nhất:** `ui.gdg.gdj()` kiểm tra `ui.gdg.gdf(1)` (độc lập với `OplusPlatformLevelUtils.getPlatformGaussianLevel()`).
- **Cặp đường dẫn:**
  - *LHS:* `persist.sys.oplus.anim_level=1` → `ui.gdg::gda` → `ui.gdg::gdf(1)` → `ui.gdg::gdj()` → `ui.gdg::gdi(ctx)` (`F-3.2-02`) → `OplusDepthController.setBlur` → `OplusBlurManager.setBackgroundBlurRadius()`.
  - *RHS:* `my_product/build.prop` `ro.oplus.gaussianlevel=1` → `OplusPlatformLevelUtils.getPlatformGaussianLevel()` (`F-3.3-03`) → `OplusBlurViewUtils.isSupportBlur()` returns `false` (`F-3.3-07`).
- **Điều kiện:** Cần `anim_level==1`, `animationBlurrySwitch==1`, `ro.oplus.gaussianlevel==1`. Chưa giải quyết: liệu `surfaceflinger` (`supports_background_blur=1`) có thực sự chấp nhận và vẽ `OplusBlurParam` từ `OplusBlurManager` bất chấp `OplusBlurViewUtils.isSupportBlur()==false` hay không.
- **Phản ví dụ offline tối thiểu:** `anim_level = 2` → `ui.gdg.gdf(1) == false` → `gdi() == false` → C2 biến mất hoàn toàn ở level 2!
- **Bằng chứng bác bỏ nhỏ nhất:** `dumpsys SurfaceFlinger` ở `anim_level = 1` cho thấy `backgroundBlurRadius > 0` trên layer Launcher khi `OplusDepthController` chạy — lúc đó C2 vẫn là bất đồng hợp đồng nhưng *không* còn là mất blur ở Launcher.
- **Yêu cầu fallback & rủi ro tồn dư:** Tách bạch capability Path C (`SF`) khỏi `OplusBlurViewUtils` trong mô hình của Blurnie. Rủi ro: framework floating windows vẫn từ chối blur.

### **C3** — G2 smooth corners enabled in framework while WindowManager zeroes window corner radius (`CONFIRMED` — `reachable` ở `1`/`2`)
- **Trigger:** `persist.sys.oplus.anim_level < 3` (`1` hoặc `2`), `DEFAULT_G1_WEIGHT != 2.0f`, `oplus.software.windowanimaiton.light == true`.
- **Actor & bề mặt bị ảnh hưởng:** `OplusSmoothRoundedManager` / `RoundCornerUtil` (bo góc app/surface) vs `OplusWindowAnimationManager` (bo góc animation cửa sổ).
- **Bất biến kỳ vọng:** Bán kính bo góc app và cửa sổ chuyển cảnh phải đồng nhất.
- **Quan sát thực tế:** Owner báo bo góc không nhất quán ở `anim_level = 1`.
- **Nhánh phân kỳ sớm nhất:** `OplusSmoothRoundedManager.<clinit>` đọc `persist.sys.oplus.anim_level < 3`, trong khi `OplusWindowAnimationManager.getWindowCornerRadius()` đọc feature `oplus.software.windowanimaiton.light`.
- **Cặp đường dẫn:**
  - *LHS:* `persist.sys.oplus.anim_level < 3` → `OplusSmoothRoundedManager.<clinit>` (`F-3.3-06`) & `RoundCornerUtil.isSmoothRoundRectOn()` (`F-3.1-09`) → `SMOOTH_ON = true`.
  - *RHS:* `my_product/etc/extension/com.oplus.oplus-feature.xml:39` (`oplus.software.windowanimaiton.light`) → `OplusWindowAnimationManager.getWindowCornerRadius()` (`F-3.3-08`) → `0.0f`.
- **Điều kiện:** Tất cả điều kiện cần/đủ đã `STATICALLY VERIFIED`. Lưu ý phụ: `InternalPopupWindowExtImpl.shouldUseSmoothCorner()` lại đảo ngược (`> 3`, chỉ `true` ở `4`).
- **Phản ví dụ offline tối thiểu:** `anim_level = 3` (và `upgrade_anim_level = 3`) → `SMOOTH_ON = false`, khớp với `0.0f` của WindowManager.
- **Bằng chứng bác bỏ nhỏ nhất:** Video/frame dump chuyển cảnh ở `anim_level = 1` cho thấy leash cửa sổ vẫn có bo góc khác 0.
- **Yêu cầu fallback & rủi ro tồn dư:** Chưa thể đồng bộ bo góc cửa sổ nếu không đổi `oplus.software.windowanimaiton.light` (nằm ngoài phạm vi UI runtime).

### **C4** — Flagship Launcher spring physics paired with low-end framework window transitions (`CONFIRMED` — `reachable` ở `1`/`2`)
- **Trigger:** `persist.sys.oplus.anim_level <= 2` `AND` `ro.oplus.lightos == true` `AND` `ro.oplus.animationlevel` unset (`0`).
- **Actor & bề mặt bị ảnh hưởng:** `OplusLauncher` (`CustomRectFSpringAnim`) vs `oplus-framework.jar` (`OplusAnimationUtils`).
- **Bất biến kỳ vọng:** Ngôn ngữ chuyển động (độ cứng, damping, thời lượng) giữa Launcher và WindowManager phải cùng vocabulary.
- **Quan sát thực tế:** Owner báo animation/transition giữa Launcher và framework lệch nhau ở `anim_level = 1`.
- **Nhánh phân kỳ sớm nhất:** `CustomRectFSpringAnim.gdw()` rẽ qua `ui.gdc.gdb()` (`persist.sys.oplus.anim_level`), trong khi `OplusAnimationUtils.getPlatformAnimation()` rẽ qua `OplusPlatformLevelUtils.getPlatformAnimationLevel()` (`ro.oplus.lightos`).
- **Cặp đường dẫn:**
  - *LHS:* `persist.sys.oplus.anim_level <= 2` → `ui.gdc.gdb()=false` → `ta.gdw::gdw` (`F-3.2-04`) → `ta.gdx` (close `160/250`, `d=0.84`, alpha delay `110–140 ms`).
  - *RHS:* `ro.oplus.lightos=true` + `ro.oplus.animationlevel` unset → `OplusPlatformLevelUtils.getPlatformAnimationLevel()=1` (`F-3.3-02`) → `OplusAnimationUtils` → `*_low` (`283/162/183 ms`, linear exit, fade-in, `F-3.5-03`).
- **Điều kiện:** Tất cả điều kiện cần/đủ đã `STATICALLY VERIFIED`.
- **Phản ví dụ offline tối thiểu:** `anim_level = 3` → `ta.gdc` (critically damped `750/1000`, `d=1.0`, delay `20/85 ms`) gần với vocabulary ngắn của `_low`.
- **Bằng chứng bác bỏ nhỏ nhất:** Frame trace chuyển cảnh mở/đóng app ở `anim_level = 1` cho thấy duration 350 ms thay vì 162–283 ms.
- **Yêu cầu fallback & rủi ro tồn dư:** Giữ `ta.gdc` (hoặc motion nhất quán) trên RMX3943 chừng nào `OplusPlatformLevelUtils` còn ghim `1`.

### **C5** — Static blur fallback dropped when live blur is unavailable (`NARROWED` — `predicted` / `doc_inconsistency` ở RHS, CHỈ `anim_level == 1`)
- **Trigger:** `persist.sys.oplus.anim_level == 1` *(sửa từ `{1, 2}`)* `AND` `animationBlurrySwitch == 1`.
- **Actor & bề mặt bị ảnh hưởng:** `com.android.launcher` (`OplusDepthController`).
- **Bất biến kỳ vọng:** Không tắt `OplusStaticBlurView` cho tới khi biết chắc `OplusBlurManager.setBackgroundBlurRadius()` thực sự render.
- **Quan sát thực tế:** Chưa có log runtime `OplusDepthController` ở `anim_level == 1`.
- **Sai lệch gốc Phase 05.1:** RHS của C5 trong Phase 05.1 gán cho `SystemUI` `gauss_blur_disabled` và `com.oplus.blur` vắng mặt — nhưng `OplusDepthController` dùng **Path C (SurfaceFlinger)**, không phải Path B (`BlurService`). Do đó C5 **không** tự động xảy ra chỉ vì `com.oplus.blur` bị thiếu; nó phụ thuộc việc SurfaceFlinger/OplusBlurManager có từ chối/clamp `OplusBlurParam` hay không!
- **Cặp đường dẫn:**
  - *LHS:* `anim_level == 1` + `animationBlurrySwitch == 1` → `ui.gdg::gdi()` → `OplusDepthController.setBlur` bỏ `mStaticBlurView.setAlpha(f9)`.
  - *RHS (đã đính chính):* Chưa rõ (`UNRESOLVED`) liệu `OplusBlurManager.setBackgroundBlurRadius()` trên RMX3943 có render qua `librenderengineextimpl.so` (`ro.surface_flinger.supports_background_blur=1`) hay bị drop.
- **Phản ví dụ offline tối thiểu:** `anim_level = 2` → `gdi() == false` → `OplusStaticBlurView` vẫn được fade bình thường!
- **Bằng chứng bác bỏ nhỏ nhất:** Runtime test tương lai ở `anim_level = 1` kiểm tra layer wallpaper trong `dumpsys SurfaceFlinger` xem có `backgroundBlurRadius > 0` hay không.
- **Yêu cầu fallback & rủi ro tồn dư:** Trong Blurnie, chỉ cho phép bỏ static fallback khi có xác nhận compositor Path C.

### **C6** — COUI material base blur enabled while texture/lighting feature is undeclared (`NARROWED` — `reachable` CHỈ `1 <= anim_level < 3`)
- **Trigger:** `1 <= persist.sys.oplus.anim_level < 3` *(bổ sung so với Phase 05.1)* `AND` `system_material_blur_enable == 1` `AND` `coui_blur_enable == true` `AND` `!is_immersive_theme` `AND` (`com.oplus.appcompat.texture_effect.Enable` chưa khai báo `OR` `system_material_stroke_enable == 0`).
- **Actor & bề mặt bị ảnh hưởng:** `COUIMaterialStateManager` (`SystemUI`, `SystemUIPlugin`, `UXDesign`, `ColorfulEngine`, `OplusLauncher`).
- **Bất biến kỳ vọng:** Material deck chỉ báo "full" khi cả lớp nền và lớp trang trí/ánh sáng cùng đủ điều kiện.
- **Quan sát thực tế:** Owner báo thiếu hiệu ứng ánh sáng/bóng đổ ở `anim_level = 1`.
- **Nhánh phân kỳ sớm nhất:** `COUIMaterialStateManager.updateState$coui_support_effect_release()` tách `MATERIAL_BLUR_ENABLE` khỏi `MATERIAL_STROKE_ENABLE` và `MATERIAL_FEATURE_ENABLE` (xem `ws3.6` R3).
- **Cặp đường dẫn:**
  - *LHS:* `1 <= anim_level < 3` + `coui_blur_enable=true` + `!is_immersive_theme` + `system_material_blur_enable=1` → `MATERIAL_BLUR_ENABLE = true`, `WINDOW_BACKGROUND_BLUR_ENABLE = true` (`F-3.5-01`, `F-3.5-02`).
  - *RHS:* `com.oplus.appcompat.texture_effect.Enable` (absent → `false`) tắt cả spotlight (flag 4) & caustic shadow (flag 8); `system_material_stroke_enable=0` tắt riêng `MATERIAL_STROKE_ENABLE` & caustic shadow (flag 8).
- **Phản ví dụ offline tối thiểu:** `anim_level = 3` hoặc `4` → `isLowAnimationLevel() == true` → return sớm (`"Material effect disabled."`), không còn trạng thái bật một phần.
- **Bằng chứng bác bỏ nhỏ nhất:** Logcat tag `MaterialStateManager` ở `anim_level = 1` cho thấy `MATERIAL_FEATURE_ENABLE=true`.
- **Yêu cầu fallback & rủi ro tồn dư:** Mô hình Blurnie phải tách rời `base_blur`, `stroke`, `spotlight`, `caustic` thành 4 capability độc lập.
