# P0 — Ai vẽ cửa sổ app khi vuốt vào Recents (bản đang dựng)

Trạng thái: **một phần**. Đã xác định container và các lớp điều phối; **chưa** nối đủ hai đầu (cử chỉ Launcher ↔ transaction cuối) nên chưa có timeline đầy đủ.

## 1. Ba vai trò phải tách bạch

| Vai trò | Định nghĩa | Ứng viên đã thấy |
|---|---|---|
| **Producer** | process tạo buffer hình ảnh của app | app tự vẽ; snapshot do system chụp |
| **Geometry driver** | bên tính scale/translate/alpha/crop/radius | `AdaptiveSmoothShellAnimManager` (Shell) hoặc `CustomRectFSpringAnim` (Launcher) tuỳ route |
| **Committer** | bên gọi `apply()` trên `SurfaceControl.Transaction` | cùng bên với driver ở route cục bộ; Shell ở route hệ thống |

Không được suy ra "committer" từ chỗ *định nghĩa* lớp: cùng một lớp có thể được nạp trong SystemUI nhưng gọi từ tiến trình khác qua Binder.

## 2. Bằng chứng vị trí (đã kiểm bằng `class_defs`, không phải tham chiếu)

| Lớp | Archive / dex | Bằng chứng |
|---|---|---|
| `com/android/wm/shell/transition/Transitions` | SystemUI.apk / classes3.dex | `class_defs`; smali 9.311 dòng |
| `Transitions$TransitionPlayerImpl` | SystemUI.apk / classes3.dex | Binder player của Shell |
| `com/android/wm/shell/transition/DefaultTransitionHandler` | SystemUI.apk / classes3.dex | được `Transitions.<init>` khởi tạo (dòng 771–795) |
| `com/android/wm/shell/recents/RecentsTransitionHandler` | SystemUI.apk / classes3.dex | field `Transitions.mRecentsHandler` |
| `com/android/wm/shell/ShellTaskOrganizer` | SystemUI.apk / classes2.dex | `class_defs` |
| `com/android/wm/shell/transition/AdaptiveSmoothShellAnimManager` | SystemUI.apk / classes3.dex | `class_defs`; 6.310 dòng smali; **lớp OEM** |

`services.jar` **không** định nghĩa lớp `com/android/wm/shell/transition/*`. Kết luận: **không có APK WM Shell riêng**; Shell được nhúng trong SystemUI system_ext.

## 3. Cơ chế Shell nhìn thấy được

`Transitions.onTransitionReadyInner(IBinder, TransitionInfo, SurfaceControl$Transaction, SurfaceControl$Transaction)` nhận **hai** transaction (start và finish) — đúng mô hình Shell: system_server chuẩn bị, Shell áp dụng, rồi trả finish transaction.

`AdaptiveSmoothShellAnimManager` (OEM) thao tác trên leash:

```java
SurfaceControl adjustLeashAtRecentStart(TransitionInfo$Change, SurfaceControl$Transaction, ArrayMap)
void adjustDefaultTransitionStartState(int, Animation, Change, TransitionInfo, Transaction)
void applyDefaultContinueTransformation(Transaction, SurfaceControl, ValueAnimator, Animation, Bundle)
void addBackgroundColorOnTask(TransitionInfo, Transaction, Transaction)
void adjustWsnHierarchyLayer(TransitionInfo, Transaction)
void adjustZBoostForLayer(TransitionInfo, Transaction)
Transaction adjustFinishTransactionForPredictive(IBinder, int, Transaction)
```

Phụ thuộc: `com/oplus/transition/OplusAnimationController`, `OplusShellLightOSTransition`, `OplusRotationAnimationController`; animation xoay `ScreenRotationSpringAnimation`, `AppSelfRotationAnimation`.

Tên `adjustLeashAtRecentStart` là **ứng viên trực tiếp** cho bước "điều chỉnh leash khi bắt đầu Recents". Chưa chứng minh nó được gọi trên route vuốt của RMX3943 — cần đọc call site.

## 4. Sơ đồ hai route (khung, có đánh dấu chưa chứng minh)

```
Vuốt lên (Launcher, tiến trình com.android.launcher)
   │  TouchInteractionService: quyết định Home | Overview | trả app
   ├──(A) Home ──► SwipeToHomeAnimCreator / SwipeToClientHomeAnimCreator
   │               └─ CustomRectFSpringAnim (7 kênh) ──► transaction cục bộ ──► SF
   │                  [ĐÃ CHỨNG MINH ở 05.6B: AnimationType SWIPE_TO_HOME]
   │
   └──(B) Overview ──► ? (chưa chứng minh) ──► Shell transition (SystemUI)
                       Transitions.onTransitionReadyInner
                         ├─ mRecentsHandler (RecentsTransitionHandler)
                         └─ mDefaultTransitionHandler (DefaultTransitionHandler)
                              └─ AdaptiveSmoothShellAnimManager.adjustLeashAtRecentStart(...)
                                 [CHƯA CHỨNG MINH: ai gọi, thứ tự, transaction nào]
```

