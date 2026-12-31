# P0 — Bản đồ kiến trúc Shell transition (OEM)

Nguồn: `SystemUI.apk`; smali của `classes3.dex` (AOSP Shell + hook), `classes4.dex` (OEM), `classes9.dex` (stub). Tổng **28 lớp** dưới `com/oplus/transition`, **47.001 dòng** smali.

## 1. Kiểm kê lớp (số dòng smali / số method)

| Lớp | Dòng | Method | Vai trò |
|---|---|---|---|
| `ShellContinuousTransitionController` | 24.139 | 202 | Bộ điều khiển "continuous" trung tâm: leash, continue-value, chuyển tiếp giữa remote animation |
| `OplusAnimationController` | 7.274 | 70 | Chính sách animation: `getOplusDefaultTransition`, `forceLoadOplusAnim`, `checkAndLoadCustomAnimation`, `getRoundedCornersIfNeed`, `adjustZBoostForLayer`, `avoidDelegateToRemote` |
| `ShellContinuousTransitionUtils` | 3.178 | 48 | Cờ tĩnh + tiện ích ma trận/biến đổi (`MATRIX_VALUES_CACHE`, `IDENTITY_MATRIX_CACHE`) |
| `SharedReflectionHelper` | 3.118 | 33 | Reflection dùng chung |
| `SpringSlideAnimationController` | 1.456 | 26 | Thay 6 animation slide bằng lò xo (350/1.0) |
| `ShellPreReadyController` | 1.345 | 22 | Trạng thái "pre-ready" của transition |
| `SpringSlideAnimationController$SpringSlideAnim` | 1.246 | 26 | Một kênh lò xo X + crop |
| `WCTExtInfoReflectionHelper` | 810 | 10 | Reflection cho `TransitionInfo` ext |
| `OplusTransitionReflectionHelper` | 787 | 12 | `methodInvokeOnExt`, `getWindowInfoBundleFromChange` |
| `OplusCompatModeAnimationController` | 647 | 9 | Animation cho compat-mode (app chưa hỗ trợ) |
| `OplusRotationAnimationController` | 622 | 6 | Animation xoay màn hình |
| `FlexibleSubDisplayTransition` | 589 | 12 | Màn phụ (fold/flip) |
| `SpringSlideAnimationController$SpringAnimParameter` | 278 | 12 | Parcelable: resId, range, bounds, position, cornerRadius, clipRect |
| `OplusShellLightOSTransition` | 209 | 4 | **LightOS ở mức Shell** |
| `FlexibleTransitionUtils` | 171 | 7 | Tiện ích màn phụ |
| `SpringSlideAnimationController$ContinueValue` | 74 | 4 | Giá trị "continue" (ghép nối) |
| `OplusShellDynamicLogConfig` (classes9) | 69 | 3 | Cấu hình log động |
| `OplusAnimationController$PackageRemovedReceiver` | 93 | 3 | Dọn trạng thái khi gỡ app |
| `ShellPreReadyController$1` | 105 | 2 | Callback |
| + 9 lớp lambda/stub | 22–64 | 1–2 | Synthetic |

## 2. Hai cổng LightOS **độc lập**

Đây là điểm dễ nhầm nhất của cả phase:

| Cổng | Nguồn | Giá trị trên RMX3943 | Tác dụng |
|---|---|---|---|
| `OplusShellLightOSTransition.IS_LIGHTOS` | feature `oplus.software.windowanimaiton.light` | **true** (feature có) | Bật nhánh LightOS của Shell (animation "compact window", dark-mode loading, WeChat cố định) |
| `OplusShellStartingWindowUtils.LIGHT_OS_ANIM_LEVEL` | `adaptive_smooth_animation` ∧ `anim_level ∈ {3,4}` | **true** | **Tắt** `ENABLE_SPRING_SLIDE_ANIM` |

Hai cổng này **không** đọc nhau. Một cái là feature tĩnh của ROM, một cái là mức hiệu năng theo `anim_level`.

### `OplusShellLightOSTransition` (đọc toàn bộ, 4 method)

```java
IS_LIGHTOS = hasFeature("oplus.software.windowanimaiton.light");
OPLUS_FEATURE_WINDOW_ANIM_LOW_END_CONFIG = hasFeature("oplus.software.windowanimaiton.low.end.config"); // false
FIXED_LIGHTOS_ANIMATION_PACKAGE = {"com.tencent.mm"};          // WeChat luôn dùng animation LightOS
mUseDarkModeLoading = hasFeature("oplus.dark_mode.switch.loading");

Animation loadLightCompactWindowAnimation(AnimationOptions opts, boolean z)  // chỉ tablet: isTabletDevice()
void onConfigurationChanged(Configuration cfg)
```

