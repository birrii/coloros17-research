# Đối soát Cơ sở (Baseline Reconciliation) — Phase 05.2

**Thư mục gốc nghiên cứu:** `/home/antigravity/birrii/coloros17-research`  
**Thư mục nguồn:** `phase-05-lightos-architecture/`  
**Thư mục đầu ra Phase 05.2:** `phase-05-2-dependency-validation/`  
**Nguyên tắc:** Mở SQLite ở chế độ **chỉ đọc (`mode=ro`)**, không chạy `scripts/build_lightos_db_and_graph.py` lên thư mục gốc, không sửa bất kỳ tệp nào của Phase 01–05.1. Giữ nguyên chính tả OEM gốc (`oplus.software.windowanimaiton.light`, `HIGN_END`).

---

## 1. Kiểm tra tính toàn vẹn SQLite & tệp phụ WAL/SHM

Đã kiểm tra trực tiếp cả 3 cơ sở dữ liệu đầu vào trước khi phân tích (ghi chi tiết trong [manifest.jsonl](manifest.jsonl)):

| Cơ sở dữ liệu | Kích thước (bytes) | `-wal` | `-shm` | `-journal` | `PRAGMA integrity_check` |
|---|---|---|---|---|---|
| `phase-05-lightos-architecture/database/lightos.db` | `425,984` | `false` | `false` | `false` | `ok` |
| `phase-03-static-reverse-engineering/research.db` | `4,775,936` | `false` | `false` | `false` | `ok` *(kế thừa)* |
| `phase-02-configuration-discovery/database/coloros17.db` | `4,464,640` | `false` | `false` | `false` | `ok` *(kế thừa)* |

Không có tệp WAL/SHM/journal chưa checkpoint đi kèm bất kỳ cơ sở dữ liệu nào; ảnh chụp đọc trực tiếp hoàn toàn nhất quán.

---

## 2. Đối soát các mốc đếm §3 (Checkpoints, không phải quotas)

