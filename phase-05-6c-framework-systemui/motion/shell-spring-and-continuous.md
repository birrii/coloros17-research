# P0 — Shell: spring slide, phân cấp LightOS và điều khiển leash

Nguồn: `SystemUI.apk` — `classes3.dex` (Shell transition), `classes4.dex` (OEM `com/oplus/transition/*`), `classes9.dex` (lambda stub). Tất cả bằng chứng dưới đây đọc từ smali (baksmali 3.0.10).

## 1. Phát hiện quyết định: `ENABLE_SPRING_SLIDE_ANIM` **có tồn tại** — nhưng ở Shell

05.6B kết luận "`ENABLE_SPRING_SLIDE_ANIM` không tồn tại". Điều đó đúng với **Launcher**, sai với **Shell**:

```
com/oplus/transition/SpringSlideAnimationController.<clinit>:
    ENABLE_SPRING_SLIDE_ANIM =
        SystemProperties.getBoolean("persist.wm.debug.spring_slide_anim", true)
        && !OplusShellStartingWindowUtils.LIGHT_OS_ANIM_LEVEL
```

⇒ Trên RMX3943, nếu `LIGHT_OS_ANIM_LEVEL == true` thì **spring slide của Shell bị tắt**, dù code có mặt.

## 2. Thang phân cấp của Shell (`OplusShellStartingWindowUtils.<clinit>`)

```java
S_ANIMATION_LEVEL = SystemProperties.getInt("persist.sys.oplus.anim_level", ...);
DEBUG_ADAPTIVE_SMOOTH_ANIM_PROP = getBoolean("persist.wm.debug.light_os_smooth_anim", false);
ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION =
        DEBUG_ADAPTIVE_SMOOTH_ANIM_PROP
     || OplusFeatureConfigManager.hasFeature("oplus.software.adaptive_smooth_animation");
HIGH_PERFORMANCE_ANIM_LEVEL = adaptive && (level == 1 || level == 2);
LIGHT_OS_ANIM_LEVEL         = adaptive && (level == 3 || level == 4);
LIGHT_OS_ANIM_LEVEL_MID     = adaptive && (level == 4);
```

Áp lên RMX3943 (`anim_level = 3`, feature **có**):

| Cờ | Giá trị | Hệ quả |
|---|---|---|
| `ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION` | **true** | nhánh "adaptive" bật |
| `HIGH_PERFORMANCE_ANIM_LEVEL` | false | không phải máy yếu |
| **`LIGHT_OS_ANIM_LEVEL`** | **true** | **tắt spring slide Shell** |
| `LIGHT_OS_ANIM_LEVEL_MID` | false | chỉ đúng ở mức 4 |
| `ENABLE_SPRING_SLIDE_ANIM` | **false** | Shell dùng animation XML thường |

Đây là **cơ chế phân cấp thật** của Shell: cùng một feature `adaptive_smooth_animation`, mức 1–2 → "high performance", mức 3–4 → "LightOS", và LightOS **loại bỏ** spring slide.

## 3. `SpringSlideAnimationController` — đặc tả đầy đủ

### 3.1 Vòng đời và API

| Thành phần | Chi tiết |
|---|---|
| Constructor | `(ShellExecutor animExecutor, ShellExecutor mainExecutor, TransactionPool)` |
| Hằng số res hỗ trợ | `initSupportsResMap()`: `oplus_open_slide_enter`, `oplus_open_slide_exit`, `oplus_close_slide_enter`, `oplus_close_slide_exit`, `oplus_open_slide_exit_no_alpha`, `oplus_close_slide_enter_no_alpha` (đều thuộc `com.android.wm.shell.R.anim`) |
| Bản đồ X | `getXValueFromResId(int) -> float[]{startX, endX}` (bảng dưới) |
| Tạo animation | `buildSpringSlideAnim(Animator, Runnable, Bundle)`, `startSpringSlideAnimInstead(IBinder, Animator)` |
| Kết thúc | `endTargetSpringSlideAnim(IBinder, Animator) -> boolean`, `removeSpringSlideAnim(...)` |
| Ghép nối | `getMatchedContinueValue(IBinder, Change, boolean) -> ContinueValue`, `getMatchedContinueValueWithChange(...)`, `saveBackAnimContinuePair(...)`, `hasContinueInfo(IBinder)` |
| Hình học | `getSpringWindowCornerRadius(Change, Animation, float) -> float`, `transferDefaultAnimToSpringInfo(IBinder, Change, float, int)` |
| Chọn dùng | `markUseSpringSlideAnim(TransitionInfo, int, Change)`, `shouldUseSpringSlideAnim(Bundle)`, `canUseSpringSlideAnim(TransitionInfo)` |

