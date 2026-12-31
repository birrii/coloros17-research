# 05.6B / 04 — Ai sở hữu transition nào

## 1. Bảng định tuyến (đọc từ code, không suy đoán)

| Tình huống | Cơ chế | Lớp tạo animation | `AnimationType` | Tham số spring |
|---|---|---|---|---|
| Vuốt lên về Home (cử chỉ, cùng tiến trình) | Launcher tự chạy | `SwipeToHomeAnimCreator` | `SWIPE_TO_HOME` | `ta.gdc` → `ti.gdd` (750/550, ζ=1.0, delay 20/80) |
| Vuốt lên về Home "client" (khi app còn sống) | Launcher tự chạy | `SwipeToClientHomeAnimCreator` | `SWIPE_TO_CLIENT_HOME` | `ta.gdc` → `ti.gdd` (750/550, delay 20/80) |
| Vuốt lên vào Recents | state animation của Recents + remote animation của cửa sổ app | `com/android/quickstep/v.java` (RecentsView) + WM/Shell | `SWIPE_TO_RECENTS` | `ta.gdc` → `ti.gdd` (nếu có `CustomRectFSpringAnim` cho cửa sổ) |
| Nhấn Home (3 nút / phím cứng) | **remote** — system gửi `RemoteAnimationTarget` | `LauncherAnimationRunner` → `AppCloseAnimatorCreator` | `REMOTE_CLOSE_TO_HOME` | `ta.gdc` → `ti.gda` (750/550, delay 20/85) |
| Predictive back về Home | remote | như trên | `PREDICTIVE_BACK_TO_HOME` | `ti.gda` |
| Vuốt lên giữ → capsule | Launcher | `CapsuleAnimatorCreator` | `SWIPE_TO_CAPSULE` | `ta.gdc` → `ti.gdd` (750/550, delay 20/80); `ti.gds` là bảng chết |
| Vuốt ngang thoát app ("break launch") | Launcher | `SwipeToClientHomeAnimCreator` nhánh riêng | `SWIPE_BREAK_LAUNCH` | `ti.gdp` (400/400, **không** hiệu chỉnh stiffness) |

Chuỗi khởi tạo (đọc từ `QuickstepTransitionManager`, dòng 316–337): interceptor `LightAnimInterceptor` (priority 30) → creator `SwipeToClientHomeAnimCreator` → `SwipeToHomeAnimCreator` → `AppCloseAnimatorCreator`.

## 2. `LightAnimInterceptor` — bị tắt trên máy này

```java
if (ui.gdc.gda() && request.getType().gdc())   // gdc() = LAUNCH_FROM_HOME/INTEGRATION/PRE_START3_LAUNCH
    extras.putBoolean("force_light_anim", true);
```

`ui.gdc.gda() == false` (mục 2 của file 02) ⇒ interceptor **không** ép light animation. Nó cũng chỉ áp cho **mở app**, không áp cho đóng app.

## 3. Sửa lại kết luận cũ: "spring chồng lên 183 ms linear"

Đã truy đúng nguồn các con số:

| File resource | `duration` | Interpolator | Ghi chú |
|---|---|---|---|
| `oplus_close_slide_exit_low.xml` | **183** (translate) | `@android:interpolator/linear` | alpha 105 ms, `startOffset=78` |
| `oplus_close_slide_enter_low.xml` | **162** | `oplus_close_slide_enter_translate_interpolator_low` | alpha 162 ms |
| `oplus_open_slide_enter_low.xml` | **283** | `oplus_open_slide_enter_translate_interpolator_low` | alpha 100 ms |
| `oplus_open_slide_exit_low.xml` | **283** | `oplus_open_slide_exit_translate_interpolator_low` | alpha 283 ms |
| `oplus_close_slide_enter.xml` (thường) | 350 | … | bản không `_low` |
| `oplus_close_slide_exit.xml` (thường) | 350 | … | bản không `_low` |

Ai dùng các resource này:

- `OplusAnimationUtils.getPlatformAnimation(context, resId)` đổi sang biến thể `_low` khi `platformLevel == 1` **hoặc** có feature `oplus.software.windowanimaiton.low.end.config`.
- Trên RMX3943: feature low-end **không có**, nhưng `ro.oplus.lightos=true` ⇒ `getPlatformAnimationLevel()` = **1** ⇒ **có** đổi sang `_low`.
- **Nhưng** caller duy nhất trong `oplus-framework.jar` là `com.oplus.resolver.OplusResolverPinnedUtil` (transition của Resolver/Share sheet), không liên quan Home/Recents.

⇒ Kết luận: **183 ms linear là animation của Resolver pinned, không phải của đóng app / về Home.** Không có "183 ms linear" nào nằm dưới spring của Launcher. Kết luận C4 cũ (F-3.5-03) bị **bác bỏ** ở phần gán surface.

## 4. `MOVE_EASE` — có thật, nhưng không phải 250 ms

```java
// com.coui.appcompat.animation.gde = COUIMoveEaseInterpolator
public gde() { super(0.3f, 0.0f, 0.1f, 1.0f); }   // cubic-bezier
```

Dùng trong `RecentsLightAnimUtil.INTERPOLATOR_MOVE_EASE`, chọn khi `ui.gdc.gdg()` (mức 3/4) và không phải tablet — trong `com/android/quickstep/v.java` cho animation chuyển trang Recents. Thời lượng tại đó: `340 ms` (khi `!CommonSettingsValueProxy.gdc()`), `550 ms` (light OS tablet), `650 ms`, `700 ms` (khi `gdc() && !z12`). **Không tìm thấy 250 ms** gắn với MOVE_EASE trong Launcher.

## 5. Ranh giới chưa phân tích (bounded)

- `services.jar` (44 MB) — `TransitionAnimationExtImpl` của system_server: chưa decompile; **không** chứa chuỗi `windowanimaiton`/`oplus_close_slide` (đã kiểm bằng quét nhị phân dex).
- `SystemUI.apk` (112 MB) — chưa decompile; có thể gọi `OplusAnimationUtils.getPlatformAnimation` qua reflection.
- WM Shell (`services.jar`) — animation remote của cửa sổ app khi vào Recents.

Ba mục này là phần **còn thiếu** để khép kín câu hỏi "ai vẽ cửa sổ app trong lúc vuốt".
