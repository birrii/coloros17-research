# Phase 05.2 — ColorOS 17 LightOS Dependency Resolution & Capability Validation

> **Đối tượng đích:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), Firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), Profile `GDPR_realme-Light`, SoC `MT6835` (Dimensity 6300, Mali-G57 MC2)  
> **Chế độ:** Chỉ đọc, kiểm định ngoại tuyến trên bằng chứng sẵn có — **không** triển khai Blurnie, **không** chạy `Stage 1g`, **không** truy cập thiết bị/ADB (§18).  
> **Chính tả OEM gốc được bảo toàn:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## Kết luận trọng tâm

- **Kiến trúc LightOS:** Xác nhận là **mô hình lai (`H3 = CONFIRMED`)**. `H1` bị bác bỏ ở cấp toàn cục (`CONTRADICTED`); `H2` xác nhận cho đồng chọn lọc SKU lúc build; `H4` thu hẹp (`NARROWED`) vào vai trò khuếch đại lệch pha cache `<clinit>` khi khởi động lại cục bộ.
- **Số liệu kiểm định (`database/validation.db`):** `378` identifiers (`+ ro.oplus.memory.size`, `com.oplus.blur`), `63` `consumer_crosswalk` (`39` ID phân biệt), `96` evidence, `44` claims, `6` conflicts (`C1`–`C6`), `23` predicates K3, `15` scenarios (`345` results), `12` capabilities.
- **Hiệu chỉnh chính so với Phase 05.1:** `72` seed bắt buộc (không phải `69`), `23` token `UNKNOWN` (không phải `21`), `TT-14__missing_empty_invalid` = `CONTRADICTED`, thu hẹp `C2`/`C5`/`C6` và `F-4.04` / `execAppFeatureInit()`. Xem [reports/phase-05-1-corrections.md](reports/phase-05-1-corrections.md).
- **Quyết định Phase 05.3:** **Chỉ mở cho các năng lực chọn lọc** (`CAP-01`, `CAP-04` = `READY FOR PHASE 05.3 DESIGN`; `CAP-12` = `PRESERVE STOCK`). Chưa đủ bằng chứng cho live blur (`CAP-08`–`CAP-11` = `CONTRADICTED ON THIS BUILD`).

---

## Bản đồ thư mục

- **Meta:** [README.md](README.md) · [research-log.md](research-log.md)
- **Đầu vào & đối chiếu (`inputs/`):** [manifest.jsonl](inputs/manifest.jsonl) (`57` SHA-256) · [baseline-reconciliation.md](inputs/baseline-reconciliation.md) · [source-coverage.md](inputs/source-coverage.md)
- **Cơ sở dữ liệu kiểm định (`database/`):** [validation.db](database/validation.db) · [claims.jsonl](database/claims.jsonl) · [identifier-review.csv](database/identifier-review.csv) · [consumer-crosswalk.csv](database/consumer-crosswalk.csv)
- **Kiến trúc (`architecture/`):** [classifier-origins.md](architecture/classifier-origins.md) · [lifecycle-and-precedence.md](architecture/lifecycle-and-precedence.md) · [sku-ram-and-package-policy.md](architecture/sku-ram-and-package-policy.md) · [non-ui-impact.md](architecture/non-ui-impact.md)
- **Animation & mixed-mode (`animation/`):** [truth-table-delta.csv](animation/truth-table-delta.csv) (`344` dòng) · [unknown-cell-review.md](animation/unknown-cell-review.md) (`23` token) · [mixed-mode-timeline.md](animation/mixed-mode-timeline.md)
- **Rendering & đường blur (`rendering/`):** [blur-path-matrix.csv](rendering/blur-path-matrix.csv) (`S01`–`S09`) · [service-and-material-evidence.md](rendering/service-and-material-evidence.md)
- **Phụ thuộc & xung đột (`dependencies/`):** [graph-delta.json](dependencies/graph-delta.json) · [conflicts-C1-C6.md](dependencies/conflicts-C1-C6.md)
- **Mô hình ngoại tuyến K3 (`model/`):** [predicates.jsonl](model/predicates.jsonl) · [scenarios.jsonl](model/scenarios.jsonl) · [results.jsonl](model/results.jsonl) · [minimal-requirements.md](model/minimal-requirements.md)
- **Script & kiểm thử:** [scripts/](scripts/) · [tests/test_validation.py](tests/test_validation.py) (`7/7 OK`)
- **Báo cáo (`reports/`):**
  - [executive-summary.md](reports/executive-summary.md) *(trả lời đủ 12 câu hỏi §19 bằng tiếng Việt)*
  - [phase-05-1-corrections.md](reports/phase-05-1-corrections.md)
  - [hybrid-readiness.md](reports/hybrid-readiness.md)
  - [missing-evidence.md](reports/missing-evidence.md)
  - [phase-05-3-proposal.md](reports/phase-05-3-proposal.md)
  - [verification.md](reports/verification.md) *(10 kiểm tra §17)*
