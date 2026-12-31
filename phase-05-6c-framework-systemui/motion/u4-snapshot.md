# U4 — Live surface và snapshot

Trạng thái: **PARTIALLY_UNDERSTOOD** (route cancel đã rõ; route liên tục mới chỉ chứng minh *không* chụp snapshot ở Shell).

## 1. Chuỗi lấy snapshot (đã xác minh)

`RecentsTransitionHandler$RecentsController` (classes3):

```java
// trường
private Pair<int[], TaskSnapshot[]> mPendingPauseSnapshotsForCancel;

// getSnapshotsForPausingTasks()
TaskSnapshotManager.getInstance().takeTaskSnapshot(taskId, z);   // dòng 2557-2567

// khi huỷ
sendCancelWithSnapshots()  // dòng 3144
   -> sendCancel(int[] taskIds, TaskSnapshot[] snapshots)
```

Giao diện Binder nhận snapshot:

```java
// IRecentsAnimationRunner
void onAnimationCanceled(int[] taskIds, TaskSnapshot[] snapshots);
```

## 2. Diễn giải

| Câu hỏi | Trả lời (tĩnh) |
|---|---|
| Shell có chụp snapshot cho route vuốt thường? | **Không thấy**. `RecentsTransitionHandler` không tham chiếu snapshot ngoài nhánh pause/cancel |
| Snapshot dùng để làm gì? | Cho **task bị pause** khi huỷ animation, gửi qua `onAnimationCanceled` |
| Nội dung hiển thị trong route liên tục? | **Surface sống** (leash được giữ, không reparent) — nhưng đây là suy ra từ việc *không* có snapshot, không phải bằng chứng trực tiếp |
| Có lớp nào chuyển live → snapshot giữa gesture? | Chưa tìm thấy trong Shell |
| Có policy bỏ qua snapshot? | Có: `shouldSkipLiveSwipePipSnapshot(...)` (dòng 2044), log `PipSnapshotPolicy: swipe request, taskId=` |

## 3. Phân biệt "lấy" và "hiển thị"

- **Lấy**: `TaskSnapshotManager.takeTaskSnapshot(taskId, z)` — xảy ra trong `getSnapshotsForPausingTasks()`.
- **Hiển thị**: chỉ xảy ra khi Launcher vẽ `TaskView` từ `TaskSnapshot` — **chưa kiểm chứng** trong phiên này.
- Giữa hai bước này có thể không bao giờ xảy ra nếu route là liên tục.

## 4. Các trường hợp chưa xác định

| Trường hợp | Trạng thái |
|---|---|
| Overview đã hoàn tất | chưa điều tra |
| Gesture bị huỷ | **đã rõ**: snapshot cho task pause, gửi qua `onAnimationCanceled` |
| Chọn lại task | chưa điều tra |
| Snapshot đến muộn | chưa điều tra |
| Thiếu snapshot | chưa điều tra (nhánh null chưa đọc) |

## 5. Quan sát tối thiểu để phân biệt

Trong lúc vuốt, log `ShellRecents` + `dumpsys activity recents`: nếu **không** có dòng `takeTaskSnapshot` và không có `TaskSnapshot` mới cho task đang vuốt ⇒ route giữ live. Nếu có ⇒ có chuyển đổi. **Chưa thực hiện** (bị cấm trong phase này).