| Hạng mục (Spec §3) | Số báo cáo Phase 05.1 | Số đếm độc lập Phase 05.2 | Khớp? | Giải thích đơn vị đếm & nguồn gốc |
|---|---|---|---|---|
| Bản ghi `identifiers` trong `lightos.db` | `376` | **`376`** | **KHỚP** | `376` chuỗi `identifier` duy nhất (0 trùng lặp trong bảng `identifiers`). Gồm `72` bản ghi `Group A–F` + `14` bản ghi `Discovered - *` + `290` bản ghi `Auto-discovered - *` (`237` Configuration + `36` Feature + `17` Property). |
| Hạt giống bắt buộc (mandatory seeds) `Groups A–F` | `69` | **`72`** *(80 lượt bullet, 78 chuỗi phân biệt, 6 literal phân loại)* | **SAI LỆCH NHẸ (lỗi cộng nhẩm ở báo cáo tóm tắt Phase 05.1)** | Xem Mục 3 bên dưới. `lightos.db` lưu đầy đủ **72/72** ứng viên `Group A–F` (không hề bỏ sót 3 mục nào!). |
| Bản ghi `consumers` trong `lightos.db` | `63` (`41` + `22`) | **`63`** (`41` `property_consumers` + `22` `feature_consumers`) | **KHỚP** | **Cảnh báo đơn vị đếm:** Trong `63` dòng có `57` dòng `role='consumer'` và `6` dòng `role='producer'`; chỉ bao phủ **`39` `identifier` phân biệt** (không phải 63 định danh!), `51` cặp `(class_name, method_name)` phân biệt, và **`8` dòng có `class_name` là `none*` hoặc `'not set anywhere'`** (đánh dấu không có consumer). |
| Bản ghi `conditions` (`static_findings`) | `41` | **`41`** | **KHỚP** | Ánh xạ 1-1 từ `research.db:static_findings`. |
| Bản ghi `evidence` | `94` | **`94`** | **KHỚP** | Gồm `41` `static_finding` + `7` `runtime_finding` + `8` `runtime_evidence` + `10` `hypothesis_check` (66 từ `research.db`) + `28` `tier_semantics_jsonl` (từ `evidence.jsonl`). Nhiều bản ghi chia sẻ cùng nguồn `research.db`. |
| Bản ghi `conflicts` (`C1–C6`) | `6` | **`6`** | **KHỚP** | Khớp `dependencies/conflicts.md` và bảng `conflicts` trong `lightos.db`. |
| Nút đồ thị `graph.json` (`nodes`) | `136` | **`136`** | **KHỚP** | Không đồng nhất với `376` bản ghi `identifiers`: đồ thị chỉ chứa tập nút tham gia các cạnh phụ thuộc (`System property`: 18, `Feature declaration`: 17, `Method`: 41, `Cached value`: 18, `Rendering behavior`: 19, ...). |
| Cạnh đồ thị `graph.json` (`edges`) | `109` | **`109`** | **KHỚP** | Khớp 1-1 bảng `dependencies` trong `lightos.db` và tổng `verified-edges.jsonl` (`102`) + `inferred-edges.jsonl` (`7`). |
| Số loại nút (`node_types`) | `16` | **`16`** | **KHỚP** | `Device profile`, `Configuration file`, `Package`, `Service`, `Configuration provider`, `Feature declaration`, `Method`, `System property`, `Cached value`, `Class`, `Visible effect`, `Rendering behavior`, `Animation behavior`, `Resource`, `Performance policy`, `Hardware capability`. |
| Số loại cạnh (`edge_types`) | `15` | **`15`** | **KHỚP** | `CACHES` (18), `CONFLICTS_WITH` (6), `CONSUMES` (21), `DECLARES` (1), `DEPENDS_ON` (2), `DISABLES` (6), `ENABLES` (3), `FALLBACK_TO` (2), `INFLUENCES` (7), `OVERRIDES` (1), `PROVIDES` (3), `READS` (30), `REQUIRES` (1), `SELECTS` (3), `WRITES` (5). |
| Phân bổ mức bằng chứng trên `109` cạnh | `6 / 96 / 2 / 2 / 3` | **`VERIFIED: 6`, `STATICALLY VERIFIED: 96`, `STRONG EVIDENCE: 2`, `INFERRED: 2`, `HYPOTHESIS: 3`** | **KHỚP** | `verified-edges.jsonl` = `6 + 96 = 102`; `inferred-edges.jsonl` = `2 + 2 + 3 = 7`. |
| Bảng chân trị `animation/truth-table.md` | `43 × 8 = 344` ô, `21 UNKNOWN` | **`43` dòng (`16 + 9 + 18`) × `8` cột = `344` ô**; **`23` ô chứa chuỗi `UNKNOWN`** | **SAI LỆCH NHẸ (`21` vs `23`)** | Xem Mục 4 bên dưới. Có `21` ô thuần `UNKNOWN` cộng `2` ô bán phần có ghi chú `UNKNOWN` (`Capsule util b()` ở `Missing/Empty/Invalid`, và `SpringOverScroller` ở `2 (A)`). |
| Số định danh `Group F` thiếu consumer | `8` | **`8`** | **KHỚP** | Tất cả 8 mục đều tồn tại trong `lightos.db` (`Group F - Obsolete/Ineffective`). |

---

## 3. Đối soát chính xác kiểm tra đếm §6: `80 / 78 / 72` so với báo cáo `69`

Đo đạc trực tiếp trên khối §6 của tài liệu đặc tả Phase 05.2 và bảng `identifiers` trong `lightos.db`:

1. **Tổng số dòng bullet trong §6 (Groups A–F):** **`80`** dòng.
2. **Trùng lặp chéo nhóm (2 mục xuất hiện ở 2 nhóm):**
   - `ro.oplus.animationlevel` → Group A & Group B
   - `ro.oplus.gaussianlevel` → Group A & Group C
3. **Số chuỗi bullet phân biệt:** `80 - 2 =` **`78`**.
4. **6 literal phân loại (classification literals, KHÔNG phải tên khóa cấu hình):**
   - `light_base`
   - `light_low`
   - `full`
   - `GDPR_realme-Light`
   - `export_realme-Light`
   - `domestic_OPPO`
