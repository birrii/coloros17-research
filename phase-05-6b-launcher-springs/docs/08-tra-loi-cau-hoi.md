# 05.6B / 08 — Tám câu hỏi và câu trả lời

## Q1. Spring thật của Launcher dùng stiffness/damping nào?

Không có một bộ số duy nhất. Có **12 bộ** (`ti.gda`…`ti.gdu`), chọn theo `AnimationType` và theo mức animation. Trên RMX3943 (mức 3), đường về Home dùng `ti.gdd`: **stiffness 750 → 550, dampingRatio 1.0**, delay alpha **20 → 80 ms**, rotate 550/400.

## Q2. Có phải mọi route dùng cùng một bộ số?

Không. `ta.gdc` (máy này) và `ta.gdx` (mức 1–2) là hai bảng khác nhau:

- cùng `SWIPE_TO_HOME`: `ti.gdd` (750, ζ=1.0) so với `ti.gdu` (200/120, ζ=0.82);
- cùng `REMOTE_CLOSE_TO_HOME`: `ti.gda` (750, ζ=1.0) so với `ti.gdn` (250/160, ζ=0.84).

Chênh lệch **3,75× stiffness** và **ζ khác** ⇒ cảm giác khác hẳn, không phải "cùng spring, khác tốc độ".

## Q3. Có "183 ms linear" nằm dưới spring không?

**Không.** 183 ms là `oplus_close_slide_exit_low.xml` (translate 0→50 %, interpolator `linear`), và caller duy nhất là `OplusResolverPinnedUtil` (transition Resolver). Nó không tham gia đóng app / về Home. Kết luận C4 cũ sai ở khâu gán surface.

## Q4. `MOVE_EASE` 250 ms là gì?

`MOVE_EASE` là `COUIMoveEaseInterpolator` = `PathInterpolator(0.3, 0.0, 0.1, 1.0)`. Nó được dùng cho animation chuyển trang Recents (`com/android/quickstep/v.java`), với thời lượng **340 / 550 / 650 / 700 ms** tuỳ cờ — **không tìm thấy 250 ms** gắn với nó.

## Q5. Ai sở hữu transition nào?

- Vuốt về Home: **Launcher** (`SwipeToHomeAnimCreator` / `SwipeToClientHomeAnimCreator`), spring thuần, không qua hệ thống.
- Nhấn Home / predictive back: **hệ thống** gửi `RemoteAnimationTarget`, Launcher dựng `AppCloseAnimatorCreator`.
- Vào Recents: state animation Recents của Launcher + remote animation cửa sổ app (WM Shell, chưa đọc).

## Q6. RenderKit làm gì? Có spring trong đó không?

RenderKit là engine **blur GPU** (EGL/GLES, FBO, shader, `BlurFilter`/`FastBlurFilter`/`OneSixteenthKawaseBlurFilter`, texture chia sẻ + EGL fence). **Không** có spring/vật lý. Bán kính và số pass chưa xác định (cần Ghidra).

## Q7. Có tái tạo được "Advanced Springs" cho Blurnie không?

**Được, với tham số riêng.** Cơ chế đã đủ đặc tả: 7 kênh độc lập, `SpringForce` chuẩn, hiệu chỉnh `k/(s·P)²`, ngưỡng dừng `0.75·minVisibleChange` và `×62.5`, delay alpha theo bảng, vận tốc ban đầu từ cử chỉ (đã scale + clamp). Các con số 750/550/250/200 là gu của OPlus — bản rewrite nên có bảng riêng.

## Q8. Còn thiếu gì để khép kín?

1. `services.jar` → `TransitionAnimationExtImpl` (animation remote phía system_server).
2. `SystemUI.apk` (112 MB) — blur pipeline và nơi có thể gọi `getPlatformAnimation`.
3. Ghidra cho `RenderEngine::blur` (bán kính, số pass).
4. Đo runtime (ADB) để xác nhận `x0…gdd()` và kiểm chứng cảm giác 750 vs 200.

Ba mục đầu là đọc tĩnh, làm được offline. Mục 4 cần bạn cho phép chạy ADB.
