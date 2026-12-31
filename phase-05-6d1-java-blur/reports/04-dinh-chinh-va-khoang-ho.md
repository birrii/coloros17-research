# Đính chính và khoảng hở

## 1. Đính chính các phase trước

| Nội dung cũ | Sửa lại | Bằng chứng |
|---|---|---|
| Nền CC panel dựng bằng `createMixColorDrawableForQsView` + `PlatformStatic` (EV-020, `material-matrix.csv` mức 1–2) | Nhánh này không tới được; `isMixColorSupport(provider)` luôn false | EV-6D1-13 |
| `ro.oplus.display.disable.volume_blur=1` tắt blur âm lượng (EV-024), được nêu như một cổng trong bàn giao 05.6D | Không thấy consumer; không tính là cổng (bảng Gaussian đã ghi đúng) | EV-6D1-14 |
| "Trên RMX3943 blur bị chặn trước compositor" | Chỉ đúng cho một số đường. B5 vẫn chạy ở mức 3; không phải caller nào cũng xét feature gauss | EV-6D1-04, 06, 23 |
| `BlurTypePlatformStatic` có thể vẫn "chạy" bằng ảnh chụp tĩnh | Không. `PlatformStatic` đi qua BlurService; ảnh chụp tĩnh là `BlurType.Static` | EV-6D1-10, 16, 19 |
| Chưa rõ SystemUI/Launcher gọi BlurService ở đâu | `com.oplus.posteffect.manager.BlurDrawableManager` | EV-6D1-17 |

Trả lời năm câu hỏi của `phase-05-6d1-handoff.md`:

1. Bán kính khi gauss tắt: `BlurConfig` không rẽ nhánh theo cờ này; bộ chọn đổi `BlurType`.
2. `PlatformStatic` không đọc ảnh chụp tĩnh.
3. `StaticBlurManager` tự chụp màn hình qua `OplusScreenshotHelper`, thu 0.05, blur CPU. Hình nền mờ là đường khác (`WallpaperBlurManager`). Nguồn ảnh là `OplusWindowManager.getScreenshot` (phía server chưa đọc).
4. SystemUI không JNI trực tiếp tới RenderKit.
5. `librenderkit` được BlurService nạp. Ký hiệu export **chưa kiểm** trong phase này.

## 2. Khoảng hở tĩnh còn lại

| # | Việc | Vì sao chưa đóng |
|---|---|---|
| G1 | Bảng đầy đủ cho scrim phía trước, bouncer, keyguard | mới đọc bộ chọn chính |
| G2 | Volume, shutdown, capsule, menu, QS seekbar: đường đi theo mức | mới lập danh mục (`blur-surfaces.csv`) |
| G3 | Cổng blur của Launcher `OplusDepthController` và BackdropBlurView của plugin | chưa đọc |
| G4 | COUI bản Launcher/plugin/uxdesign có cùng cổng mức không | chỉ đọc bản SystemUI |
| G5 | Ánh xạ 30 float → tham số `nativeBlur` | code service bị obfuscate, chưa truy |
| G6 | `HwGaussBlurManager` (oplus-services) | chưa đọc |
| G7 | Nội dung AGSL | chưa đọc |
| G8 | Writer cho QS tile / icon dark mode (EV-022) | chưa truy |
| G9 | U3 per-frame, C3 radius của các phase trước | ngoài phạm vi blur, không làm |

"Đóng khoảng hở tĩnh" **chưa hoàn thành**: G1–G8 còn mở.

## 3. Cần thiết bị

- Card mức 3 có thực sự hiện hình nền mờ không (chưa có ảnh chụp).
- Trạng thái thực của `config_feature.db` so với XML trong dump.
- protectionLevel của `OPLUS_COMPONENT_SAFE`.
- Chi phí GPU của B1/B2/B3 trên MT6835.

## 4. Phase native tiếp theo (05.6D.2)

`librenderkit.so` (từ APK BlurService): `nativeBlur`, `nativeRender`, `nativeCreate(w,h,0.25)`; số pass, offset, định dạng FBO; `SharedTexture` và đồng bộ. `libhwui`: `setOplusMaterial*`, `setBackdropRenderEffect`.