5. **Số ứng viên cấu hình phân biệt (`candidates`):** `78 - 6 =` **`72`**.
6. **Phân bổ thực tế trong `lightos.db` (`id_group LIKE 'Group %'`):**
   - `Group A - Core LightOS`: `8`
   - `Group B - Animation`: `6` *(không lặp `ro.oplus.animationlevel`)*
   - `Group C - Blur/Material`: `20` *(không lặp `ro.oplus.gaussianlevel`)*
   - `Group D - Launcher/SystemUI`: `15`
   - `Group E - Performance/Subsystem`: `15`
   - `Group F - Obsolete/Ineffective`: `8`
   - **Tổng cộng:** `8 + 6 + 20 + 15 + 15 + 8 =` **`72`**.
7. **Hiệu tập hợp (`candidates - lightos.db` và ngược lại):** **`[]` và `[]`** (rỗng hoàn toàn!).
8. **Nguyên nhân con số `"69"` trong báo cáo Phase 05.1:**
   Trong bài đăng tổng kết `#13` của tác nhân `identifiers` ở Phase 05.1, tổng các tệp đã liệt kê thực tế là:
   `27` (`properties.md`) + `29` (`app-features.md`) + `2` (`framework-features.md`) + `4` (`settings.md`) + `2` (`resources.md`) + `8` (`obsolete-identifiers.md`) = **`72`**.
   Con số **`69`** là lỗi cộng nhẩm khi viết tóm tắt (`72 - 3`), sau đó được sao chép sang `README.md`, `findings-index.md`, `reports/executive-summary.md` và `reports/coverage-report.md`. **Không có định danh nào bị rớt khỏi cơ sở dữ liệu.**

### Phát hiện bất nhất nhỏ khác trong schema `lightos.db`
- Trường `config_mechanism` dùng **hai cách viết** cho cùng một cơ chế: `oplus-feature` (`3` bản ghi) và `oplus_feature` (`4` bản ghi). Cần chuẩn hóa ở tầng truy vấn/crosswalk của Phase 05.2 (không sửa `lightos.db` gốc).
- Trong `lightos.db`, **18** `Cached value` nút và **18** `System property` nút trong `graph.json` phản ánh cùng các thuộc tính thông qua các cạnh `CACHES` (`18`), không nên cộng gộp với số dòng `identifiers`.

---

## 4. Chi tiết đối soát `animation/truth-table.md` (`21` vs `23` ô chứa `UNKNOWN`)

Khi phân tích bằng regex tách đúng dấu `|` chưa escape (`(?<!\\)\|`), bảng chân trị có đúng **`43` dòng dữ liệu**:
- §2.1 `SystemUI & SystemUIPlugin Consumers`: **`16`** dòng
- §2.2 `OplusLauncher Consumers`: **`9`** dòng
- §2.3 `Framework, WindowManager & System Server Consumers`: **`18`** dòng

Các dòng chứa token `UNKNOWN` trong 8 cột trạng thái (`Missing/Empty/Invalid`, `<0`, `0`, `1`, `2`, `3`, `4`, `>4`):

| Dòng | Consumer | Số ô chứa `UNKNOWN` | Chi tiết cột |
|---|---|---|---|
| L65 | `VolumeMaterialCapability.resolve()` | `1` | Cột `0` (bán phần: `paintBackend=PLATFORM? UNKNOWN`) |
| L66 | `Capsule util a()/b()` | `2` | Cột `Missing/Empty/Invalid` (bán phần: `UNKNOWN if -1 <= 2...`) và cột `<0` (`b()=UNKNOWN`) |
| L67 | `SpringOverScroller (C0604um)` | `4` | Cột `Missing`, `<0`, `0`, và cột `2` (bán phần: `N=UNKNOWN`) |
| L68 | `ShellContinuousTransitionUtils.ENABLE_FULL_SCENE_CONTINUOUS` | `4` | Cột `Missing`, `<0`, `0`, `>4` |
| L79 | `OverviewState / BackgroundAppState scrim` | `4` | Cột `Missing`, `<0`, `0`, `>4` |
| L80 | `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR` | `4` | Cột `Missing`, `<0`, `0`, `>4` |
| L101 | `SpringScrollHelper` | `4` | Cột `Missing`, `<0`, `0`, `>4` |
| **Tổng** | **7 dòng** | **`23` ô** | `21` ô thuần/chính + `2` ô bán phần (báo cáo Phase 05.1 ghi `21`). |
