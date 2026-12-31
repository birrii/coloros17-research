# 05.6B / 06 — Hợp đồng theo capability (verdict)

Thang verdict dùng lại từ các pha trước:
`REPRODUCIBLE` (làm lại được, có đủ đặc tả) · `REPRODUCIBLE WITH OWN PARAMETERS` (cơ chế rõ, số do mình chọn) · `DEFER FOR SPECIFIC EVIDENCE` (thiếu bằng chứng) · `NOT REPRODUCIBLE`.

## CAP-01 — Advanced Springs (về Home / đóng app)

**Verdict: `REPRODUCIBLE WITH OWN PARAMETERS`** (nâng từ `DEFER` của 05.6A)

Đặc tả đủ để viết lại:

1. **Kiến trúc**: 7 kênh độc lập (`centerX, y, width/height, ratio, radius, alpha, rotate`), mỗi kênh 1 `SpringForce` + 1 `SpringHolder`; một `CustomRectFSpringAnim` giữ cả 7.
2. **Chọn tham số**: `AnimationType` × (mức animation 3/4 ? bảng thiết bị : bảng phổ thông) × tốc độ 0/1.
3. **Vật lý**: `SpringForce` chuẩn (3 nhánh damping), `ω=√k`, vận tốc px/ms.
4. **Hiệu chỉnh**: `k_eff = k / (durationScale·P)²`; `P=1.0` hoặc `0.8`.
5. **Dừng**: ngưỡng vị trí `0.75·minVisibleChange`, vận tốc `0.75·minVisibleChange·62.5`; không có duration.
6. **Alpha**: delay riêng 20/80/85/140 ms tuỳ bảng.

Không tái tạo được (và không cần): các con số 750/550/250/200… là **gu của OPlus**, không phải thuật toán. Bản rewrite dùng bảng riêng nhưng giữ nguyên cấu trúc 7 kênh + quy tắc hiệu chỉnh.

## CAP-02 — Blur (BlurService / RenderKit)

**Verdict: `DEFER FOR SPECIFIC EVIDENCE`**

- Đã xác định: engine GPU, có `BlurFilter`, `FastBlurFilter`, `OneSixteenthKawaseBlurFilter`, texture chia sẻ + EGL fence.
- Chưa có: bán kính, số pass, cách chọn giữa các filter, ngưỡng chất lượng theo mức animation.
- Cần: dịch ngược `RenderEngine::blur` bằng Ghidra (1–2 giờ), hoặc log runtime.

## CAP-03 — Quyền sở hữu transition

**Verdict: `REPRODUCIBLE`** cho phía Launcher; **`DEFER`** cho phía hệ thống.

- Launcher: bảng định tuyến đầy đủ ở `04-chu-so-huu-transition.md`, có thể viết lại chính xác.
- Hệ thống (WM Shell / SystemUI / `TransitionAnimationExtImpl`): chưa đọc ⇒ không khẳng định.

## CAP-04 — "Light animation" (LightOS)

**Verdict: `NOT APPLICABLE` trên RMX3943 cho đường Home.**

`ui.gdc.gda() == false` ⇒ `LightAnimInterceptor` không bật `force_light_anim`; các resource `*_low` chỉ phục vụ Resolver. `ro.oplus.lightos=true` ảnh hưởng **thang platform** (1), không ảnh hưởng spring của Launcher.

## Bảng tổng

| Capability | 05.6A | 05.6B | Thay đổi |
|---|---|---|---|
| Advanced Springs | DEFER | **REPRODUCIBLE WITH OWN PARAMETERS** | có đặc tả đầy đủ |
| Blur | DEFER | DEFER | thêm bằng chứng engine, thiếu hằng số |
| Transition ownership | DEFER | **REPRODUCIBLE** (Launcher) | bảng định tuyến |
| Light animation | DEFER | **NOT APPLICABLE** | bác bỏ giả thuyết |
