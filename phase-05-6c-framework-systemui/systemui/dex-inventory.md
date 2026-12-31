# Kiểm kê DEX — SystemUI và Launcher

Sinh từ `systemui/dex-inventory.csv` (script: `dex_inventory.py`, chạy ngoài repo).

## SystemUI.apk — 9 container

| DEX | SHA-256 (16) | Byte | Lớp (.smali) | Method | Log lỗi |
|---|---|---|---|---|---|
| classes.dex | `ac16fa4982bb9656` | 7,874,316 | 8,350 | 47,832 | 0 B |
| classes2.dex | `a49820fcbda9691c` | 8,223,268 | 9,439 | 47,809 | 0 B |
| classes3.dex | `83479b342eef58ad` | 10,180,596 | 6,733 | 47,834 | 0 B |
| classes4.dex | `b12a95e2eb0f1d25` | 9,198,004 | 8,517 | 47,839 | 0 B |
| classes5.dex | `1e8ea3fadb07a3a4` | 1,056,732 | 1,018 | 7,682 | 0 B |
| classes6.dex | `a2dc179c4ebdbd2f` | 9,052,640 | 11,145 | 52,898 | 0 B |
| classes7.dex | `e61f1dd88d6ac813` | 10,486,996 | 14,906 | 48,322 | 0 B |
| classes8.dex | `4a18c099a1fc9350` | 7,554,716 | 7,805 | 51,260 | 0 B |
| classes9.dex | `0c6365472be3f2b9` | 4,166,752 | 5,207 | 19,685 | 0 B |
| **Tổng** | | | **73,120** | **371,161** | |

## OplusLauncher.apk

| DEX | SHA-256 (16) | Byte |
|---|---|---|
| classes.dex | `2ed4d14f77eb1ad2` | 12,136,612 |
| classes2.dex | `cb2760f5ea2f560a` | 9,515,188 |
| classes3.dex | `6783605bf0d2e252` | 9,121,516 |
| classes4.dex | `7de4e0859ead403d` | 7,203,044 |
| classes5.dex | `649bf18a9a70ce97` | 6,923,764 |
| classes6.dex | `969c91e8cc181e6b` | 2,245,484 |

## Giới hạn coverage

- Launcher chỉ đọc qua jadx 1.5.7 (05.6B), **không** có smali đầy đủ ⇒ không đếm được method.
- `TaskViewSimulator` **không tồn tại** trong 9 DEX SystemUI (0 file) ⇒ nó là lớp phía Launcher.
- `setFinishTransactionSupplier` xuất hiện **1 file** trên toàn bộ 9 DEX (chính định nghĩa) ⇒ không có caller.
- Plugin SystemUI (com.android.systemui.plugins) chưa kiểm kê riêng.

## Chỉ số tham chiếu chéo

| Ký hiệu | Số file | Ghi chú |
|---|---|---|
| ScrimUtil | 167 | cổng tier dùng rộng khắp |
| BlurConfig | 169 | cấu hình blur phổ biến |
| ViewBlurProxy | 123 | điểm vào blur của Java |
| RecentTasksController | 74 | U4 |
| SepQSTileResInteractor | 73 | nền tile QS |
| IS_LIGHTOS | 6 | chỉ trong com/oplus/transition |
| OplusAnimationController | 6 | C3 |
| getRoundedCornersIfNeed | 3 | DTH -> AdaptiveSmooth -> OplusAnimationController |
| ro.oplus.display.disable.volume_blur | 1 | chỉ là hằng số, không có reader |
