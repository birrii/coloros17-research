# U5 — Finish và huỷ

Trạng thái: **STATICALLY_VERIFIED** cho hành vi mặc định; phần merge/cancel chỉ một phần.

## 1. `setFinishTransactionSupplier` — không có caller

| Kiểm tra | Kết quả |
|---|---|
| Số file chứa chuỗi trong **9 DEX SystemUI** | **1** — chỉ `RecentsTransitionHandler.smali` (định nghĩa + setter) |
| Caller của setter | **không có** |
| Nơi đọc | `RecentsTransitionHandler$RecentsController` dòng 1090/1098 qua `-$$Nest$fgetmFinishTransactionSupplier` |

## 2. Hành vi mặc định (đã đọc bytecode)

```java
// RecentsController
Supplier<Transaction> s = handler.mFinishTransactionSupplier;   // luôn null
Transaction finishT;
if (s != null) finishT = s.get();
else           finishT = new SurfaceControl.Transaction();       // :cond_26
```

⇒ Trên build này **Shell luôn tự cấp transaction finish mới**. Supplier là **dead code tuỳ chọn**, không phải đường bắt buộc. Đây là câu trả lời cho "what default behaviour exists when no supplier is provided".

## 3. Các route finish

### Route A — finish bình thường
```
Shell.Transitions.onTransitionReadyInner(token, info, startT, finishT)
  -> RecentsTransitionHandler.startAnimation(token, info, startT, finishT, cb)
     -> RecentsController.start()
        ... áp startT, chạy animation ...
        -> finishCallback.onTransitionFinished(wct, finishT)      [bắt buộc]
```

### Route B — synthetic transition (huỷ sớm)
```
RecentsController
  -> finishSyntheticTransition(IResultReceiver, String): boolean
     nếu true  -> nhảy thẳng tới kết thúc (goto_512), bỏ qua finishT thường
     nếu false -> dùng finishT như Route A
```

### Route C — cancel kèm snapshot
```
sendCancelWithSnapshots()  -> getSnapshotsForPausingTasks() -> takeTaskSnapshot()
   -> IRecentsAnimationRunner.onAnimationCanceled(int[], TaskSnapshot[])
   -> Launcher vẽ snapshot cho task bị pause
```

## 4. Bảo đảm thứ tự

| Điều | Bảo đảm? |
|---|---|
| `startAnimation` được gọi trước `onTransitionFinished` | **Có** (cùng một callback chain) |
| Launcher ghi leash trước khi Shell áp startT | **Không** — hai bên qua Binder, không có ràng buộc tĩnh |
| `finishSyntheticTransition` chặn finishT | **Có** — nhánh `if-eqz v4, :cond_10` |
| Chống hoàn tất trùng | **chưa xác minh** (chưa đọc cờ guard) |

## 5. Sơ đồ

```
Launcher            system_server (WM)          SystemUI (Shell)
   |                      |                          |
   |-- startRecents ----->|-- TransitionInfo ------->| startAnimation(startT, finishT, cb)
   |                      |                          |   startT.apply()
   |<-- targets ----------|                          |   animation...
   |  ghi leash (m0/ea)   |                          |
   |-- finishCallback --->|------------------------->|   cb.onTransitionFinished(wct, finishT)
   |                      |                          |   finishT = new Transaction()  (supplier null)
```

## 6. Còn thiếu

1. Cờ chống hoàn tất trùng trong `RecentsController` (chưa đọc).
2. Hành vi khi Binder chết (`RemoteException` trong `onTransitionFinished`).
3. Nhánh task biến mất giữa animation.
