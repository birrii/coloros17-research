# Bàn giao 05.6D — ưu tiên nghiên cứu native/rendering

## 1. Trạng thái U3/U4/U5 (còn mở, đã thu hẹp)

| # | Câu hỏi | Trạng thái | Bằng chứng hiện có |
|---|---|---|---|
| U3 | Launcher có ghi transaction trong lúc vuốt vào Recents? | **Có ghi** (nhiều writer), **chưa** xác định writer nào cho leash app | 12 file trong `com/android/quickstep` tạo `SurfaceControl.Transaction` (`nb`, `v`, `e3`, `g3`, `m0`, `lb`, `e1`, `p1`, `RecentsActivity`, `LauncherBackAnimationController`, `util/gdb`, `ea`) |
| U4 | Khi nào chuyển từ live surface sang snapshot/thumbnail? | **chưa** | `RecentsTransitionHandler` có `mRecentTasksController`, `BubbleHelper`; chưa đọc luồng snapshot |
| U5 | Ai giữ finish callback? | **một phần** | `RecentsTransitionHandler.mFinishTransactionSupplier`, `mIRemoteTransitionFinishedCallback`; `Transitions.onTransitionReadyInner` nhận cả start và finish transaction |

## 2. Ưu tiên cho 05.6D (native/rendering)

| # | Đối tượng | Câu hỏi cụ thể | Đầu vào |
|---|---|---|---|
| N1 | `RenderEngine::blur(int, float, int, float, float)` trong `librenderkit.so` | 5 tham số nghĩa là gì; bán kính; số pass; kích thước FBO | `renderkit/librenderkit.so`, sha256 `1d1775f8…24e2` |
| N2 | `OneSixteenthKawaseBlurFilter::getFboScaleValue()` | hệ số 1/16 dùng thế nào; có phụ thuộc mức animation? | cùng file |
| N3 | `FastBlurFilter::blur(float, Texture2D*, float, float)` | khác `BlurFilter` ở đâu; điều kiện chọn | cùng file |
| N4 | `SharedTexture` + EGL fence | ai cấp texture cho SystemUI; đồng bộ ra sao | cùng file + client Binder của `BlurService` |
| N5 | Shader (GLSL) nhúng | kernel blur, số tap | cần Ghidra/strings trên `.so` |

## 3. Câu hỏi Java → native cần trả lời trước khi vào 05.6D

1. Ai gọi `BlurService` (Binder) từ SystemUI/Launcher? (chưa tìm thấy client trong 2 APK đã đọc)
2. Tham số nào được truyền từ `BlurUtils.isMaterialBlurJumpSupported` / `OplusBlurStartable` xuống native?
3. Blur có phụ thuộc `anim_level` / `IS_LIGHTOS` / `LIGHT_OS_ANIM_LEVEL` không?

## 4. Những gì 05.6D **không** cần làm lại

- Không cần dựng lại bảng spring Launcher (đã có, 05.6B + sửa P ở 05.6C).
- Không cần dựng lại phân cấp Shell (đã có: `LIGHT_OS_ANIM_LEVEL`, `IS_LIGHTOS`, 28 lớp).
- Không cần đoán 183/280/350 ms (đã truy đủ ba họ resource).

## 5. Rủi ro nếu bỏ qua

| Bỏ qua | Hậu quả cho Blurnie |
|---|---|
| N1/N2 | blur không khớp "flagship look"; có thể quá đắt trên MT6835 |
| N4 | race texture giữa SystemUI và app → nhấp nháy khi vuốt |
| U4 | chuyển live→snapshot sai thời điểm → "nhảy" hình khi vào Recents |
