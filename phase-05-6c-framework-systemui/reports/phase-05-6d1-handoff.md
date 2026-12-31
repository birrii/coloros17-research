# Phase 05.6D.1 — Bàn giao kiến trúc blur phía Java

Mục tiêu: xác định **ranh giới Java → native** cho blur để 05.6D.1 bắt đầu đúng chỗ. Không suy diễn từ tên hàm.

## 1. `ViewBlurProxy` — descriptor thật

```
.mMethod public constructor <init>(
    Landroid/view/View;
    Lcom/oplusos/systemui/common/blurability/BlurConfig;
    Lcom/oplusos/systemui/common/blurability/screenshot/StaticBlurManager;
    Lkotlin/jvm/functions/Function1;                  // excludeRules
    Lcom/oplusos/systemui/common/blurability/platformblur/BlurConfigsProvider;
)V
```

Constructor tổng hợp (Kotlin default args):

```
.mMethod public synthetic constructor <init>(View; BlurConfig; StaticBlurManager; I)V
    and-int/lit8 p4, p4, 0x4        // kiểm tra bit của mask
    ...
    invoke-direct {v0..v5}, ViewBlurProxy-><init>(View;BlurConfig;StaticBlurManager;Function1;BlurConfigsProvider)V
```

### Ý nghĩa `0x18`

| Giả thuyết | Kết luận |
|---|---|
| Cờ render | **SAI** |
| Cờ capability | **SAI** |
| **Mask đối số mặc định của Kotlin** | **ĐÚNG** — `0x18 = 0b11000` ⇒ tham số thứ 4 (`excludeRules`) và thứ 5 (`blurConfigsProvider`) dùng giá trị mặc định |

Bằng chứng: constructor synthetic có `and-int/lit8 p4, p4, 0x4` và chuyển tiếp sang constructor 5 tham số. Đây là pattern chuẩn của Kotlin default arguments, không phải cờ của OEM.

## 2. Các lớp trong chuỗi

| Lớp | Vai trò | Trạng thái |
|---|---|---|
| `BlurConfig` | mang `radius`, `GradientStrokeLineParams`, `CornerParams`, `InnerShadowParams`, `BlurMixConfig`, `WindowBlurConfig` | đọc ctor (đã thấy 13 tham số) |
| `QSBlurConfigProvider.getDefaultBlurRadius()` | cấp bán kính mặc định cho panel CC | đã xác minh điểm gọi |
| `ViewBlurProxy.setBlurType(BlurType)` | chọn `BlurTypePlatformStatic` | đã xác minh |
| `StaticBlurManager` | quản lý blur tĩnh (screenshot) | **chưa đọc** |
| `ViewBlurManager` | `isKeyguardMaterialColorState()`, 4 chỗ `isBPAnimLevel` | một phần |
| `BlurService` | dịch vụ blur | **chưa đọc** |

## 3. Ranh giới Java → native

```
QsViewBackgroundKt.createMixColorDrawableForQsView(View)
  -> BlurConfig(QSBlurConfigProvider.getDefaultBlurRadius(), ...)
  -> ViewBlurProxy(view, config, null /*StaticBlurManager*/, 0x18)
  -> ViewBlurProxy.setBlurType(BlurTypePlatformStatic)
  -> LightStyleStrokeDrawable(proxy, null, null)
        |
        |  (biên giới chưa xác minh)
        v
  librenderkit.so  /  RenderEffect
```

Các ký hiệu RenderKit **giữ nguyên làm giả thuyết**, chưa kiểm chứng:
`RenderEngine::blur(int, float, int, float, float)`, `OneSixteenthKawaseBlurFilter::getFboScaleValue()`,
`FastBlurFilter::blur(float, Texture2D*, float, float)`, `SharedTexture`, EGL fence.

## 4. Vì sao bắt đầu ở `ViewBlurProxy` chứ không phải `RenderEngine::blur`

Trên RMX3943 blur bị chặn **trước** compositor:
- `com.android.systemui.gauss_blur_disabled` (feature) → `isGaussBlurDisabled = true`
- `com.android.systemui.pan_view_gauss_blur_disabled` → `isPanViewBlurDisabled = true`
- `ro.oplus.display.disable.volume_blur = 1` (không consumer)
- `system_material_stroke_enable = 0`

Gọi thẳng `RenderEngine::blur` sẽ không tái hiện hành vi thật. `ViewBlurProxy` là nơi Java **quyết định có gọi** blur engine, nên nó là biên giới đúng.

## 5. Câu hỏi giá trị cao nhất cho 05.6D.1

1. `BlurConfig` mang radius nào khi `isGaussBlurDisabled = true`? Có nhánh rẽ không?
2. `BlurTypePlatformStatic` có đọc screenshot tĩnh ⇒ vẫn "chạy" dù gauss tắt?
3. `StaticBlurManager` cấp ảnh từ đâu (WallpaperBlurManager? SurfaceControl capture?)
4. `ViewBlurProxy` có JNI trực tiếp hay đi qua `RenderEffect` của framework?
5. `librenderkit.so` có export `RenderEngine::blur` hay đó là `librenderengine.so` của AOSP?

## 6. Không làm trong phase này

Không mở binary, không chạy Ghidra, không kết luận số pass/độ phân giải/hiệu năng từ tên hàm.
