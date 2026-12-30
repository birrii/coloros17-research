# Phase 05.3 — Blurnie | Thiết kế lai chỉ-UI & Hợp đồng năng lực

> **Môi trường đích:** `realme 14x 5G` (`RMX3943` / `RE6092` / `EUEX`), Firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), SoC `MT6835` (Dimensity 6300, Mali-G57 MC2), Profile `GDPR_realme-Light`  
> **Ranh giới cứng (§10):** **CHỈ TÀI LIỆU (`documentation only`)** — không mã nguồn, không cơ sở dữ liệu mới, không thực thi nhị phân, không truy cập thiết bị/ADB, không kích hoạt module/`Stage 1g`, không commit git, không sửa đổi bất kỳ tệp nào ngoài `phase-05-3-hybrid-design/`. Không mở rộng sang chuyển đổi LightOS toàn cục, live blur hay COUI lighting (`CAP-12` giữ **`PRESERVE STOCK`**).  
> **Chính tả OEM gốc được giữ nguyên:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Bảng kiểm bằng chứng đầu vào đã đọc (SHA-256 thực tế)

*(Tất cả mã băm tính trực tiếp bằng `sha256sum` ở chế độ chỉ đọc; các pha trước **không thay đổi**.)*

| Tệp nguồn đã kiểm tra | SHA-256 |
|---|---|
| `phase-05-2-dependency-validation/reports/phase-05-3-proposal.md` | `2571870b206515cae54b84f458b9e3000ea59253af5cd70a75e8f491662ddb11` |
| `phase-05-2-dependency-validation/reports/hybrid-readiness.md` | `7d4e96706c4eed25c72a719c55ca07737c5bd6bfca0f3104e521fbf9991880bd` |
| `phase-05-2-dependency-validation/reports/executive-summary.md` | `2e94b87ab1ed9fa37a0d6eb6bd6a041b1f73d1c12801a423b9b86218caedb547` |
| `phase-05-2-dependency-validation/reports/phase-05-1-corrections.md` | `1ca9be39f4ff3e1580431422b550d98c8552c64a2f23a6428d01f102c31a8796` |
| `phase-05-2-dependency-validation/reports/missing-evidence.md` | `30fdd95bb83f1fb44e24163aa11c8433f8e3cd17ee92dc3062d16d94abbc5816` |
| `phase-05-2-dependency-validation/reports/verification.md` | `4b7e97d12e9089c49904f4f50276f0b1f9e266f27e39a1046641ae60c37a6d50` |
| `phase-05-2-dependency-validation/model/minimal-requirements.md` | `59d25573a6a3870a67d32190fb1fee1775c99b0cb34f1aa944398d3b9d5c9a45` |
| `phase-05-2-dependency-validation/database/validation.db` | `43279d9d8ec9861d858ecc69f3e9b803304be55ff2c6b0629034f77b17d6ba58` |
| `phase-05-2-dependency-validation/dependencies/graph-delta.json` | `1177e89b45d1a611ab91cc5ba1d1bba5fedee605a47bcf8fe7bc97525dcb4381` |
| `phase-05-2-dependency-validation/dependencies/conflicts-C1-C6.md` | `ef764d9e5230761732adb81b7b861010ac1e946fd28f7a5ac89af53448e78b2b` |
| `phase-05-2-dependency-validation/animation/truth-table-delta.csv` | `ce2dc54cdd845d9c069da896b79d89d3fad40d4e96d0486950dffdc8f546006b` |
| `phase-05-2-dependency-validation/rendering/blur-path-matrix.csv` | `ef23f16bc961d1b25b894819792dc127e791b6453a4db5444ecda48a81292e51` |
| `phase-05-lightos-architecture/animation/spring-selection.md` | `f187ee381765ee8891420a5cad969081e97d55813789e4e76c2473723ea34bf5` |
| `phase-03-static-reverse-engineering/workstream-reports/ws3.2-launcher.md` | `e0f8f6421cc5be6f32cd05fee434c67220d8d042683f0f4e734c6c041dc2243f` |
| `Blurnie-Phase-05.3-Hybrid-Design-0vrsui.txt` (spec tải lên) | `8f55680972b55e53dfc322a16da68780b912d31c8ac1b03fd7a0d8127c790057` |

