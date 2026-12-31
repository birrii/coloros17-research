# 05.6B / 03 — Vật lý lò xo thật (không suy diễn)

## 1. Bộ tích phân

`hj.gdf` (`SpringForce`) là bản port của `androidx.dynamicanimation.animation.SpringForce`, giữ nguyên 3 nhánh:

- `dampingRatio > 1` (over-damped): hai nghiệm thực `r1 = -ζω + ω√(ζ²−1)`, `r2 = -ζω − ω√(ζ²−1)`;
- `dampingRatio == 1` (critical): `x(t) = (x0 + (ωx0 + v0)t)·e^{−ωt}`;
- `dampingRatio < 1` (under-damped): `ωd = ω√(1−ζ²)`, dao động tắt dần.

Với `ω = √stiffness` (`f37587gda = Math.sqrt(k)`), `naturalPeriod = 2π/√k` (`f37597gdk`).

`hj.gdg` (`SpringForceNs`) chỉ là wrapper đổi đơn vị: `super.gdd(value, velocity, timeNs/1_000_000)` → **đơn vị vận tốc là px/ms**.

## 2. Stiffness hiệu dụng — có hiệu chỉnh, không dùng số thô

`CustomRectFSpringAnim.b(channel, stiffness, dampingRatio)`:

```java
if (V != AnimationType.SWIPE_BREAK_LAUNCH) stiffness = gdl(stiffness);

gdl(k):  scale = (ValueAnimator.getDurationScale() != 0)
                ? (durationScale * P)^2 : 1f
         if (jj.gdh.gda()) scale *= 0.36f      // chế độ đo/eval
         return k / scale
```

- `P` = `WindowAnimParams.durationScaleMultiplier`. Giá trị **mặc định 1.0f**; chỉ khi `AppFeatureUtils.isCAnimationLevelEnabled()` (feature `com.android.launcher.rlm_c_animation_level`) thì `P = animType.gdj() ? 0.8f : 1.0f` — tức **0.8 cho nhóm swipe** (`SWIPE_TO_HOME`/`SWIPE_TO_CLIENT_HOME`/`SWIPE_TO_ASSISTANT`/`SWIPE_TO_CAPSULE`), 1.0 cho các type còn lại. Cùng nhánh đó còn đổi alpha thành `SpringConfig(2000, 1.2)` và **đặt `alphaStartDelay = 0`**.
- Trên RMX3943 feature `rlm_c_animation_level` **không có** ⇒ `isCAnimationLevelEnabled() == false` ⇒ `P = 1.0`, alpha dùng bảng (1000/1000, delay 20/80).
- Trên RMX3943: `durationScale = 1.0`, `jj.gdh.gda() == false` ⇒ **stiffness hiệu dụng = số trong bảng** (750/550/250…).
- Nếu người dùng hạ `animator_duration_scale` xuống 0.5 ⇒ stiffness hiệu dụng ×4 (lò xo cứng hơn, chạy nhanh hơn) — quan hệ bình phương, không tuyến tính.
- `SWIPE_BREAK_LAUNCH` **bỏ qua** hiệu chỉnh này.

## 3. Ngưỡng dừng

`zi.gdc` (`SpringHolder`):

```java
gdc(): v = 0.75f * minVisibleChange
       springForce.valueThreshold    = |v|
       springForce.velocityThreshold = |v| * 62.5      // px/ms -> px/s

gdd(dt, finished):
   if (alphaDelay > 0) { alphaDelay -= dt; if (alphaDelay > 0) return finished; }
   (value, velocity) = integrate(springForce, value, velocity, dt)
   value = clamp(value, min, max)
   if (!springForce.isAtEquilibrium(value, velocity)) { this.value = value; return finished; }
   this.value = target; this.velocity = 0; return true;   // kết thúc kênh
```

`minVisibleChange` lấy từ `WindowAnimParams.*MinChange` khi ≥ 0, ngược lại dùng giá trị tính động:

- `xMiniChange` và `widthMiniChange` được suy từ tỉ lệ thay đổi kích thước so với dịch chuyển tâm (nhánh `ui.gdc.gdd() || ui.gdc.gdc()`), sàn `0.1f`;
- `ti.gdu` là bộ duy nhất ghim cả 3 ngưỡng = `1.0f`.

