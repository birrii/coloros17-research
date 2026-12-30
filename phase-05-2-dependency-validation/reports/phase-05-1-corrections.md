# Các hiệu chỉnh đối với Phase 05.1 — Phase 05.2

> **Mục đích:** Ghi nhận trung thực mọi sai sót số học, lỗi gộp bằng chứng, khẳng định quá mức hoặc mâu thuẫn nội bộ của Phase 05.1 được phát hiện trong quá trình kiểm định độc lập Phase 05.2. Giữ nguyên lịch sử Phase 05.1 (không sửa đổi file cũ).

---

## 1. Bảng tổng hợp hiệu chỉnh chính

| # | Mục / Khẳng định ở Phase 05.1 | Phát hiện thực tế tại Phase 05.2 | Loại lỗi | Nguồn kiểm định |
|---|---|---|---|---|
| **1** | Báo **`69`** định danh bắt buộc duy nhất (Groups A–F) | Khối seed §6 có `80` dòng bullet → trừ `2` trùng chéo nhóm (`ro.oplus.animationlevel` A/B, `ro.oplus.gaussianlevel` A/C) = `78` chuỗi phân biệt → trừ `6` literal phân loại (`light_base`, `light_low`, `full`, `GDPR_realme-Light`, `export_realme-Light`, `domestic_OPPO`) = **`72`** ứng viên cấu hình. `lightos.db` có đủ **`72`** (`A:8, B:6, C:20, D:15, E:15, F:8`), **0 seed bị rơi**. Con số `69` là **lỗi cộng tay** (`27+29+2+4+2+8 = 72`). | Sai số học tổng hợp | `inputs/baseline-reconciliation.md` (#31) |
| **2** | Báo **`21`** ô `UNKNOWN` trong bảng sự thật animation | Đếm trực tiếp `animation/truth-table.md` (`43×8 = 344` ô) có **`23`** ô chứa token `UNKNOWN` (`21` ô thuần + `2` ô ghi chú cục bộ bị bỏ sót: `TT-14__missing_empty_invalid` và `TT-15__2`). | Đếm thiếu | `animation/unknown-cell-review.md` (#29) |
| **3** | `TT-14__missing_empty_invalid` ghi `b()=false` kèm ghi chú `UNKNOWN if -1 <= 2 triggers b()` | Tự mâu thuẫn nội bộ giữa giá trị boolean khẳng định và ghi chú không chắc chắn → gán **`CONTRADICTED`**. | Mâu thuẫn nội bộ | `animation/truth-table-delta.csv` (#29) |
| **4** | **`34`** ô đã điền giá trị trong `truth-table.md` | Bị hạ xuống **`NARROWED`** vì độ chắc chắn chưa đủ khi bỏ qua biến phụ thuộc (`TT-01` state `0`, `TT-06` theme/superSave, `TT-12`/`TT-31` `default_smooth_weight` & `upgrade_anim_level`, `TT-20` `!gdg()`, `TT-35` `persist.wm.debug.spring_slide_anim`, `TT-42` `sDebugViewCache`). | Khẳng định quá mức | `animation/truth-table-delta.csv` (#29) |
| **5** | **`C2`** (`E-0084`) | Ghi nhầm điều kiện `<= 2` và dẫn `ui.gdg::gda` — thực tế **`C2` chỉ xảy ra tại `anim_level == 1`** qua **`ui.gdg::gdi`** → **`NARROWED`**. | Sai điều kiện & phương thức | `dependencies/conflicts-C1-C6.md` (#28) |
| **6** | **`C3`** (`E-0086`) | Ghi `!= 200` (int) thay vì so sánh float smali `!= 2.0f` (`defaultSmoothWeight / 100.0 != 2.0`) — cần giữ nguyên ngữ nghĩa smali. | Sai biểu diễn kiểu | `dependencies/conflicts-C1-C6.md` (#28) |
| **7** | **`C5`** (`E-0090`) | Ghi nhầm phạm vi `{1,2}` và **gộp Path C** (`OplusDepthController`) với **Path B** (`SystemUI Blur.initBlur` / `com.oplus.blur`). Thực tế `C5` chỉ ở **`anim_level == 1`** → **`NARROWED`**. | Gộp đường render & sai phạm vi | `dependencies/conflicts-C1-C6.md` (#28) |
| **8** | **`C6`** (`E-0091`/`E-0092`) | Bỏ sót `isLowAnimationLevel()` (nên chỉ đúng trong `1 <= anim_level < 3`) và gộp `stroke_enable=0` với `texture_effect.Enable` → **`NARROWED`**. | Thiếu điều kiện & gộp cờ | `dependencies/conflicts-C1-C6.md` (#28) |
| **9** | Dễ hiểu nhầm `63` dòng `consumers` = `63` định danh được bao phủ | Thực tế `63` dòng (`41` property + `22` feature; gồm `57` consumer + `6` producer) chỉ bao phủ **`39` định danh phân biệt** (`51` cặp `class.method`; `8` dòng là `none*` / `'not set anywhere'`). | Nhầm đơn vị đếm | `inputs/baseline-reconciliation.md` (#31) |
| **10** | `lightos.db:identifiers.config_mechanism` | Tách cùng một cơ chế thành **`oplus-feature` (3)** và **`oplus_feature` (4)** — lỗi không nhất quán nhãn. | Không nhất quán schema | `inputs/baseline-reconciliation.md` (#31) |
| **11** | Mâu thuẫn RAM `RMX3943`: Phase 02/03 vs Phase 04 | `prop.txt` ghi `ro.oplus.memory.size=8` (8 GB), còn văn bản Phase 04 `F-4.01` ghi `"6 GB class"`. Cả hai đều khớp `memory="4,6,8"`, nhưng thiếu `/proc/meminfo` để chốt RAM vật lý thật. | Mâu thuẫn giữa các pha trước | `architecture/sku-ram-and-package-policy.md` (#27) |
| **12** | Phase 04 `F-4.04` quy kết *"PMS tự viết lại `exported=false`"* | Kết quả `pm query-services` trả `exported=false` là **`CONFIRMED`**, nhưng **cơ chế nội bộ PMS rewrite** bị thu hẹp về **`UNRESOLVED`** do không có bytecode PMS/OPlus gốc trong repo. | Quy kết vượt bằng chứng | `architecture/sku-ram-and-package-policy.md` (#27) |
| **13** | Khẳng định `ConfigManager.execAppFeatureInit()` *luôn* ghi đè mọi dòng `config_feature.db` mỗi lần boot | Việc xóa runtime + restart tiến trình làm mới trạng thái là **`CONFIRMED`**, còn cơ chế ghi đè khi reboot bị thu hẹp về **`NARROWED` / `UNRESOLVED`** (chưa có bytecode `execAppFeatureInit()` hoặc diff reboot trong repo). | Khẳng định quá mức | `architecture/lifecycle-and-precedence.md` (#27) |
| **14** | Kết quả tìm chuỗi `sys.oplus.anim_level` trong 3 tệp `build.prop` | **False positive chuỗi con**: khớp nhầm vào `persist.sys.oplus.anim_level`. Khi đối chiếu chính xác tên đầy đủ, cả 8 ID Group F có **0 exact consumer hits** trong corpus. | False positive chuỗi con | `inputs/source-coverage.md` (#31) |

---

## 2. Hai định danh được đưa thêm vào mô hình kiểm định Phase 05.2

`database/validation.db` bổ sung `2` định danh trọng yếu (`376` → **`378`**) để không còn phụ thuộc ngầm ngoài registry:
1. **`ro.oplus.memory.size`** (liên kết trực tiếp kiểm toán `memory="4,6,8"` và mâu thuẫn `8` vs `"6 GB class"`).
2. **`com.oplus.blur`** (gói dịch vụ Path B, tách biệt rõ hiện diện tệp APK, đăng ký PMS, quyền priv-app và khả năng bind).

---

## 3. Các giới hạn bằng chứng giữ nguyên sau hiệu chỉnh

- `com.oplus.blur` bị loại bởi `app_v2.xml` trên `RMX3943` vẫn **`CONFIRMED`**, nhưng parser Java và `nandswap` vẫn **`UNRESOLVED`**.
- Thay đổi blur trên Android 17 QPR2 vẫn **`UNRESOLVED`** (chưa có commit AOSP gốc hay ELF `surfaceflinger` trong repo).
- `160/160` lớp có `backgroundBlurRadius=0` ở Phase 04 chỉ được chụp tại **`anim_level=3`** với trạng thái cảnh chưa log đầy đủ — **không** đủ để suy ra giới hạn phần cứng `MT6835` hay kết quả tại `anim_level=1`.
