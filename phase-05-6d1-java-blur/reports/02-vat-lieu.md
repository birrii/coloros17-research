# Pipeline vật liệu

## 1. `BlurConfig`

| Nhóm | Trường |
|---|---|
| Bán kính | `blurRadius`, `motionBlurRadius` (≤0 thì dùng `blurRadius`), `scaleBlurRadiusWithAmount` |
| Màu | `blurColor`, `platformMixConfig`, `motionBlurMixConfig` |
| Hình học | 4 bán kính góc, `radiusWeight`, `pathProvider`, `captureRegion` |
| Trang trí | `gradientStrokeLineParam`, `gradientStrokeCornerParam`, `innerShadowParams`, `opticsParams`, `isSupportMetaBall` |
| Cửa sổ | `windowBlurConfig` (min, max, mixedColor) |

`BlurConfig` không chứa cổng bật/tắt nào. Quyết định nằm ở `BlurType`.

`blurAmount` (0..1) nhân vào alpha; với Motion nhân cả bán kính, với PlatformStatic chỉ nhân bán kính khi `scaleBlurRadiusWithAmount`.

## 2. `BlurMixConfig`

Các biến thể thấy trong mã: `None`, `OverlayColor`, `BlurMixSingle`, `BlurMixMulti` (tiền cảnh + hậu cảnh), `BlurMixSingleWithShader`, `BlurMixMultiWithShader`. Mỗi `MixColor` gồm `mode`, lớp trên, lớp dưới.

Ví dụ nền QS không hoạt động (mục 13 trong bằng chứng), giá trị ARGB trong `QSBlurConfigProvider`:

| Trạng thái (sáng, có stroke) | mode 5 | mode 3 |
|---|---|---|
| inactive | `#19404040` | `#4D737373` |
| active | `#73E6E6E6` | `#40CCCCCC` |

## 3. Tham số gửi sang BlurService

`BlurParam.toFloatArray()` tạo mảng 30 float: `[0]` loại blur, `[1]` = 1, `[2]` bán kính, `[3..6]` vùng blur, `[16]` wrapping, `[17]` zoom, `[18]` xoay, `[28..29]` phạm vi độ sáng; tham số mix ghi trước khi các ô này bị gán.

Trong BlurService, `nativeBlur` nhận bán kính `(int) f[0]` của tác vụ và `f[28]`, `f[29]`. Ánh xạ từ mảng của client sang mảng tác vụ **chưa được truy**, nên không khẳng định `f[0]` này là trường nào.

## 4. BlurService

Giao diện `IBlurService`: 1 `addBlurDrawable`, 2 `removeBlurDrawable`, 3 `setBlurParams`, 4 `resumeBlur`, 5 `pauseBlur`, 6 `setBlurFrequency`, 7 `setBlurPreemptive`, 8 `resumeBlurDrawable`, 9 `pauseBlurDrawable`, 10 `updateCapture`, 11 `addBlurDrawable` (biến thể), 12 `setBlurParamsSync`. Kết quả trả về qua `IBlurConnection.onBlurReady/onBlurComplete` bằng `HardwareBuffer`.

Vòng xử lý: `Choreographer` → chụp layer (`ScreenCapture.captureLayers`, frameScale **0.25**) → `RenderEngine.nativeBlur` rồi `nativeRender` (`librenderkit`) → gửi buffer.

| Giới hạn | Mặc định | Kẹp |
|---|---|---|
| `persist.sys.oplus.blur.max_active_windows` | 4 | 1..4 |
| `persist.sys.oplus.blur.max_captures_per_vsync` | 1 | 1..2 |
| `async_capture`, `capture_crop`, `dirty_skip` | true | — |

Cache texture tối đa 3 buffer mỗi layer; workspace native dùng chung theo cặp kích thước.

Manifest: `exported=true`, quyền `oplus.permission.OPLUS_COMPONENT_SAFE`, `singleUser`, `directBootAware`. Vì quyền này, một app bên thứ ba **không nên được giả định** là gọi được dịch vụ; chưa kiểm protectionLevel.

## 5. Vẽ phía client

`BlurDrawable` → `ContinuousBlurDrawable` → `BlendDrawable` → `BaseDrawable`. Khi có ảnh: nếu `enableShader` và dựng được AGSL thì `drawBlurShader`, không thì vẽ bitmap rồi phủ hai màu tiền cảnh bằng `BlendMode`. Nguồn AGSL nằm trong `com.oplus.posteffect.agsl` (base, blend, corner, inner shadow, metaball, optics, stroke); **chưa phân tích nội dung shader**.

Hệ quả cho Blurnie: stroke, inner shadow và optics đi cùng nội dung blur. Không có buffer thì các hiệu ứng này cũng không hiện (nhánh placeholder không vẽ chúng).

## 6. Vật liệu COUI

`COUIMaterialStateManager` (bản trong SystemUI):

1. Thoát sớm nếu anim level không phải 1 hoặc 2.
2. `MATERIAL_FEATURE_ENABLE` từ app feature.
3. Theme không hỗ trợ, pin yếu hoặc siêu tiết kiệm → tắt.
4. Stroke: `system_material_stroke_enable`. Blur: `system_material_blur_enable`. Nền cửa sổ: thêm `disable_window_blurs=0`.

Ở mức 3, bước 1 chặn hết, nên `system_material_blur_enable=1` trên máy không có tác dụng với đường này. Bản COUI trong Launcher, plugin, uxdesign chưa được đối chiếu.