`IS_LIGHTOS` được dùng ở: `AdaptiveSmoothShellAnimManager` (2 chỗ), `TransitionAnimationUtil` (1), `OplusFoldingSwitchAnimationController` (1), `OplusAnimationController` (3), `OplusRotationAnimationController` (2).

## 3. Sơ đồ mở/đóng app (đã có bằng chứng)

```
MỞ APP (từ Launcher)
  Launcher: AnimationType.LAUNCH_FROM_HOME
    └─ CustomRectFSpringAnim (7 kênh, 750/550 hoặc 1000/600)     [Launcher, đã chứng minh]
  Shell (SystemUI):
    Transitions.onTransitionReadyInner(IBinder, TransitionInfo, startT, finishT)
      └─ mDefaultTransitionHandler (DefaultTransitionHandler)
           ├─ OplusAnimationController.getOplusDefaultTransition(...) / checkAndLoadCustomAnimation(...)
           ├─ SpringSlideAnimationController.getUseSpringSlideAnimResId(change)
           ├─ SpringSlideAnimationController.startSpringSlideAnimInstead(IBinder, Animation)   [nếu bật]
           ├─ DefaultSurfaceAnimator -> buildSpringSlideAnim(...)                               [nếu bật]
           └─ getSpringWindowCornerRadius(change, animation, radius)
  WindowManager (system_server, services.jar): tạo TransitionInfo + leash (chưa đọc sâu)

ĐÓNG APP (Home key)
  system_server -> TransitionInfo(TRANSIT_TO_HOME)
    Shell: DefaultTransitionHandler -> animation XML `oplus_close_slide_*` (350 ms, hoặc `_low`)
      nếu ENABLE_SPRING_SLIDE_ANIM: thay bằng lò xo 350/1.0
    Launcher nhận RemoteAnimationTarget -> AppCloseAnimatorCreator -> CustomRectFSpringAnim (750/550)
```

## 4. Vì sao "183 ms" vẫn xuất hiện trên máy này

1. `LIGHT_OS_ANIM_LEVEL = true` ⇒ `ENABLE_SPRING_SLIDE_ANIM = false` ⇒ Shell dùng **animation XML**, không dùng lò xo.
2. Animation XML của Shell (`com.android.wm.shell.R.anim.oplus_*_slide_*`) là bản sao độc lập với `oplus-framework-res`; thời lượng của chúng **chưa** đọc (S4).
3. Vì vậy "cảm giác 183 ms linear" có thể đến từ Shell (route đóng app), không phải từ Launcher (route vuốt về Home). Kết luận 05.6B "183 ms chỉ thuộc Resolver" **chỉ đúng cho `oplus-framework-res`**; bản Shell cùng tên chưa được kiểm.

## 5. Cờ điều khiển đã xác minh

| Cờ | Nguồn | Mặc định | Trạng thái trên máy |
|---|---|---|---|
| `ENABLE_SPRING_SLIDE_ANIM` | `persist.wm.debug.spring_slide_anim` ∧ !LIGHT_OS_ANIM_LEVEL | true | **false** |
| `IS_LIGHTOS` | feature `oplus.software.windowanimaiton.light` | — | **true** |
| `OPLUS_FEATURE_WINDOW_ANIM_LOW_END_CONFIG` | feature `…low.end.config` | — | false |
| `ENABLE_CONTINUOUS_REMOTE` | `interrupt_remote_animation` | true | true (chưa xác nhận runtime) |
| `ENABLE_FULL_SCENE_CONTINUOUS` | `persist.full_scene_continuous.enable` | true | true |
| `ENABLE_PREDICTIVE_CONTINUOUS_REMOTE` | `persist.wm.enable.predictive.continuous` | true | true |
| `ENABLE_ACTIVITY_OR_TASK_SECONDARY_CONTINUOUS` | `persist.transition.activity_or_task.secondary.enable` | true | true |
| `ENABLE_NAV_INTEGRATION` | `persist.wm.debug.nav_integration` | false | false |
| `LIGHT_OS_ANIM_LEVEL_LOW` | `anim_level == 4` | — | false |