## 5. Cạnh chưa chứng minh (phải giải trước khi kết luận)

| # | Câu hỏi | Cách giải |
|---|---|---|
| U1 | Ai gọi `adjustLeashAtRecentStart`? | grep call site trong `smali/sysui3` |
| U2 | Route vuốt Recents dùng handler nào (Recents vs Default vs Mixed)? | đọc `Transitions.dispatchTransition` + điều kiện `mRecentsHandler` |
| U3 | Launcher có ghi transaction cho leash app trong lúc vuốt không? | grep `RemoteAnimationTargets` + `apply()` trong Launcher |
| U4 | Snapshot/thumbnail xuất hiện khi nào? | `RecentsTransitionHandler` + `RecentTasksController` |
| U5 | Finish callback ai giữ? | `mFinishTransactionSupplier`, `IRemoteTransitionFinishedCallback` |

## 6. Ghi chú phương pháp

- Mọi kết luận "lớp X nằm ở đâu" dựa trên **class_defs** của dex (script `dex_classes.py`), không dựa trên việc chuỗi tên xuất hiện trong dex (chuỗi xuất hiện cả khi chỉ tham chiếu).
- Chưa chạy thiết bị, chưa đặt hook, chưa sửa file gốc.

## 7. Chuỗi đã nối được (bước tiến mới)

**Call site của `adjustLeashAtRecentStart` đã tìm ra:**

```
RecentsTransitionHandler$RecentsController.start(TransitionInfo, Transaction, Transaction, TransitionFinishCallback)
  └─ với mỗi leaf task:
       TransitionUtil.newTarget(change, mode, info, t, leashMap) -> RemoteAnimationTarget
       t.setAlpha(leash, 1.0f)
       nếu AdaptiveSmoothShellAnimManager.getInstance().isRemoteToRecentContinuous():
            leash = adjustLeashAtRecentStart(change, t, mLeashMap)
            TransitionLog.always("recents continuous, don't reparent leash")
            newTarget(change, mode, leash, false)      // không reparent
```

Nghĩa là: khi chế độ "continuous" bật, **Shell giữ nguyên leash** của cửa sổ app thay vì reparent — đây chính là cơ chế nối liền cú vuốt của Launcher với Recents của Shell.

**Vị trí các lớp OEM transition (kiểm bằng class_defs):**

| Dex | Lớp |
|---|---|
| SystemUI `classes4.dex` | `com/oplus/transition/ShellContinuousTransitionController`, `OplusShellLightOSTransition`, `OplusAnimationController`, `OplusRotationAnimationController`, `OplusCompatModeAnimationController`, `FlexibleSubDisplayTransition`, `FlexibleTransitionUtils`, `OplusTransitionReflectionHelper` |
| SystemUI `classes9.dex` | **`com/oplus/transition/SpringSlideAnimationController`** (kèm `SpringSlideAnimationController$SpringSlideAnim`), `ShellContinuousTransitionUtils`, `OplusShellDynamicLogConfig` |
| SystemUI `classes3.dex` | `AdaptiveSmoothShellAnimManager` (ủy thác sang `ShellContinuousTransitionController`) |

`AdaptiveSmoothShellAnimManager.isRemoteToRecentContinuous()` chỉ là wrapper gọi `ShellContinuousTransitionController.isRemoteToRecentContinuous()`.

## 8. Ảnh hưởng tới 05.6B

`SpringSlideAnimationController` nằm ở **Shell (SystemUI)**, không phải Launcher. Vì vậy mọi kết luận 05.6B về spring 7 kênh chỉ phủ **route Home trong tiến trình Launcher**. Route Recents có thể dùng một bộ spring khác ở Shell — cần đọc `SpringSlideAnimationController` (classes9.dex) trước khi hợp nhất đặc tả.

## 9. Việc kế tiếp (đúng thứ tự)

1. Đọc `SpringSlideAnimationController` (classes9.dex) — tham số, kênh, ai gọi.
2. Đọc `ShellContinuousTransitionController.isRemoteToRecentContinuous()` — điều kiện bật continuous.
3. Xác định Launcher có ghi transaction trong lúc vuốt (U3) để biết vùng nào Shell ghi.
4. Snapshot/thumbnail (U4) và finish callback (U5).
