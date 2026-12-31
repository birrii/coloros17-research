# 05.6B / 07 — Phương pháp, lệnh tái lập, giới hạn

## 1. Quy trình

1. Trích `classes*.dex` từ APK (Python `zipfile`, vì `unzip` không có trên máy).
2. `baksmali` → smali (39.474 file) để đọc cấu trúc `if/switch` **không bị jadx làm phẳng**.
3. `jadx` → Java để đọc nhanh ngữ nghĩa và metadata Kotlin (`compiled from:`).
4. Đối chiếu chéo: mọi kết luận quan trọng được xác nhận **hai lần** (smali + Java), ví dụ chọn resolver, `ui.gdc.gdb()`.
5. Với framework: `jadx` `oplus-framework.jar`; `apktool` decode `oplus-framework-res.apk` để đọc `res/anim/*.xml`.
6. Với native: `readelf --dyn-syms`, `c++filt`; không chạy binary, không load vào Ghidra trong pha này.

## 2. Lệnh chính

```bash
# giải mã APK Launcher
jadx -j 2 --no-res -d jadx/launcher <OplusLauncher.apk>
baksmali d dex/launcher_classes*.dex -o smali/launcher

# framework
jadx -j 2 --no-res -d jadx/oplus-framework <oplus-framework.jar>
apktool d -f -s -o res/oplus-framework-res <oplus-framework-res.apk>

# native
readelf --dyn-syms -W librenderkit.so | c++filt
```

Script tái sử dụng: `evidence/scripts/` (`run_framework.sh`, `run_osvc.sh`, `axml_attrs.py`, `anim_res.py`).

## 3. Cạm bẫy đã gặp (ghi lại để pha sau không lặp)

| Cạm bẫy | Hậu quả | Cách xử lý |
|---|---|---|
| Tin tên `gda/gdb/gdc` theo thứ tự khai báo | Gán sai `ui.gdc.gdb()` ↔ `ui.gdc.gdh()` (hai hàm khác nhau) | đọc **smali** của từng accessor để biết nó đọc **field nào** |
| `packed-switch` trong `j5/gda.smali` | Chỉ có `case 0`; index 1 dùng nhánh default | đọc bảng `:pswitch_data` trước khi kết luận |
| Nhầm "giá trị mặc định của interface" với "giá trị thật" | `ti.gde.gdd/gdf/gdg` trả `-1f` cho hầu hết bộ | kiểm tra override (`ti.gdu` = 1.0f) |
| Coi nhánh `if` là luôn chạy | 3 nhánh trong resolver là **dead code** | kiểm tra predicate `gdh()/gdj()` trước |
| Nhầm thang `anim_level` (Launcher) với `getPlatformAnimationLevel()` (framework) | Kết luận sai về `_low` resources | hai thang **độc lập**, xem file 01 |
| Parser AXML tự viết | String pool UTF-8 đọc sai → tên thuộc tính rác | dùng `apktool` thay vì tự parse |

## 4. Giới hạn (những gì pha này KHÔNG làm)

1. **Không chạy lệnh ADB**, không đo animation thật trên máy.
2. **Không decompile** `SystemUI.apk` (112 MB), `services.jar` (44 MB), WM Shell.
3. **Không dịch ngược native** (`librenderkit.so`) — chỉ đọc bảng ký hiệu.
4. **Không xác định** giá trị runtime của `x0.f54955gda.gdd().gdd()` (mặc định `false`, nhưng có thể bị thay bằng delegate động).
5. **Không** kết luận về `oplus-services.jar` classes.dex/classes3.dex ngoài phạm vi đã grep.

## 5. Độ tin cậy từng kết luận

| Kết luận | Mức | Cơ sở |
|---|---|---|
| Bảng tham số spring | **chắc chắn** | hằng số `static final float[][]` trong dex |
| Công thức `k_eff = k/(s·P)²` | **chắc chắn** | thân hàm `gdl()` |
| Ngưỡng dừng 0.75 / ×62.5 | **chắc chắn** | `SpringHolder.gdc()` |
| Chọn `ta.gdc` trên máy này | **chắc chắn** (tĩnh) | feature + prop + smali |
| `183 ms` thuộc Resolver | **cao** | chỉ 1 caller trong `oplus-framework.jar`; chưa loại trừ reflection từ SystemUI |
| RenderKit có blur GPU | **cao** | ký hiệu + `DT_NEEDED` |
| RenderKit không có spring | **cao** | không có ký hiệu liên quan |