### 3.2 Bảng X (dịch chuyển ngang) theo resource

| resId (`R.anim`) | `float[]{start, end}` |
|---|---|
| `oplus_open_slide_enter` | `{1.0, 0.0}` |
| `oplus_open_slide_exit` | `{0.0, -0.3}` |
| `oplus_open_slide_exit_no_alpha` | `{0.0, -0.3}` |
| `oplus_close_slide_enter` | `{-0.3, 0.0}` |
| `oplus_close_slide_enter_no_alpha` | `{-0.3, 0.0}` |
| `oplus_close_slide_exit` | `{0.0, 1.0}` |

Đây chính là các giá trị `fromXDelta/toXDelta` của animation XML tương ứng — controller **đọc lại ngữ nghĩa của XML** rồi thay bằng lò xo.

### 3.3 Điều kiện bật (chuỗi `markUseSpringSlideAnim`)

```
ENABLE_SPRING_SLIDE_ANIM
&& TransitionInfo ext.getCanUseSpringSlideAnim()   // qua OplusTransitionReflectionHelper.methodInvokeOnExt
&& canUseSpringSlideAnim(info)                      // hiện trả hằng true
&& matchResId(animResId)                            // phải là 1 trong 6 res ở trên
&& OplusTransitionReflectionHelper.getWindowInfoBundleFromChange(change) != null
&& shouldUseSpringSlideAnim(bundle)
      bundle.getBoolean("skipDefaultContinueTransformation", false) == true
   || bundle.getParcelable("springAnimParameter") != null
```

### 3.4 Vật lý (trong `SpringSlideAnim.buildSpringSlideAnimInner`)

```java
SpringForce f = new SpringForce();
f.setStiffness(350.0f);
f.setDampingRatio(1.0f);
SpringAnimation a = new SpringAnimation(new FloatValueHolder(startX));
a.setSpring(f);
a.setMinimumVisibleChange(1.3f);       // -> valueThreshold 0.975, velocityThreshold ~60.9
```

| Tham số | Giá trị |
|---|---|
| stiffness | **350.0** |
| damping ratio | **1.0** (critical, không overshoot) |
| minimumVisibleChange | **1.3** |
| engine | `com.android.internal.dynamicanimation.animation.SpringAnimation` + `SpringForce` + `FloatValueHolder` |
| vận tốc ban đầu | **chưa thấy** trong `buildSpringSlideAnimInner` (chỉ `FloatValueHolder(startX)`) — cần đọc `setStartAndEndState` để xác nhận |
| áp dụng transaction | `setCrop`, `setFrameTimelineVsync(Choreographer.getVsyncId())`, `apply()` trong update listener |
| hủy | `endSpringSlideAnim()` → `mSpringAnimation.cancel()` |

### 3.5 So sánh với Launcher `CustomRectFSpringAnim`

| Khía cạnh | Launcher | Shell |
|---|---|---|
| Engine | port `androidx.dynamicanimation.SpringForce` | `com.android.internal.dynamicanimation.SpringAnimation` |
| Kênh | 7 kênh (`SpringChannel`) | 1 kênh X (+ crop/radius) |
| stiffness | 750/550 (mức 3), 200/120 (mức 1–2) | **350** |
| damping | 1.0 | **1.0** |
| ngưỡng | 0.75 × minVisibleChange | 1.3 → 0.975 / 60.9 |
| hiệu chỉnh `durationScale` | có (`k/(s·P)²`) | **chưa thấy** |
| chọn tham số | bảng `ti.*` theo `AnimationType` | theo resId animation XML |
| bật/tắt | luôn dùng cho Home | `ENABLE_SPRING_SLIDE_ANIM` ∧ ext ∧ bundle |
| phân cấp | `ui.gdc` (mức 3/4 → `ta.gdc`) | `LIGHT_OS_ANIM_LEVEL` (mức 3/4 → **tắt**) |

