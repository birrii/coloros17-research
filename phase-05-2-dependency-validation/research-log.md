# Nhật ký nghiên cứu (Research Log) — Phase 05.2

> **Giai đoạn:** Phase 05.2 — ColorOS 17 LightOS Dependency Resolution & Capability Validation  
> **Ngày thực hiện:** 2026-12-30  
> **Chế độ:** Chỉ đọc, không sửa đổi Phase 01–05.1, không ADB/thiết bị, không stage/commit git (§18).

---

## Trình tự thực hiện theo workstream

1. **`identifiers` (`inputs/*`):**
   - Sinh `inputs/manifest.jsonl` (**57** mục SHA-256, xác nhận không có `-wal`/`-shm`/`-journal` trên `lightos.db`, `research.db`, `coloros17.db`).
   - Đối chiếu độc lập baseline: giải thích chính xác **`80 → 78 → 72`** (bắt lỗi cộng tay **`69`** ở Phase 05.1), `63` dòng `consumers` = **`39`** ID phân biệt, nhãn `oplus-feature` (3) / `oplus_feature` (4), **`23`** token `UNKNOWN` (bắt sót 2 ô), và loại bỏ false positive chuỗi con `sys.oplus.anim_level`.
2. **`classification` (`architecture/*`):**
   - Kiểm định `H1`–`H4` (`H1` bác bỏ toàn cục, `H2` SKU build-time, **`H3 = CONFIRMED`**, `H4 = NARROWED`).
   - Tách bạch 9 cơ chế cấu hình; thu hẹp `execAppFeatureInit()` và `F-4.04` (PMS rewrite) về **`UNRESOLVED`**; giữ nguyên bất biến RAM `ro.oplus.memory.size=8` vs `"6 GB class"` (cả hai đều khớp `memory="4,6,8"`); rà soát tác động non-UI và `ro.oplus.lightos.ams` (`UNRESOLVED`).
3. **`animation` (`animation/*`):**
   - Tái kiểm định độc lập **344** dòng (`43 × 8`) trong `truth-table-delta.csv`: `287 CONFIRMED`, `34 NARROWED`, `22 UNRESOLVED`, `1 CONTRADICTED` (`TT-14__missing_empty_invalid`).
   - Dựng dòng thời gian mixed-mode (`mixed-mode-timeline.md`) có sơ đồ Mermaid (mũi tên chấm `-.->` cho cạnh suy luận), phân biệt cold boot, restart SystemUI cục bộ và mô phỏng đồng bộ.
4. **`consumers` (`rendering/*`, `dependencies/conflicts-C1-C6.md`):**
   - Dựng `blur-path-matrix.csv` (**9** bề mặt `S01`–`S09`, **9** cột), tách rõ Path B (cần `com.oplus.blur`) khỏi Paths A/C/D và static/cached.
   - Kiểm định lại snapshot `160/160 backgroundBlurRadius=0` (chỉ chụp ở `anim_level=3`, chưa log scene).
   - Xác minh `C1`–`C6`: `3 CONFIRMED` (`C1`, `C3`, `C4`), `3 NARROWED` (`C2`, `C5`, `C6`), liệt kê `D1`–`D6`.
5. **`data-graph` (`scripts/`, `tests/`, `database/`, `dependencies/graph-delta.json`, `model/`):**
   - Xây dựng `scripts/build_validation.py`, `evaluate_model.py`, `validate_outputs.py`, `tests/test_validation.py` (`7/7 OK`).
   - Sinh `database/validation.db` (`PRAGMA integrity_check = ok`, `PRAGMA foreign_key_check = []`) và đánh giá mô hình logic 3 giá trị K3 trên **15** kịch bản (**8 nhóm §13**), **23** vị từ, **345** kết quả và **12** năng lực (§14).
   - Kiểm chứng **tất định 100%**: rebuild sạch vào `_tmp_rebuild_check/` khớp toàn bộ SHA-256 trên 7 tệp export và từng dòng trên 10/10 bảng SQLite (đã dọn thư mục tạm).
6. **`blurnie-reports` (meta & `reports/*`):**
   - Tích hợp toàn bộ đầu ra bằng **tiếng Việt**, hoàn thiện `README.md`, `research-log.md`, `reports/{executive-summary,phase-05-1-corrections,hybrid-readiness,missing-evidence,phase-05-3-proposal,verification}.md` — trả lời đủ **12 câu hỏi §19** và ghi nhận đủ **10 kiểm tra §17**.
   - Bàn giao cho `@verifier` kiểm toán độc lập cuối cùng.