⇒ Với `minVisibleChange = 1.0`: dừng khi `|Δvị trí| < 0.75 px` **và** `|vận tốc| < 46.875 px/s`.

## 4. Thời lượng

**Không có `duration`.** Kênh kết thúc khi `isAtEquilibrium` đúng. Có một mốc phụ:

```java
if (panorama.gdt() && elapsed >= naturalPeriod*1000 + 50) markFinished = true;
```

tức chỉ khi feature "panorama" bật, sau `2π/√k·1000 + 50 ms` (ví dụ k=750 → 229 + 50 = 279 ms) hệ thống coi như xong. Đây **không** phải duration của animation, chỉ là cờ.

Vì vậy mọi con số "183 ms", "250 ms", "283 ms" **không** mô tả animation lò xo này (xem `04-chu-so-huu-transition.md`).

## 5. Vận tốc ban đầu

- `SwipeUpHandlerCallbacks.initAnimStartVelocity(anim, PointF)` → `gda.N1(anim, velocity)`.
- `N1` lấy vận tốc cử chỉ (px/s), nhân hệ số theo `scale` (lerp giữa 2 mốc trong bảng `C1()`), **clamp** theo `maxVelocity`, rồi gọi `anim.e(vx, vy, vWidth, vRadio)`.
- Các trường nhận: `f21152gdk` (x), `f21160gds` (y), `f21128a` (width), `f21174k` (radio), `f21190s` (radius), `A` (alpha).
- Vận tốc **không** phụ thuộc mức animation ⇒ cùng một cú vuốt, nhánh `ta.gdx` (ζ≈0.82) sẽ dao động/vượt đích, nhánh `ta.gdc` (ζ=1.0) thì không.

## 6. Kênh alpha

- `alphaStartDelay` = cột "delay" trong bảng (20/80/85/140/20 ms).
- Alpha có stiffness riêng (1000/2000/3000) và ζ riêng (1.0, hoặc 0.86/0.85 ở `ti.gdm/ti.gdq/ti.gds`).
- `SpringHolder.gdd` trừ dần `alphaDelay` theo `dt` trước khi tích phân ⇒ alpha đứng yên trong suốt delay.

## 7. Bảy kênh và ý nghĩa hình học

| SpringChannel | Giá trị đích | Nguồn tham số |
|---|---|---|
| RECT_CENTER_X | `rectF.centerX()` | `ti.gde.gdi(speed)` |
| RECT_Y | `gdn(rectF)` (đỉnh hoặc đáy tuỳ hướng) | `gdk(speed)` |
| RECT_WIDTH hoặc HEIGHT | theo `mIsWithAnim` | `gde(speed)` |
| RECT_RADIO | tỉ lệ `height/width` | `gdj(speed)` |
| RECT_RADIUS | bán kính bo góc | `gdh(speed)` |
| RECT_ALPHA | 1.0 (hoặc 0.8 khi `gdj()`) | `gdc(speed)` + delay |
| RECT_ROTATE | góc xoay | `gda(speed)` |

`RECT_ALPHA` bị ép `stiffness=2000, ζ=1.2` khi `isAnimationLevelEnabled()` (nhánh C-level), và hệ số đích `0.8f` nếu `AnimationType.gdj()`.

## 8. Những gì KHÔNG tồn tại (đã kiểm chứng bằng grep toàn bộ 39.474 file smali/jadx)

| Tên bị đồn | Kết quả |
|---|---|
| `getRateStiffness()` | **không tồn tại** trong APK này |
| `ENABLE_SPRING_SLIDE_ANIM` | **không tồn tại** trong Launcher (không có trong `AppFeatureUtils`, `FeatureOption`, smali) |
| `initAllAnimations()` (method) | chỉ là **chuỗi log** `"initAllAnimations #"` trong `CustomRectFSpringAnim.g()` |
| `SpringPhysics`/`PhysicsEngine` riêng của OPlus | không có; dùng `SpringForce` port từ AndroidX |
