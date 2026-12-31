# U3 — Ai ghi transform của leash theo từng frame (MỞ LẠI)

> Kết luận cũ "U3 đã đóng" là **quá rộng**. Bằng chứng cũ chỉ chứng minh Launcher sở hữu transaction trong **một số route**, không chứng minh mọi writer per-frame. Trạng thái mới: **PARTIALLY_UNDERSTOOD**.

Corpus: 9 DEX SystemUI (đã baksmali) + jadx Launcher (05.6B).

## 1. Phân loại 12 lớp Quickstep ghi transaction

| Lớp | tx | leash | target | Phân loại | Lý do cụ thể |
|---|---|---|---|---|---|
| `ea.java` | 5 | 7 | 13 | **LIÊN QUAN — bọc target** | `setAlpha(target.leash, 1.0f)` (dòng 428); giữ `RemoteAnimationTarget[]`; kế thừa `na.gdb` |
| `m0.java` (BackAnimContinuation) | 2 | 14 | 0 | **LIÊN QUAN — ghi leash** | `reparent(taskLeash, transLeash)` + `setAlpha` + `show`, rồi `IRemoteTransition.startAnimation` |
| `lb.java` | 2 | 4 | 0 | **LIÊN QUAN — quan sát kết thúc** | chứa `PendingAnimation`/`RecentsView`/`StateManager`/`TaskView` với `onAnimationStart/End`; không tự ghi transform |
| `p1.java` | 1 | 2 | 0 | **LOẠI TRỪ — lambda tổng hợp** | `public final synthetic class p1 implements Runnable` với `Object`+`int` ⇒ không phải writer thật |
| `g3.java` | 1 | 0 | 2 | **LOẠI TRỪ** | chỉ đọc target, không ghi leash |
| `LauncherBackAnimationController` | 1 | 4 | 4 | **LOẠI TRỪ khỏi Recents** | thuộc route Predictive Back |
| `nb`, `v`, `e3`, `e1`, `RecentsActivity`, `util/gdb` | 1–5 | 0 | 0 | **CHƯA ĐỊNH DANH** | không có chuỗi "leash"/"RemoteAnimationTarget"; cần kiểm data flow trước khi loại |

Sửa so với báo cáo trước: `p1` bị xếp nhầm là "chưa định danh" — nó là **lambda tổng hợp**; `lb` bị xếp nhầm là "writer" — nó là **observer**.

## 2. Tách năm việc (theo yêu cầu)

| Việc | Nơi thực hiện (đã xác minh) |
|---|---|
| Tính transform | **chưa xác định** cho route vuốt thường (`TaskViewSimulator` không có trong 9 DEX SystemUI ⇒ phía Launcher, chưa đọc trong phiên này) |
| Ghi vào transaction | `m0` (reparent/alpha/show) và `ea` (alpha) |
| Nộp transaction | `IRemoteTransition.startAnimation(token, info, tx, null)` từ `m0`; Shell nhận qua Binder |
| Áp/merge | Shell: `Transitions.onTransitionReadyInner(...)`; Launcher: `SurfaceControl.Transaction.apply()` |
| Chủ sở hữu surface | Shell cấp transition leash; Launcher giữ ánh xạ `taskId→taskLeash→transitionLeash` trong `LeashManager` |

## 3. Bảng theo route

| Route | Writer per-frame đã xác minh | Còn thiếu |
|---|---|---|
| Vuốt thường → Recents | **chưa xác minh** (chỉ biết Shell giữ leash, không reparent) | `TaskViewSimulator`/`TransformParams` phía Launcher |
| BackAnimContinuation | `m0` (Launcher) | thứ tự so với Shell start transaction |
| Predictive Back | `LauncherBackAnimationController` | không thuộc Recents |
| Swipe Home | chưa điều tra | — |
| Relaunch tức thời | chưa điều tra | — |
| Cancel | chưa điều tra | — |

## 4. Vì sao không thể "đóng" U3 bằng suy luận

Giữ leash mà **không** reparent không nói ai ghi transform sau đó. Shell chỉ cấp leash + áp start/finish transaction; phần biến đổi từng frame có thể do Launcher (TaskViewSimulator) hoặc do app tự vẽ. Không có bằng chứng bytecode nào trong SystemUI ghi `setMatrix` lên task leash trong route vuốt thường.

## 5. Việc còn thiếu (nhỏ nhất)

1. Đọc `TaskViewSimulator`/`TransformParams` trong jadx Launcher (đã có sẵn corpus 05.6B).
2. Đọc `nb`, `v`, `e3`, `e1`, `util/gdb` để loại trừ dứt điểm.
3. Đọc `AdaptiveSmoothShellAnimManager` phần áp animation để biết ai ghi `setMatrix`.
