# Kiến trúc: thành phần → phân loại → cấu hình → backend

## 1. Bốn tầng

```
Thành phần UI     card thông báo, scrim, QS, volume, shutdown, keyguard, Launcher, app COUI
      |
Phân loại         mức (ScrimUtil) + feature + setting + theme + tiết kiệm pin + trạng thái keyguard
      |
Cấu hình          BlurConfig + BlurMixConfig + BlurType
      |
Backend           B1..B8
```

Trong SystemUI, điểm hội tụ là `ViewBlurProxy` với 6 `BlurType`. Không có một bộ phân loại trung tâm: mỗi bề mặt tự quyết định (`ViewBlurManager.decideBlurType`, `ScrimControllerExImp`, `ScrimBlurStateUtilsExImpl`, `VolumeBlurManager`, …). Vì vậy đổi một prop làm các bề mặt đổi **không đồng bộ**.

## 2. Backend

| ID | BlurType / API | Đường chạy | Cần BlurService | Dùng GPU/CPU |
|---|---|---|---|---|
| B1 | `PlatformStatic` | `posteffect.BlurDrawable` → Binder → `com.oplus.blur` → chụp layer 1/4 → `librenderkit` → `HardwareBuffer` → vẽ lại bằng AGSL | **Có** | GPU |
| B2 | `Motion` | `BackgroundBlurDrawable` + `OplusBlurParam` → SurfaceFlinger | Không | GPU (SF) |
| B3 | `WindowBg` | `SurfaceControl.setBackgroundBlurRadius` / `OplusBlurManager` | Không | GPU (SF) |
| B4 | `Static` | ảnh chụp → `GaussianBlur` (`libgaussgraphic`) → `SubsetBitmapDrawable` | Không | CPU |
| B5 | `BlendWallpaper`, `WallpaperBlurDrawable` | hình nền mờ sẵn → `BlendDrawable` / bitmap | Không | CPU một lần khi đổi hình nền |
| B6 | `setBackgroundRenderEffect` / `setBackdropRenderEffect` | HWUI `RenderNode` | Không | GPU (tiến trình app) |
| B7 | `setOplusMaterial*` (qua thư viện COUI) | HWUI `RenderNode` native | Không | GPU (tiến trình app) |
| B8 | `View.setRenderEffect(createBlurEffect)` | blur nội dung của chính view (AOSP) | Không | GPU |

`PlatformBlurHelper` chọn `MetaBallBlurDrawable` khi `BlurConfig.isSupportMetaBall`; `ViewBlurManager` chỉ bật cờ này ngoài khu vực `isExpRegion`, nên bản EUEX không dùng.

## 3. Điểm vào theo bề mặt

| Bề mặt | Bộ chọn | Backend ở mức 3 (mặc định máy) |
|---|---|---|
| Scrim phía sau (shade) | `ScrimControllerExImp.refreshBehindDrawable` | B5 (`WallpaperBlurDrawable`) |
| Card thông báo trong shade | `ViewBlurManager.decideBlurType` | B5 (`BlendWallpaper`) |
| Card thông báo trên keyguard | như trên | không blur; tô màu |
| Heads-up | `ViewBlurManager.blurForHeadsUp` | không blur (Motion chỉ ở mức 1–2) |
| Scrim phía trước / bouncer | `ScrimBlurStateUtilsExImpl.getFrontScrimBlurType` | `Non`/`WindowBg`/`PlatformStatic` tuỳ trạng thái; không xét feature gauss khi chọn; chưa lập bảng đầy đủ |
| Nền QS tĩnh | `QsStaticBackgroundProxy` | màu thường (nhánh mix không tới được) |
| Material COUI (stroke, blur, nền cửa sổ) | `COUIMaterialStateManager` | tắt |
| Launcher material blur | `OplusBlurProperties` | tắt khi thiếu `com.oplus.blur` |

Danh sách đầy đủ các lớp SystemUI chạm `ViewBlurProxy` ở `data/blur-surfaces.csv`. Cột `gates` chỉ là tham chiếu trong cùng lớp, không chứng minh mỗi cổng điều khiển blur của lớp đó.

Một số lớp dựng `PlatformStatic` mà trong cùng lớp không tham chiếu cổng gauss (QS seekbar, tile mix màu, volume, gradient mask; EV-6D1-23 cho scrim phía trước). Nếu các đường này tới được, chúng gọi BlurService đang vắng. Điều đó nhất quán với log `bindService success=false` của Phase 04, nhưng chưa xác định bề mặt nào gây ra log.

## 4. Ngoài SystemUI

- **Launcher:** ngoài material blur còn dùng B3 (`OplusDepthController` → `OplusBlurManager.setBackgroundBlurRadius`) và B6/B8. Cổng của B3 ở Launcher chưa đọc.
- **Framework:** `OplusViewBackgroundRenderEffect` là lớp bọc công khai dẫn vào B6 có cổng.
- **oplus-services:** có caller `setBackgroundBlurRadius` cho cửa sổ nổi, và `HwGaussBlurManager` cũng bind `com.oplus.blur`. Chưa phân tích.