⇒ Hai bên **chia sẻ họ vật lý** (cùng `SpringForce`, cùng ζ = 1.0) nhưng **không** chia sẻ bảng số, kênh hay cơ chế chọn.

## 4. Các cờ khác trong `ShellContinuousTransitionUtils.<clinit>`

| Cờ | Nguồn | Mặc định |
|---|---|---|
| `ENABLE_ADAPTIVE_SMOOTH_ANIM_TRANSITION` | feature `oplus.software.adaptive_smooth_animation` | theo feature |
| `DEBUG_NAV_BLOCKABLE_ANIM` | `persist.wm.debug.nav_blockable_animation` | false |
| `ENABLE_NAV_INTEGRATION` | `persist.wm.debug.nav_integration` | false |
| `S_ANIMATION_LEVEL` | `persist.sys.oplus.anim_level` | — |
| `LIGHT_OS_ANIM_LEVEL_LOW` | `level == 4` | — |
| `ENABLE_CONTINUOUS_REMOTE` | prop (đọc thêm ở mục 5) | — |
| `ENABLE_REMOTE_TO_REMOTE` | `v4 && (HIGH_PERFORMANCE_ANIM_LEVEL || v2)` | — |
| `ENABLE_PREDICTIVE_CONTINUOUS_REMOTE` | `persist.wm.enable.predictive.continuous` | **true** |
| `ENABLE_FULL_SCENE_CONTINUOUS` | `persist.full_scene_continuous.enable` | **true** |
| `ENABLE_ACTIVITY_OR_TASK_SECONDARY_CONTINUOUS` | `persist.transition.activity_or_task.secondary.enable` | **true** |
| `LOG_DEBUG` | `persist.sys.assert.panic` ∨ `persist.sys.alwayson.enable` | false |
| `SKIP_DEFAULT_CONTINUE_TRANSFORMATION_ACTIVITIES` | hằng danh sách | `com.tencent.mm.ui.chatting.AppAttachNewDownloadUI` |

## 5. Hệ quả cho mục tiêu "full flagship"

1. Cơ chế spring của Shell **có trong ROM** nhưng bị `LIGHT_OS_ANIM_LEVEL` khóa trên máy này ⇒ bản Blurnie muốn "full flagship" phải **tự bật** nhánh spring slide (tương đương mức 1–2) chứ không cần viết lại từ đầu.
2. `SpringSlideAnimationController` chỉ thay **X translation** (và crop/radius) của 6 animation slide; nó không phải engine 7 kênh như Launcher.
3. Điều kiện `shouldUseSpringSlideAnim` đòi `springAnimParameter` trong bundle ⇒ phải có bên gửi kèm (nghi `DefaultTransitionHandler` hoặc `ShellPreReadyController`) — **chưa** xác minh.

## 6. Việc còn thiếu (đã ghi nhận, chưa kết luận)

| # | Câu hỏi | Trạng thái |
|---|---|---|
| S1 | Ai gọi `buildSpringSlideAnim` / `startSpringSlideAnimInstead`? | chưa |
| S2 | Ai đặt `springAnimParameter` vào bundle? | chưa |
| S3 | `ENABLE_CONTINUOUS_REMOTE` đọc prop nào? | chưa (cần đọc phần đầu `<clinit>`) |
| S4 | Animation XML của **Shell** (`com.android.wm.shell.R.anim.oplus_*_slide_*`) dài bao nhiêu ms? | chưa (res của SystemUI) |
| S5 | `setStartAndEndState` có truyền vận tốc ban đầu? | chưa |
