# SystemUI — writer nền cuối cùng theo từng bề mặt

Trạng thái tổng: **PARTIALLY_UNDERSTOOD**. Mục tiêu: xác định *ai ghi nền cuối cùng*, không chỉ "ai đặt màu trong suốt".

## 1. Vì sao `if (alpha > 0) setTint()` chưa đủ

`NotificationBackgroundViewExtImp` chỉ bỏ `setTint` khi alpha = 0. Nền cuối cùng vẫn có thể đến từ:
- drawable nền do resource/theme chọn (`R.drawable.notification_material_background`),
- tint cũ còn sót từ lần trước,
- nền của parent (`NotificationChildrenContainer`, `StackScrollLayout`),
- alpha của view cha,
- writer khác chạy sau (overlay, custom card).

Bảng dưới ghi rõ cái nào **đã xác minh** và cái nào **chưa**.

## 2. Bảng theo bề mặt

| Bề mặt | Writer đã xác minh | Cơ chế | Mức 1–2 | Mức 3 | Mức 4 | Còn thiếu |
|---|---|---|---|---|---|---|
| Thẻ notification | `NotificationBackgroundViewExtImp` | `Color.alpha(getCurrentMaterialColor()) > 0` → `setTint` | **alpha 0 ⇒ không tint** | nhánh `isBPAnimLevel` riêng (5 chỗ) | nhánh `isBAnimLevel` (2 chỗ) | nền resource gốc của drawable; tint cũ |
| Notification overlay | `NotificationOverlayBackgroundView` | dùng `isHighGaussianLevel` (3 chỗ) | nhánh high | nhánh thường | nhánh thường | thân hàm |
| Children container | `OplusNotificationChildrenContainerOverlayExImpl`, `NotificationChildrenContainerExtImp` | `getCurrentMaterialColor` + `isLowGaussianLevel` (5 chỗ) | kế thừa màu 0 | khác | khác | thân hàm |
| Panel Control Center | `QsViewBackgroundKt` | `isMixColorSupport = !isLowGaussianLevel` | blur mix **bật** | **tắt** (màu phẳng) | **tắt** | nguồn màu phẳng khi tắt |
| Tile QS | `apply_light_os_qs_tile=false` ⇒ kiểu tile thường; `OplusQSTileViewImpl` **không** chạm material/blur | — | nền tile thường | nền tile thường | nền tile thường | `SepQSTileResInteractor.startHighLightTileBackgroundCollection` |
| Scrim sau (shade) | `ScrimControllerExImp.refreshBehindDrawable` | `isWallpaperBlurDisable` → nhánh; `isLowGaussianLevel && !isThirdTheme && !isSuperPowerSave` → nhánh | nhánh low=false | nhánh low=true | nhánh low=true | đoạn gán drawable sau `:cond_5a` |
| Volume | `VolumeFeatureOption` (hằng số, không đọc) | — | — | — | — | `VolumeMaterialCapability.resolve` |
| Capsule (lock) | `CapsuleBackgroundHelper`, `CapsuleEarView` | `getCurrentCapsuleMaterialColor` | 0 | khác | khác | thân hàm |

## 3. Writer mức 3 cho màu notification-center

`setCurrentColorsByState` chỉ áp màu khi `isBAnimLevel()` (mức 4). Ở mức 3, **không** có writer nào trong `MaterialColorManager`. Ứng viên còn lại:
- `NotificationMaterialColorExImpl` (12 file tham chiếu) — chưa đọc `isSupported()` và các nhánh `NO_BLUR_*`;
- nhánh `onColorChanged` → `setCurrentColorWithTransition` (chỉ gọi trong chính manager).

⇒ **Đây là gap lớn nhất của SYS.** Không kết luận "mức 3 trong suốt" khi chưa đọc `NotificationMaterialColorExImpl`.

## 4. Chuỗi đã đóng (mức 1–2)

```
anim_level <= 2
 -> ScrimUtil.isMiddleOrHighAnimLevel = true
 -> shouldSetTransparentColors = true
 -> setCurrentMaterialColor(0), capsule=0, button=0
 -> NotificationBackgroundViewExtImp: alpha(0)==0 -> bỏ setTint
 -> không có blur thay thế (gauss_blur_disabled)
 => thẻ không nền
```

## 5. Dark mode

`QsColorUtil.isLowGaussianLevelColor(ctx, z)` và `isLowGaussianLevelColorWhenDarkMode(ctx, z)`:

```java
if (!getWallpaperBlurDisable()) return false;
boolean night = OplusDarkModeUtil.isNightMode(ctx);
if (!z && isGlobalThemeApplied(ctx)) return false;
return !night;   // bản WhenDarkMode: return night
```

Với `ro.oplus.4gb_device = false` ⇒ `getWallpaperBlurDisable()` = false ⇒ **cả hai luôn false** ⇒ nhánh "màu phẳng dự phòng" không bao giờ chạy trên máy này. Đây là lý do tile có thể không có nền dự phòng khi blur bị tắt.

## 6. Việc còn thiếu (theo thứ tự ưu tiên)

1. `NotificationMaterialColorExImpl.isSupported()` + các nhánh `NO_BLUR_*` (mức 3).
2. `SepQSTileResInteractor.startHighLightTileBackgroundCollection` (nền tile).
3. `ScrimControllerExImp.refreshBehindDrawable` từ `:cond_5a` trở đi.
4. `VolumeMaterialCapability.resolve`.
5. Drawable nền gốc của `NotificationBackgroundViewExtImp`.
