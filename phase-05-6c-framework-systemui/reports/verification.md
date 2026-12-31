# Kiểm chứng và độ phủ (05.6C, lượt này)

## 1. Đã kiểm bằng gì

| Kiểm tra | Công cụ | Kết quả |
|---|---|---|
| Lớp nào **định nghĩa** ở dex nào | `scripts/dex_classes.py` (đọc `class_defs`) | 5 archive × 9–4 dex |
| Nội dung quyết định | smali (baksmali 3.0.10) | `Transitions`, `RecentsTransitionHandler`, `AdaptiveSmoothShellAnimManager`, `SpringSlideAnimationController`, `OplusAnimationController`, `OplusShellLightOSTransition` |
| Resource animation | apktool 3.0.3 decode `SystemUI.apk` | `res/anim/oplus_*_slide_*.xml` |
| Framework extension | jadx 1.5.7 (từ 05.6B) | `OplusSmoothRoundedManager`, `TransitionAnimationExtImpl` (định vị) |
| Parser package | jadx (oplus-services) | `OplusAppConfigManager` |

## 2. Hash artifact dùng trong lượt này

| Artifact | SHA-256 |
|---|---|
| `SystemUI.apk` | `c4a87e3906d536d3c4eff8b7cef5e98d77d27e7bc736c84a40786b138871261d` |
| `classes3.dex` | `83479b342eef58ad143774eafa3501d56770972c29b777d5c03a5872946a8db1` |
| `classes2.dex` | `a49820fcbda9691c4bca6fceac8ab9f6ef5a3c3fefcb5d2601acbb7c7cde8f9b` |
| `classes4.dex` / `classes9.dex` | chưa băm riêng (dùng trực tiếp từ APK) |

## 3. Độ phủ / khoảng trống

| Hạng mục | Trạng thái |
|---|---|
| `services.jar` (system_server, WM core) | **chưa decompile** — mọi kết luận "ai tạo TransitionInfo" là suy luận từ phía Shell |
| `framework.jar` | chỉ quét chuỗi, chưa decompile |
| `TransitionAnimationExtImpl` | đã **định vị** (oplus-framework classes.dex), chưa đọc |
| `InternalPopupWindowExtImpl` | đã định vị, chưa đọc |
| `ActivityRecordExtImpl` | đã định vị (oplus-services classes3), chưa đọc |
| Blur/native | **ngoài phạm vi** (để 05.6D) |
| Runtime (log/adb) | **không dùng** theo chỉ đạo |

## 4. Điều không được làm và đã không làm

- Không ADB, không sửa firmware, không hook, không chạy binary.
- Không push Git.
- Không kết luận "jank nhìn thấy" chỉ từ reachability tĩnh.
