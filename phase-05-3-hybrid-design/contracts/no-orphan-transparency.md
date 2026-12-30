# Hợp đồng Bất biến: "Không Trong Suốt Mồ Côi" (`No Orphan Transparency`)

> **Phạm vi Phase 05.3:** Tài liệu thiết kế chỉ đọc (documentation only). **Không** triển khai mã, **không** kích hoạt hook, **không** đề xuất bật live blur hay COUI lighting. `CAP-12` giữ nguyên stock. Mọi tên gốc OEM (`oplus.software.windowanimaiton.light`, `HIGN_END`) và mã bằng chứng (`F-3.1-04`, `C1`, `S0.2`, ...) được bảo toàn nguyên trạng.
>
> **Nhãn bằng chứng chuẩn:** `target static evidence` | `archived runtime observation` | `inherited report` | `inference` | `design requirement` | `unknown`.

---

## 1. Định nghĩa bất biến theo từng khung hình (Per-Frame Readability Invariant)

- **Phát biểu (`design requirement`):** Trên **mọi khung hình hiển thị** nơi nội dung chữ/biểu tượng phụ thuộc vào lớp nền (backdrop) để đảm bảo khả năng đọc, bất kỳ cải tiến UI nào **không bao giờ được phép** gỡ bỏ hoặc chuyển lớp nền dễ đọc (opaque / tinted / `WallpaperBlurDrawable` / `OplusStaticBlurView`) sang trong suốt (`alpha = 0` hoặc fill `0`) **trước khi** có bằng chứng xác thực ở đúng bề mặt và đúng khung hình đó rằng lớp nền thay thế đã bao phủ và được compositor render.
- **Điều kiện KHÔNG ĐỦ để mở cổng trong suốt (`design requirement`):**
  1. Một lời gọi `setBackgroundBlurRadius(...)` hoặc `setBackgroundRenderEffect(...)` đã được gửi đi (*request*).
  2. `ServiceConnector.bindService()` trả về `true` (*binding* chỉ xác nhận IPC, không xác nhận output `HardwareBuffer` / shader).
  3. Cờ `ro.surface_flinger.supports_background_blur = 1` tồn tại (*capability declaration*, không xác nhận khung hình hiện tại).
- **Nếu không thể bảo đảm ở mức khung hình (`design requirement`):** Cấm thiết kế đưa thêm bất kỳ độ trong suốt mới nào vào bề mặt đó.

---

## 2. Lần vết chuỗi quyết định gốc trong SystemUI (`C1`)

Các mắt xích dưới đây là nguồn gốc của trạng thái **"nền trong suốt thiếu blur"** đã được ghi nhận:

```mermaid
flowchart LR
    P["persist.sys.oplus.anim_level<br/>(1/2 hoặc 3)"] --> SU["ScrimUtil.&lt;clinit&gt;<br/>(cache 1 lần/tiến trình)"]
    SU --> MCM["1. Color selection<br/>MaterialColorManager.<br/>access$shouldSetTransparentColors()"]
    SU --> SC["2. Drawable swap<br/>ScrimControllerExImp.<br/>refreshBehindDrawable()"]
    MCM -->|"fill = 0 (KHÔNG kiểm tra blur!)"| OUT["Nền trong suốt trên màn hình"]
    SC -->|"1/2: gỡ WallpaperBlurDrawable<br/>gắn AutoBlurDrawable"| ADJ["adjudgeScrimBehindBlurType()"]
    OBS["OplusBlurStartable.start()<br/>(gauss_blur_disabled=true)"] -.->|"skip Blur.initBlur()"| NON["BlurTypeNon (KHÔNG có lớp lót)"]
    ADJ --> NON
    NON --> OUT
```

*(Nét liền `-->`: đường gọi đã có `target static evidence`. Nét đứt `-.->`: nhánh bỏ qua init song song chặn Path B mà `MaterialColorManager` không chờ đợi.)*

### Tách bạch 5 giai đoạn từ chọn màu tới hiển thị

