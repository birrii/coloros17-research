# Bảng chân trị phân loại Gaussian

`level = (debug.systemui.gaussblur_level != -1) ? DEBUG_LEVEL : persist.sys.oplus.anim_level`

| Hàm | Định nghĩa | 1 | 2 | 3 | 4 | RMX3943 (level=3) |
|---|---|---|---|---|---|---|
| `getAnimLevel()` | level | 1 | 2 | 3 | 4 | 3 |
| `isHighGaussianLevel(ctx)` | level == 1 | ✔ | | | | false |
| `isMiddleGaussianLevel(ctx)` | level == 2 (theo tên; nhánh dự phòng khác ngưỡng) | | ✔ | | | false |
| `isMiddleOrHighAnimLevel(ctx)` | level <= 2 | ✔ | ✔ | | | false |
| `isLowGaussianLevel(ctx)` | level >= 3 | | | ✔ | ✔ | **true** |
| `isLightOsGaussianLevel()` | level == 3 | | | ✔ | | **true** |
| `isBPAnimLevel()` | level == 3 | | | ✔ | | **true** |
| `isBAnimLevel()` | level == 4 | | | | ✔ | false |

Nhánh dự phòng (khi cả DEBUG_LEVEL và ANIM_LEVEL đều = -1): dùng `OplusPlatformLevelUtils.getPlatformGaussianLevel()` với ngưỡng **khác** (`>=2` cho middle-or-high, `==1` cho low, `==3` cho high).

## Đầu vào độc lập (không phải tier)

| Đầu vào | Giá trị RMX3943 | Ảnh hưởng |
|---|---|---|
| `ro.oplus.4gb_device` | false | tắt toàn bộ nhánh `isWallpaperBlurDisable` |
| `com.android.systemui.gauss_blur_disabled` | có | tắt blur gauss ở mức feature |
| `com.android.systemui.pan_view_gauss_blur_disabled` | có | tắt blur pan view |
| `system_material_stroke_enable` | 0 | tắt viền material |
| `ro.oplus.display.disable.volume_blur` | 1 | **không có consumer** |
| `ro.oplus.gaussianlevel` | 1 | không được đọc trong SystemUI (chỉ native/framework) |

## Chính sách trình bày vs hỗ trợ render

- `ScrimUtil` là **chính sách trình bày của SystemUI** (quyết định trong suốt, blur mix, màu).
- `OplusPlatformLevelUtils` là **phân loại nền tảng** dùng khi không có prop.
- Blur thực tế còn bị chặn bởi **feature**, nên `isLowGaussianLevel == false` **không** bảo đảm có blur.
