# Cổng và hành vi dự phòng

Đầu vào của máy (từ dump): `persist.sys.oplus.anim_level=3`, `ro.oplus.gaussianlevel=1`, `ro.surface_flinger.supports_background_blur=1`, `system_material_blur_enable=1`, `system_material_stroke_enable=0`, `disable_window_blurs=0`, features `gauss_blur_disabled` và `pan_view_gauss_blur_disabled`, `com.oplus.blur` không cài.

Mức mà SystemUI dùng lấy từ `persist.sys.oplus.anim_level` (hoặc `debug.systemui.gaussblur_level`), **không** phải `ro.oplus.gaussianlevel`.

## 1. Theo mức (giữ nguyên mọi đầu vào khác)

| Quyết định | 1–2 | 3 (hiện tại) | 4 |
|---|---|---|---|
| Card trong shade (`decideBlurType`) | `Non` (vì gauss tắt) | `BlendWallpaper` | `Non` |
| Card trên keyguard | `Non` | `Non` | `Non` |
| Màu card trong suốt | có | chỉ khi không ở keyguard | theo nhánh mức 4 |
| Heads-up | `Motion` | `Non` | `Non` |
| Scrim phía sau | `Non` (vì gauss tắt); drawable `AutoBlurDrawable` | `WallpaperBlurDrawable`, `BlurType` `Non` | như mức 3, riêng bouncer có cờ con |
| `setBackgroundRenderEffect` | được | **từ chối** | **từ chối** |
| Material COUI | theo setting | tắt | tắt |
| `OplusBlurStartable` gọi `initBlur` | không (gauss tắt) | không (gauss tắt) | không |

Các ô "theo nhánh" và cột mức 4 chỉ suy từ các hàm đã đọc; chưa được dựng thành toàn bộ đường đi.

## 2. Nếu chỉ gỡ `gauss_blur_disabled`

| Mức | Hệ quả tĩnh dự đoán |
|---|---|
| 1–2 | Card và scrim chuyển sang `PlatformStatic`, cần BlurService. Thiếu `com.oplus.blur`: không vẽ nội dung blur, chỉ còn lớp mask/tint nếu có. |
| 3 | Card vẫn `BlendWallpaper` (không xét feature này). `OplusBlurStartable` bắt đầu bind BlurService; scrim phía sau vẫn do `refreshBehindDrawable` cho ảnh hình nền mờ. |

Đây là dự đoán, chưa chạy thử. Feature `pan_view_gauss_blur_disabled` là cổng riêng.

## 3. Khi thiếu thành phần

| Thiếu | Hành vi |
|---|---|
| `com.oplus.blur`, SystemUI `PlatformStatic` | `bindService` trả false → thử lại 1 s, 2 s, 4 s… trần 1 giờ. `getBlurDrawable` vẫn trả drawable blur; `placeHolderColor=0` nên không vẽ nội dung. Không tự rơi về `MaskDrawable`. |
| `com.oplus.blur`, Launcher | kiểm gói trước; `isBlurEnabled=false`, đi đường không blur. |
| Surface chưa hợp lệ hoặc view bị `excludeRules` loại | không tạo drawable; `getBlurDrawable` trả drawable dự phòng. |
| `anim_level>2`, `setBackgroundRenderEffect` | trả `false`, ghi log `RenderNode_Blur`; view không có backdrop blur. |
| Wallpaper bitmap chưa sẵn | `BlendDrawable` vẽ placeholder (mặc định trong suốt) cho tới khi có ảnh. |
| Theme bên thứ ba, siêu tiết kiệm pin | nhiều bộ chọn trả `Non`; card đặt trong suốt theo `shouldSetTransparentColors`. |

`SystemUI` còn bù một phần khi gauss tắt: `ScrimStateExImp.getScrimAlpha()` trả 1.0 (scrim đặc). Card thì không được bù ở đây: `setDrawableMaterialColor` chỉ thay màu 0 bằng `notification_material_background_color_compass` ở mức 4 hoặc mức 3 ngoài shade, không phải mức 1–2.

## 4. Gợi ý cho Blurnie (chưa phải thiết kế)

- Muốn blur ở mức cao trên máy này thì phải xử lý **đồng thời**: feature `gauss_blur_disabled`, sự có mặt của `com.oplus.blur`, và đường màu card. Thiếu một trong ba sẽ ra trạng thái trong suốt không mờ.
- Đường rẻ nhất đã có sẵn trong firmware là B5 (hình nền mờ). Nó chỉ mờ hình nền, **không** mờ ứng dụng phía sau.
- B2/B3 không cần BlurService và máy khai báo SurfaceFlinger hỗ trợ blur; chi phí trên Mali-G57 MC2 chưa đo.
- `HIGH anim_level` đồng thời **bật lại** B6 và COUI material; cần kiểm riêng vì chúng không phụ thuộc feature gauss.