**Trạng thái cô lập git (`git status --short`):** chỉ gồm ba thư mục untracked `?? phase-05-lightos-architecture/`, `?? phase-05-2-dependency-validation/`, và `?? phase-05-3-hybrid-design/` — **zero** thay đổi đối với các tệp đã theo dõi.

---

## 2. Bản đồ 8 tệp Markdown của Phase 05.3

| Tệp | Nội dung chính |
|---|---|
| [README.md](README.md) | Phạm vi, ranh giới cứng §10, bảng SHA-256 nguồn đã đọc, điều hướng |
| [contracts/capability-detection.md](contracts/capability-detection.md) | Đơn vị quyết định `(capability, surface, transition)`, 5 trường scope, 7 chiều tách biệt (`D1`–`D7`), bảng chân trị Strong Kleene K3 (`TRUE`/`FALSE`/`UNKNOWN`), 15 vị từ cốt lõi, 8 walkthrough vòng đời, bảng quyết định 5 trạng thái (`activation_permission = DENIED`) |
| [contracts/no-orphan-transparency.md](contracts/no-orphan-transparency.md) | Bất biến dễ đọc theo khung hình ("không trong suốt mồ côi"), 5 giai đoạn từ chọn màu → swap drawable → request → delivery → composition, sơ đồ Mermaid, tách biệt Path A/B/C/D & `WallpaperBlurDrawable` & `NO_BLUR_*` |
| [capabilities/CAP-01-springs.md](capabilities/CAP-01-springs.md) | Tương tác đóng app / quay về màn hình chính (`CustomRectFSpringAnim.gdw()` → `ui.gdc.gdb()` → `ta.gdc` vs `ta.gdx`, `OplusLauncher.apk` SHA-256 `5b18a289...c11ff`). **Kết luận: `DEFER FOR SPECIFIC EVIDENCE`** |
| [capabilities/CAP-04-corners.md](capabilities/CAP-04-corners.md) | Bản đồ 8 cơ quan quản lý bo góc, tách thuật toán smooth-corner khỏi bán kính khác 0, xác nhận `CAP-01` **không** phụ thuộc `CAP-04`. **Kết luận: `DEFER FOR SPECIFIC EVIDENCE`** |
| [review/non-interference.md](review/non-interference.md) | Ma trận không can thiệp 15 hàng cho `CAP-01` đơn lẻ, `CAP-04` đơn lẻ, và `CAP-01 + CAP-04`; rà soát `C1`–`C6` cùng kịch bản phản chứng |
| [review/scenarios.md](review/scenarios.md) | Ma trận **design walkthrough** trên giấy cho đủ **13** kịch bản §8 (`SC-01`–`SC-13`) — **không** phải kiểm thử thực thi |
| [reports/decision.md](reports/decision.md) | Quyết định điều hành tiếng Việt, kiểm tra claim bàn giao §2, nhiệm vụ giới hạn tiếp theo, và câu trả lời trực tiếp 3 câu hỏi §9 cho chủ sở hữu |

---

## 3. Giới hạn rõ ràng

- **Không có bằng chứng thực thi mới:** toàn bộ kết luận dựa trên artifact ngoại tuyến Phase 02–05.2.
- **Không chấm điểm "PASS" giả** cho các bằng chứng còn thiếu hoặc các kịch bản walkthrough trên giấy chưa được thực thi.
- `OplusLauncher.apk`, `services.jar`, `oplus-services.jar` gốc **không** có mặt trong kho này nên các trường bytecode chưa xuất hiện trong bản tóm tắt Phase 03.2 được ghi rõ là `unknown`.
