# Báo cáo kiểm tra & tính tái lập (Verification) — Phase 05.2

> **Giai đoạn:** Phase 05.2 — ColorOS 17 LightOS Dependency Resolution & Capability Validation  
> **Lưu ý (§17):** Đạt kiểm tra kiểm toán ngoại tuyến **không** phải là bằng chứng hoạt động trên thiết bị thật. Trạng thái dưới đây ghi nhận kết quả từ `data-graph` (#30) và `identifiers` (#31); **chờ kiểm toán độc lập cuối cùng từ `@verifier`**.

---

## 1. Bảng 10 kiểm tra bắt buộc (§17)

| # | Kiểm tra §17 | Trạng thái | Kết quả & Mẫu số bao phủ |
|---|---|---|---|
| **1** | Tệp đầu vào và artifact các pha trước không thay đổi (manifest & `git status`) | **PASS** *(chờ `@verifier`)* | `git status --short`: chỉ có `?? phase-05-2-dependency-validation/` và `?? phase-05-lightos-architecture/`. `inputs/manifest.jsonl` ghi nhận **57** bản ghi SHA-256; không có `-wal`/`-shm`/`-journal` trên cả 3 DB gốc (`lightos.db`, `research.db`, `coloros17.db`). |
| **2** | Đối chiếu số liệu baseline (kể cả trùng lặp và khác đơn vị đếm) | **PASS** | Đã đối chiếu đầy đủ: `80` dòng bullet → `78` phân biệt → `72` ứng viên cấu hình (bắt lỗi cộng tay `69`); `63` dòng `consumers` = `39` ID phân biệt; `43×8=344` ô chứa `23` token `UNKNOWN` (bắt sót 2 ô); tách nhãn `oplus-feature` (3) / `oplus_feature` (4). |
| **3** | Mọi định danh kế thừa đều có disposition và mọi seed bắt buộc đều có phạm vi tìm kiếm | **PASS** | `validation.db:identifiers` = **`378`** (`376` kế thừa + `ro.oplus.memory.size`, `com.oplus.blur`). Tất cả **72** seed bắt buộc có trong registry và **8/8** ID Group F đã quét corpus tường minh (loại bỏ false positive chuỗi con `sys.oplus.anim_level`). |
| **4** | Mọi ô animation gốc ánh xạ tới bản ghi review; mọi `UNKNOWN` trước có giải quyết hoặc blocker | **PASS** | `animation/truth-table-delta.csv`: **`344/344`** dòng (`287 CONFIRMED`, `34 NARROWED`, `22 UNRESOLVED`, `1 CONTRADICTED`). Tất cả **23** token `UNKNOWN` gốc được review riêng lẻ trong `animation/unknown-cell-review.md`. |
| **5** | Toàn bộ 6 xung đột gốc (`C1`–`C6`) có disposition truy vết được hoặc khoảng trống nguồn rõ ràng | **PASS** | `dependencies/conflicts-C1-C6.md` giữ nguyên ID gốc: `3 CONFIRMED` (`C1`, `C3`, `C4`), `3 NARROWED` (`C2`, `C5`, `C6`), liệt kê đầy đủ `D1`–`D6`. |
| **6** | Tính toàn vẹn DB, foreign key, endpoint graph, liên kết evidence và số lượng export khớp nhau | **PASS** | `PRAGMA integrity_check = ok`, `PRAGMA foreign_key_check = []`. `scripts/validate_outputs.py`: **PASS** (10 bảng SQLite: `378` identifiers, `63` consumer_crosswalk, `96` evidence, `44` claims, `6` conflicts, `23` predicates, `15` scenarios, `345` results, `12` capabilities, `13` metadata). |
| **7** | Không nâng cấp nhận định từ comparison build hoặc mô phỏng thành quan sát runtime đích | **PASS** | `evidence_kind` tách biệt 8 loại (`comparison_build`, `model_prediction`, `archived_target_runtime`, v.v.); `external_dumps/` được gán nhãn comparison cohort; các kịch bản cold-boot vs restarted-SystemUI ghi rõ là mô phỏng ngoại tuyến. |
| **8** | Bộ kiểm thử ngoại tuyến bao phủ giá trị thiếu, đảo ngược, fallback, lan truyền `UNKNOWN`, lệch cache và mất backend độc lập | **PASS** | `tests/test_validation.py`: **7/7 OK (`0.006s`)**. |
| **9** | Mọi khẳng định quyết định có nguồn sơ cấp hoặc nhãn không chắc chắn tường minh | **PASS** *(chờ `@verifier`)* | Đã kiểm chứng chéo toàn bộ tiền đề trọng yếu độc lập với generator (`F-4.04` PMS rewrite → `UNRESOLVED`, `execAppFeatureInit()` boot overwrite → `UNRESOLVED`, `160/160 = 0` → giới hạn ở `anim_level=3`). |
| **10** | Rebuild tất định và đầu vào gốc giữ nguyên | **PASS** | Rebuild sạch vào `_tmp_rebuild_check/` (sau đó đã dọn): **100% SHA-256 giống hệt** cho cả 7 tệp export (`claims.jsonl`, `identifier-review.csv`, `consumer-crosswalk.csv`, `graph-delta.json`, `predicates.jsonl`, `scenarios.jsonl`, `results.jsonl`) và **10/10 bảng SQLite khớp từng dòng**. |

---

## 2. Lệnh tái lập (Reproducible Commands)

```bash
# Chạy kiểm định, dựng DB/export/mô hình trên thư mục tách biệt (ví dụ):
python3 phase-05-2-dependency-validation/scripts/build_validation.py \
  --input-root . \
  --output-dir phase-05-2-dependency-validation/_tmp_rebuild_check

python3 phase-05-2-dependency-validation/scripts/evaluate_model.py \
  --output-dir phase-05-2-dependency-validation/_tmp_rebuild_check

python3 phase-05-2-dependency-validation/scripts/validate_outputs.py \
  --output-dir phase-05-2-dependency-validation/_tmp_rebuild_check

python3 -m unittest phase-05-2-dependency-validation/tests/test_validation.py
```

*(Tất cả script chỉ mở `lightos.db`, `research.db`, `coloros17.db` ở chế độ chỉ đọc `?mode=ro`.)*
