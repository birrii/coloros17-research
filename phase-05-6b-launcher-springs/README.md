# Phase 05.6B — Bytecode Launcher, vật lý lò xo và quyền sở hữu transition

Trạng thái: **hoàn tất phần đọc tĩnh** · ngày 2026-12-30 · **chưa commit** (theo chỉ đạo).

## Kết luận trong một màn hình

1. **Spring thật** của OplusLauncher là bản port `androidx.dynamicanimation.SpringForce` (3 nhánh damping), chạy **7 kênh độc lập** trong `CustomRectFSpringAnim`. Không có engine vật lý riêng của OPlus.
2. **Bộ số** nằm trong 12 lớp `ti.*` (`IWindowSceneParams`). Trên RMX3943 (mức animation 3, có feature `oplus.software.adaptive_smooth_animation`) resolver là `ta.gdc` ⇒ về Home dùng **750 → 550, ζ = 1.0, delay alpha 20 → 80 ms**.
3. **Không có duration.** Kênh dừng theo `isAtEquilibrium` với ngưỡng `0.75·minVisibleChange` (vị trí) và `×62.5` (vận tốc).
4. **Stiffness bị hiệu chỉnh**: `k_eff = k / (durationScale · P)²`, `P = 1.0` hoặc `0.8`. Hạ `animator_duration_scale` xuống 0.5 ⇒ lò xo cứng ×4.
5. **183 ms linear không thuộc Home/Recents.** Đó là `oplus_close_slide_exit_low.xml`, chỉ dùng bởi `OplusResolverPinnedUtil`. Kết luận C4 cũ (F-3.5-03) bị bác bỏ ở phần gán surface.
6. **`MOVE_EASE`** = `PathInterpolator(0.3, 0, 0.1, 1)`, dùng cho chuyển trang Recents với 340/550/650/700 ms — không phải 250 ms.
7. **`librenderkit.so`** là engine blur GPU; **không** chứa spring. Bán kính/số pass cần Ghidra.
8. **`app_v2.xml` không được parse** trong `oplus-services.jar` bản 1.0.12: hằng số `PATH_FILE_APPXML_V2` là dead code. Parser thật đọc `/etc/config/app.xml` + quét `/etc/config/*.xml`, lỗi XML bị nuốt và log (không fatal ở mức parser).

## Verdict

| Capability | Verdict |
|---|---|
| CAP-01 Advanced Springs | **REPRODUCIBLE WITH OWN PARAMETERS** |
| CAP-02 Blur / RenderKit | DEFER FOR SPECIFIC EVIDENCE |
| CAP-03 Transition ownership (Launcher) | **REPRODUCIBLE** |
| CAP-04 Light animation | NOT APPLICABLE (trên máy này) |

## Nội dung

| File | Nội dung |
|---|---|
| `docs/01-danh-tinh-artifact.md` | thiết bị, prop quyết định, hash APK, công cụ |
| `docs/02-thu-vien-va-hang-so.md` | bản đồ lớp, thang mức, **bảng 12 bộ tham số**, bảng định tuyến |
| `docs/03-physics-spring-that.md` | tích phân, hiệu chỉnh stiffness, ngưỡng dừng, vận tốc, alpha |
| `docs/04-chu-so-huu-transition.md` | ai sở hữu route nào; sửa lại 183 ms / MOVE_EASE |
| `docs/05-renderkit-that.md` | ELF, phụ thuộc, lớp blur, giới hạn suy luận |
| `docs/06-hop-dong-theo-capability.md` | hợp đồng + verdict từng capability |
| `docs/07-phuong-phap-va-gioi-han.md` | lệnh tái lập, cạm bẫy, độ tin cậy |
| `docs/08-tra-loi-cau-hoi.md` | 8 câu hỏi — 8 câu trả lời |
| `docs/09-bytecode-va-cau-hinh-he-thong.md` | bytecode, hằng số chết, ME-01, ME-02 |
| `evidence/renderkit/renderkit_symbols.csv` | 181 ký hiệu liên quan của `librenderkit.so` |
| `evidence/res-anim/*.xml` | 6 file animation đã decode (183/162/283 ms) |
| `evidence/scripts/` | script tái lập |

## Cách kiểm chứng nhanh

```bash
# bảng tham số
sed -n '/class gdd/,/^}/p' /workspace/analysis-out/phase-05-6b/jadx/launcher/sources/ti/gdd.java
# chọn resolver
grep -n "Lui/gdc;->gdb()Z" -A6 /workspace/analysis-out/phase-05-6b/smali/launcher/com/android/quickstep/util/animation/CustomRectFSpringAnim.smali
# hiệu chỉnh stiffness
sed -n '/public final float gdl(float/,/^    }/p' /workspace/analysis-out/phase-05-6b/jadx/launcher/sources/com/android/quickstep/util/animation/CustomRectFSpringAnim.java
```

## Chưa làm (cần quyết định của bạn)

- `services.jar` → `TransitionAnimationExtImpl`, WM Shell.
- `SystemUI.apk` (112 MB) — blur pipeline.
- Ghidra cho `RenderEngine::blur`.
- Đo runtime qua ADB (cần cho phép chạy lệnh trên máy).