| Giai đoạn | Chủ sở hữu / Hàm | Bằng chứng hiện có | Nhãn | Khoảng trống so với khung hình thực |
|---|---|---|---|---|
| **1. Color selection (Chọn màu)** | `MaterialColorManager.access$shouldSetTransparentColors()` → `setCurrentMaterialColor(0)`, `currentCapsuleMaterialColor=0`, `currentButtonMaterialColor=0` | `true` khi `isMiddleOrHighAnimLevel` (`anim_level` `1`/`2`), hoặc `isThirdTheme`/super-power-save, hoặc `(isBPAnimLevel [3] && !isKeyguardMaterialColorState())`. Tier `4` trả `false`. (`F-3.1-04`, `ws3.6` R7) | `target static evidence` | Không kiểm tra kết quả của `OplusBlurStartable` hay `GaussBlurUtils.isGaussBlurDisabled()`. |
| **2. Drawable removal / swap (Gỡ lớp lót)** | `ScrimControllerExImp.refreshBehindDrawable()` | Chỉ gắn `WallpaperBlurDrawable` khi `!isWallpaperBlurDisable() && ScrimUtil.isLowGaussianLevel(ctx)` (`3`/`4`). Ở `1`/`2`, gỡ `WallpaperBlurDrawable` và gắn `AutoBlurDrawable`. (`F-3.1-07`) | `target static evidence` | Tháo bỏ lớp lót có sẵn trước khi xác nhận `AutoBlurDrawable` có backend. |
| **3. Effect request (Gửi yêu cầu)** | `OplusBlurStartable.start()` → `Blur.initBlur()`, `adjudgeScrimBehindBlurType()`, `NotificationMaterialColorExImpl.isSupported()` | Trên `RMX3943`, `gauss_blur_disabled=true` (row `_id=50`) khiến `OplusBlurStartable` skip `Blur.initBlur()`, `NotificationMaterialColorExImpl.isSupported()` luôn `false` (`NO_BLUR_DARK`/`NO_BLUR_LIGHT`), và `adjudgeScrimBehindBlurType()` ép `BlurTypeNon`. (`F-3.1-05`, `F-3.1-11`) | `target static evidence` | Riêng `ScrimBlurStateUtilsExImpl.getFrontScrimBlurType()` ở `anim_level=1` đi vào `BlurTypePlatformStatic` mà **không** re-check `isGaussBlurDisabled()`. |
| **4. Delivery (IPC / Binding)** | `BlurDrawableManager` → `ServiceConnector.bindService(com.oplus.BlurService)` | Khi xóa tạm row `_id=50` ở `anim_level=3` và restart SystemUI (`S1b–S1d`), log ghi `BlurApp_1.0.49-ServiceConnector: [bindService] success=false` do `com.oplus.blur` bị `app_v2.xml:20` loại bỏ. | `archived runtime observation` | Chỉ kiểm tra ở `anim_level=3`, chưa có trace `S1d` ở `anim_level=1`. |
| **5. Actual composition (Ghép khung hình)** | `surfaceflinger` / `librenderengineextimpl.so` / `libhwui.so` | `dumpsys SurfaceFlinger` (`S0.2`, `S1d`) ghi `160/160 layer backgroundBlurRadius=0` **nhưng đều chụp ở `anim_level=3` và không ghi trạng thái màn hình/cảnh mở**. | `archived runtime observation` (giới hạn phạm vi) | **Không** chứng minh được kết quả ghép khung hình thực ở `anim_level=1`, và **không** đo `blurRegions` / `RenderEffect` / `HardwareBuffer`. |

- **Giả định không có bảo vệ sớm nhất (`inference` trên `target static evidence`):** `MaterialColorManager.access$shouldSetTransparentColors()` (và đồng thời `ScrimControllerExImp.refreshBehindDrawable()` ở tier `1`/`2`) giả định rằng `ScrimUtil.isMiddleOrHighAnimLevel()` (`anim_level <= 2`) đồng nghĩa với việc có một lớp blur thay thế sẵn sàng — **trước** bất kỳ kiểm tra `gauss_blur_disabled`, `com.oplus.blur`, hay `backgroundBlurRadius` nào.
- **Lưu ý phân biệt `static call path` vs `captured frame`:** Đường gọi tĩnh chứng minh *mệnh đề cho phép màu `0`*, nhưng *không* chứng minh hình ảnh người dùng thấy ở mọi cảnh (ví dụ `isThirdTheme` hay `anim_level=1` chưa có ảnh chụp đối chứng ghép kèm `dumpsys`).

---

## 3. Phân tách rõ 6 cơ chế từ Phase 05.2 (không khái quát hóa phụ thuộc Path B)

