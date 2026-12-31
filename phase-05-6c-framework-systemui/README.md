# Phase 05.6C — Framework, SystemUI và quyền sở hữu transition

Trạng thái: **đang thực hiện** (P0 mới mở) · ngày 2026-12-30.

## Phát hiện cấu trúc quan trọng nhất (đã kiểm chứng)

**Không có APK WM Shell riêng.** Toàn bộ WM Shell transition nằm trong `SystemUI.apk` (system_ext):

| Lớp | Dex định nghĩa | Ghi chú |
|---|---|---|
| `com/android/wm/shell/ShellTaskOrganizer` | `classes2.dex` | 9.439 lớp trong dex này |
| `com/android/wm/shell/transition/Transitions` | `classes3.dex` | 9.311 dòng smali |
| `com/android/wm/shell/transition/Transitions$TransitionPlayerImpl` | `classes3.dex` | Binder player |
| `com/android/wm/shell/transition/DefaultTransitionHandler` | `classes3.dex` | handler mặc định |
| `com/android/wm/shell/recents/RecentsTransitionHandler` | `classes3.dex` | handler Recents |
| `com/android/wm/shell/transition/AdaptiveSmoothShellAnimManager` | `classes3.dex` | **lớp OEM** (6.310 dòng smali) |

`services.jar` **không** định nghĩa lớp `com/android/wm/shell/transition/*` nào (chỉ tham chiếu ở `classes4.dex`).

## Điểm vào OEM đáng chú ý

`AdaptiveSmoothShellAnimManager` có các phương thức thao tác leash/transaction:

- `adjustLeashAtRecentStart(TransitionInfo$Change, SurfaceControl$Transaction, ArrayMap) : SurfaceControl`
- `adjustDefaultTransitionStartState(int, Animation, Change, TransitionInfo, Transaction)`
- `applyDefaultContinueTransformation(Transaction, SurfaceControl, ValueAnimator, Animation, Bundle)`
- `addBackgroundColorOnTask(TransitionInfo, Transaction, Transaction)`
- `adjustWsnHierarchyLayer`, `adjustZBoostForLayer`, `adjustFinishTransactionForPredictive`
- Animation xoay: `ScreenRotationSpringAnimation`, `AppSelfRotationAnimation`
- Phụ thuộc: `com/oplus/transition/OplusAnimationController`, `OplusShellLightOSTransition`, `OplusRotationAnimationController`

Đây là ứng viên số 1 cho "ai biến đổi hình học cửa sổ app trong lúc vào Recents" — **chưa** chứng minh được nó chạy trên route nào.

## Ghi chú về chỉ đạo Git

File chỉ đạo 05.6C §1 ghi "No Git staging, commit, push…". Chủ sở hữu lại yêu cầu trong chat: "commit định kỳ (không batch to)". Báo cáo này **theo chỉ đạo chat**: commit nhỏ, định kỳ, chỉ tài liệu (không dump/nhị phân). Nếu muốn giữ đúng §1, hãy nói để mình dừng commit.

## Trạng thái các track

| Track | Trạng thái |
|---|---|
| P0 — container map | **xong** |
| P0 — Shell spring/continuous | **xong** (`motion/shell-spring-and-continuous.md`) |
| P0 — kiến trúc Shell 28 lớp | **xong** (`motion/shell-architecture.md`) |
| P0 — route matrix | **xong** (`motion/route-matrix.csv`) |
| P1 — spring channels + P | **xong** (`motion/spring-channels.csv`) |
| P1 — app_v2 policy | **xong** (`policy/app-v2.md`) |
| C4 corrections | **xong** (`reports/corrections.md`) |
| C3 geometry | **một phần** (`geometry/C3.md`): smooth-corner tắt ở mức 3; radius chưa đóng |
| SystemUI material | chưa |
| U3/U4/U5 | **thu hẹp** (xem `reports/phase-05-6d-handoff.md`) |
| Handoff 05.6D | **xong** (`reports/phase-05-6d-handoff.md`) |

## 05.6C Part 2 — SystemUI material, Recents, hình học

Thư mục: `phase-05-6c-framework-systemui/`

| Tài liệu | Nội dung |
|---|---|
| `systemui/orphan-transparency.md` | hợp đồng no-orphan-transparency áp lên RMX3943; bảng tier `ScrimUtil`; chuỗi `setCurrentMaterialColor(0)` |
| `systemui/material-matrix.csv` | 8 bề mặt × 4 mức, mỗi dòng ghi requested/supported/initialized/observed |
| `motion/u3-u4-u5.md` | U3 đóng (Launcher `LeashManager`), U4 chưa giải, U5 một phần + sơ đồ tuần tự |
| `geometry/C3.md` mục 8 | nhánh bán kính 0 của `getRoundedCornersIfNeed` dưới `IS_LIGHTOS` |
| `evidence.jsonl` | EV-016 … EV-025 (10 claim mới) |

Kết luận ngắn: mất nền ở mức 1–2 là **`setCurrentMaterialColor(0)`** (không phải blur hỏng), cộng với việc máy tắt gauss blur ở mức feature.

## Quy trình bảo trì tri thức (BẮT BUỘC cho mọi phase sau)

Nguồn sự thật: `BLURNIE-KNOWLEDGE-INDEX.json` (184 mục, ID ổn định).
Bản người đọc: `BLURNIE-KNOWLEDGE-CHECKLIST.md` (sinh tự động).
Công cụ: `python3 tools/blurnie_knowledge.py generate|validate`.

Mỗi phase phải:
1. Đọc checklist trước khi bắt đầu.
2. Xác định các ID bị ảnh hưởng.
3. Rà bằng chứng tương ứng.
4. Cập nhật mục đã có.
5. Thêm mục mới (ID mới, không tái sử dụng).
6. Ghi lại kết luận bị sửa/phản bác (đánh dấu `CONTRADICTED` hoặc `RETIRED`, không xoá ID).
7. Cập nhật `dependencies`.
8. Chạy `generate` để làm mới dashboard.
9. Chạy `validate` (trùng ID, đủ ID bắt buộc, phụ thuộc phân giải, Markdown/JSON đồng bộ).
10. Đưa "knowledge delta" vào báo cáo cuối phase.

Không phase nào được âm thầm vô hiệu hoá kết luận đã ghi.
