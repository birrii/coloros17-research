# Phase 05.6D.1 — Kiến trúc blur phía Java và pipeline vật liệu

Đối tượng: RMX3943_17.0.0.110(EX01), `persist.sys.oplus.anim_level=3`. Toàn bộ là **phân tích tĩnh**; không có gì được kiểm trên máy trong phase này.

## Kết quả chính

1. **Không có một "blur engine" duy nhất.** Java chọn giữa nhiều backend: BlurService, blur của SurfaceFlinger, ảnh chụp mờ bằng CPU, ảnh hình nền mờ sẵn, RenderEffect và vật liệu native của HWUI.
2. **Ở mức 3, shade dùng blur giả lập.** Scrim phía sau và card thông báo dùng ảnh hình nền đã làm mờ, không cần BlurService (EV-6D1-04, 06, 07).
3. **Trong suốt và blur do hai cổng khác nhau quyết định.** Ở mức 1–2, màu card bị đặt trong suốt theo mức, còn blur bị tắt theo feature `gauss_blur_disabled`. Đây là giải thích tĩnh phía Java cho lỗi "trong suốt mà không mờ", chưa kiểm trên máy (EV-6D1-04, 05).
4. **Gỡ riêng feature đó chưa đủ.** `PlatformStatic` cần BlurService; khi không có buffer nó không vẽ gì và cũng không rơi về màu dự phòng (EV-6D1-08, 09, 10).
5. **Framework có cổng blur chưa từng ghi nhận.** `setBackgroundRenderEffect` bị từ chối khi `anim_level > 2` (EV-6D1-11).
6. **Đính chính 05.6C:** đường `createMixColorDrawableForQsView` là mã không tới được (EV-6D1-13).

## Tài liệu

| Tệp | Nội dung |
|---|---|
| `reports/01-kien-truc.md` | Thành phần → phân loại → cấu hình → backend |
| `reports/02-vat-lieu.md` | `BlurConfig`, mix màu, shader, BlurService |
| `reports/03-cong-va-fallback.md` | Ma trận cổng theo mức, hành vi khi thiếu thành phần |
| `reports/04-dinh-chinh-va-khoang-ho.md` | Sửa kết luận cũ, việc còn mở |
| `evidence.jsonl` | 24 bằng chứng, có cột phương pháp |
| `data/blur-surfaces.csv` | Lớp SystemUI dựng hoặc đổi `ViewBlurProxy` |
| `data/dex-coverage.csv` | 35 DEX đã tách, hash và số lớp |

## Phạm vi và cách làm

35 DEX (SystemUI, Launcher, plugin, framework, oplus-framework, services, oplus-services, uxdesign, BlurService) được baksmali và lập chỉ mục tham chiếu SQLite.

Cột `method` trong `evidence.jsonl`: `SMALI` = nhánh đã đọc ở bytecode; `JADX` = đọc mã decompile; `XREF` = truy vấn chỉ mục. jadx báo lỗi một phần method ở hầu hết DEX, nên kết luận `JADX` yếu hơn `SMALI`. `XREF` không thấy được gọi qua reflection hay từ native.

Tái tạo: `tools/prep.py` → `tools/index.py` → `tools/q.py`, `tools/surfaces.py`, `tools/evidence.py`. Đường dẫn trong script trỏ tới thư mục làm việc `analysis-out/phase-05-6d1`.
