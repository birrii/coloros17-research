# Hợp đồng "no-orphan-transparency" — áp lên RMX3943

## 1. Phát hiện trung tâm

Máy này **tắt gaussian blur ở mức feature**, không phải ở mức tier:

```xml
<!-- /my_product/etc/extension/com.oplus.app-features.xml -->
<app_feature name="com.android.systemui.pan_view_gauss_blur_disabled"/>
<app_feature name="com.android.systemui.gauss_blur_disabled"/>
<app_feature name="com.android.systemui.apply_light_os_qs_tile" args="boolean:false"/>
<app_feature name="com.android.systemui.light_os"/>
```

Đọc bởi `com/oplusos/systemui/common/feature/NotificationFeatureOption`:

```java
isGaussBlurDisabled     = isFeatureSupport(cr, STATIC_COMPONENT, "com.android.systemui.gauss_blur_disabled");
isPanViewBlurDisabled   = isFeatureSupport(cr, STATIC_COMPONENT, "com.android.systemui.pan_view_gauss_blur_disabled");
isWallpaperBlurDisabled = isFeatureSupport(cr, STATIC_COMPONENT, "com.android.systemui.wallpaper_blur_disabled");
isNotificationLightOs   = isFeatureSupport(cr, STATIC_COMPONENT, "com.android.systemui.notification_light_os_level");
```

| Cờ | Trên RMX3943 |
|---|---|
| `isGaussBlurDisabled` | **true** |
| `isPanViewBlurDisabled` | **true** |
| `isWallpaperBlurDisabled` | false (feature vắng) |
| `isNotificationLightOs` | false (feature vắng) |

## 2. Chuỗi làm mất nền (đã truy đủ)

```
persist.sys.oplus.anim_level = 1 hoặc 2
  -> ScrimUtil.isMiddleOrHighAnimLevel(ctx) == true          [level <= 2]
  -> MaterialColorManager.access$shouldSetTransparentColors() == true
  -> MaterialColorManager$setCurrentColorsByStateOnUiThread$1.run():
         setCurrentMaterialColor(0);                       // màu TRONG SUỐT
         currentCapsuleMaterialColor = 0;
         currentButtonMaterialColor  = 0;
         notifyMaterialColorChanged();
  -> NotificationBackgroundViewExtImp:
         if (Color.alpha(getCurrentMaterialColor()) > 0) drawable.setTint(color);
         // alpha == 0  =>  KHÔNG setTint
  -> thẻ notification không có nền
  -> blur lẽ ra phải nằm sau: bị tắt bởi isGaussBlurDisabled == true
  => ORPHAN TRANSPARENCY
```

Điểm mấu chốt: **hai đầu độc lập**. `anim_level ≤ 2` tạo ra độ trong suốt; feature `gauss_blur_disabled` bỏ lớp nền thay thế. Riêng lẻ thì không mất nền — cùng lúc thì mất.

## 3. Ngữ nghĩa số 0 (phân biệt theo yêu cầu)

| Giá trị | Ý nghĩa tại nơi nhận |
|---|---|
| `setCurrentMaterialColor(0)` | màu ARGB `0x00000000` — **trong suốt hoàn toàn**, không phải "chưa đặt" |
| `Color.alpha(0) == 0` | cổng so sánh trong `NotificationBackgroundViewExtImp` → bỏ qua `setTint` |
| `Integer ?: 0` trong `setCurrentColorsByState` | nếu `notificationCenterMaterialColor == null` thì ghi 0 → trong suốt (rủi ro ở mức 4) |
| `0` trả về từ `getRoundedCornersIfNeed` | bán kính 0 (khác hoàn toàn màu 0) |
| `null` drawable | không có drawable — khác alpha 0 |

## 4. Bảng tier (ScrimUtil, đã đọc toàn bộ)

| Predicate | Định nghĩa | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| `getAnimLevel()` | `debug.systemui.gaussblur_level` nếu != -1, ngược lại `persist.sys.oplus.anim_level` | 1 | 2 | 3 | 4 |
| `isHighGaussianLevel(ctx)` | `level == 1` | ✔ | | | |
| `isMiddleOrHighAnimLevel(ctx)` | `level <= 2` | ✔ | ✔ | | |
| `isLowGaussianLevel(ctx)` | `level >= 3` | | | ✔ | ✔ |
| `isLightOsGaussianLevel()` | `level == 3` | | | ✔ | |
| `isBPAnimLevel()` | `level == 3` | | | ✔ | |
| `isBAnimLevel()` | `level == 4` | | | | ✔ |

Ghi chú: nếu `DEBUG_LEVEL == -1` **và** `ANIM_LEVEL == -1` thì rơi về `OplusPlatformLevelUtils.getPlatformGaussianLevel()` (nhánh fallback, khác ngưỡng).

## 5. Vì sao 1 và 2 khác nhau (dù cùng "trong suốt")

| Khác biệt | 1 | 2 | Bằng chứng |
|---|---|---|---|
| `isHighGaussianLevel` | ✔ | ✘ | `ScrimUtil.isHighGaussianLevel` |
| `isMiddleOrHighAnimLevel` | ✔ | ✔ | như trên |
| nhánh "high performance" của Shell (`HIGH_PERFORMANCE_ANIM_LEVEL`) | ✔ | ✔ | `OplusShellStartingWindowUtils` |
| `VolumeMaterialCapability` dùng `isHighGaussianLevel` | ✔ | ✘ | `volume/utils/material/VolumeMaterialCapability$Companion` (3 chỗ) |
| `NotificationOverlayBackgroundView` dùng `isHighGaussianLevel` | ✔ | ✘ | 3 chỗ |

⇒ Ở **mức 1** có thêm nhánh "high" cho volume material và overlay background; **mức 2** rơi xuống nhánh trung bình. Đây là **route khác**, không chỉ là "mờ hơn".

## 6. Trạng thái "requested / supported / initialized / observed"

| Lớp | requested | supported | initialized | observed |
|---|---|---|---|---|
| Blur thẻ notification | có (thiết kế) | **KHÔNG** (`isGaussBlurDisabled`) | — | — |
| Blur panel CC | có khi level ≤2 | **KHÔNG** (`isGaussBlurDisabled`) | — | — |
| Static blur (`BlurTypePlatformStatic`) | có | phụ thuộc `ViewBlurProxy` | chưa đọc | — |
| Stroke (`system_material_stroke_enable`) | — | **0** (tắt trong settings) | — | — |

`system_material_stroke_enable=0` trong `settings_system.txt` ⇒ viền material cũng tắt. Vậy ở mức 1–2: **không nền, không blur, không viền**.

## 7. Việc còn thiếu (nhỏ nhất)

1. `SepQSTileResInteractor.startHighLightTileBackgroundCollection` / `getBlurBackground` — nguồn nền của tile QS (đây là mắt xích duy nhất chưa nối cho "Dark Mode tile").
2. `ScrimControllerExImp.refreshBehindDrawable()` — nhánh `isLowGaussianLevel` (6 chỗ) + `isLightOsGaussianLevel` (3 chỗ).
3. `ViewBlurManager.isKeyguardMaterialColorState()` + `OplusBlurStartable.start()`.
4. `BlurUtils.isMaterialBlurJumpSupported()` (classes2, đã baksmali — chưa đọc).