| Cơ chế | Phân loại vai trò | Phụ thuộc `com.oplus.blur`? | Ghi chú hợp đồng (KHÔNG đề xuất bật) |
|---|---|---|---|
| **Path A** (`RenderNode.setBackgroundRenderEffect` → `libhwui.so`) | Backend in-process (`target static evidence`) | **Không** | Gate Java `persist.sys.oplus.anim_level <= 2`; lỗi không liên quan `BlurService`. |
| **Path B** (`BlurService.apk` / `librenderkit.so` → `ContinuousBlurDrawable`) | Backend IPC ngoài tiến trình (`target static evidence` + `archived runtime observation`) | **Có (bắt buộc)** | Chết trên `RMX3943` do `app_v2.xml:20`. **Không** được suy rộng sang Path A/C/D. |
| **Path C** (`OplusBlurManager.setBackgroundBlurRadius` → `surfaceflinger`/`librenderengineextimpl.so`) | Backend compositor (`target static evidence`) | **Không** | Native `supports_background_blur=1`, nhưng `OplusBlurViewUtils.isSupportBlur()=false` (`ro.oplus.gaussianlevel=1`). |
| **Path D** (`OplusMaterialUtil` → `RenderNode.setOplusMaterial*`) | Wrapper / hardware node (`target static evidence`) | **Không** | Cần `COUIMaterialStateManager` (`1<=level<3`, `stroke_enable`, `texture_effect.Enable`). |
| **Cached Wallpaper** (`WallpaperBlurDrawable`, `OplusStaticBlurView`) | **Fallback** / lớp lót tĩnh (`target static evidence`) | **Không** | Hoạt động ở `3`/`4` (`WallpaperBlurDrawable`) và `2`/`3`/`4` (`OplusStaticBlurView`). |
| **`NO_BLUR_*`** (`NO_BLUR_DARK` / `NO_BLUR_LIGHT`) | **Fallback** đục/tô màu (`target static evidence`) | **Không** | Trạng thái an toàn đọc được của `NotificationBlurMode` khi `isSupported()==false`. |

---

## 4. Hành vi an toàn cho 4 kịch bản lỗi (`design requirement`)

| Kịch bản lỗi | Hành vi bắt buộc | Cách bảo toàn khả năng đọc |
|---|---|---|
| **1. Effect không bao giờ đến (never arrives)** | Giữ nguyên nền đục / tinted fallback (`NO_BLUR_*` hoặc `WallpaperBlurDrawable` nếu sẵn có). | Không chuyển `alpha`/fill về `0` khi chưa có xác nhận khung hình đầu tiên. |
| **2. Effect biến mất giữa các khung hình (disappears between frames)** | Chuyển về nền đục/tinted fallback ở **frame kế tiếp** (cùng chu kỳ commit); không chờ timeout dài. | Gắn cờ mất hiệu lực trên generation hiện tại (`invalidated evidence`), tránh giữ fill `0` lơ lửng. |
| **3. Effect trả về muộn (returns late)** | So khớp `surface_id`, `process_generation`, `config_generation`, và `transition_id`. **Hủy bỏ kết quả muộn** nếu không khớp thế hệ hiện tại. | Không ghi đè hiệu ứng của frame/cảnh mới bằng kết quả trễ từ frame cũ. |
| **4. Effect thuộc bề mặt cũ (stale surface)** | Vô hiệu hóa ngay khi rotation, thay đổi theme (`isThirdTheme`), process restart (`SystemUI`/`Launcher`), hoặc thu hồi token bề mặt. | Ngăn hiện tượng "bóng mờ lệch vị trí" hoặc giữ trong suốt khi lớp lót đã hủy. |

---

## 5. Giới hạn quyền kiểm soát & Khuyến nghị trung thực

- **Bảo toàn nền stock đọc được vs Kế thừa trạng thái mixed-mode hỏng (`design requirement`):**
  - Ở `anim_level = 3`/`4` (stock LightOS), giữ nguyên nền đọc được (`WallpaperBlurDrawable` / opaque).
  - Nếu thiết bị *đã* bị đưa vào trạng thái mixed-mode đầu vào (`anim_level = 1` ở SystemUI/Launcher), hợp đồng **phải từ chối nâng cấp (documented refusal to enhance)** chứ không được tiếp tục gán thêm lớp trong suốt mới.
- **Giới hạn thẩm quyền:** Blurnie **không thể** tuyên bố "sửa được lỗi trong suốt của stock SystemUI" nếu không có quyền kiểm soát trực tiếp bề mặt `MaterialColorManager` / `ScrimControllerExImp`. Trong phạm vi Phase 05.3 (chỉ thiết kế `CAP-01`/`CAP-04` trên ranh giới hẹp), **bất kỳ thiết kế nào không kiểm soát được frame-level fallback đều bị cấm thêm độ trong suốt mới**.
