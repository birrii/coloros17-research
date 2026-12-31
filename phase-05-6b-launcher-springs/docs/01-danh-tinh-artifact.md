# 05.6B / 01 — Danh tính artifact và môi trường phân tích

## 1. Thiết bị (nguồn mọi kết luận "trên máy này")

| Trường | Giá trị |
|---|---|
| Model / product | realme 14x 5G / RMX3943EEA |
| Firmware | RMX3943_17.0.0.110(EX01), OPLUSROM V17.0.0 |
| Android | 17 (SDK 37), patch 2026-12-01 |
| SoC | MT6835, kernel 6.18.21-android17-5-o-g85d66b5e3f09-4k |

Thuộc tính quyết định nhánh animation (lấy từ `dump/config/getprop.txt`):

| Property | Giá trị | Ý nghĩa trong code |
|---|---|---|
| `persist.sys.oplus.anim_level` | **3** | `ui.gdg.gda()` → mức animation 3 (thang 1..4) |
| `sys.oplus.anim_level` | 1 | không dùng trong Launcher path đã đọc |
| `ro.oplus.lightos` | **true** | `OplusPlatformLevelUtils.IS_LIGHT_OS = true` |
| `ro.oplus.animationlevel` | *không có* → 0 | không ghim mức, rơi vào nhánh LightOS |
| `ro.oplus.gaussianlevel` | 1 | `getPlatformGaussianLevel()` = 1 |
| `persist.sys.oplus.platformlevel` | c:2,g:2 | CPU mức 2, GPU mức 2 |
| `animator_duration_scale` / `window_animation_scale` / `transition_animation_scale` | 1.0 | `ValueAnimator.getDurationScale()` = 1.0 |

Hệ quả trực tiếp: `OplusPlatformLevelUtils.getPlatformAnimationLevel()` trả **1** (vì `IS_LIGHT_OS`), dù `anim_level` của Launcher là 3. Hai thang này **độc lập** — đây là nguồn gốc của nhiều nhầm lẫn ở các pha trước.

Feature hệ thống (grep `dump/config/partitions/**/etc/**/*.xml`):

| Feature | Có trên RMX3943? | Nơi đọc |
|---|---|---|
| `oplus.software.adaptive_smooth_animation` | **có** | `jj.gdd.gdc()` |
| `oplus.software.windowanimaiton.light` | có | (chưa thấy nơi đọc trong Launcher) |
| `oplus.software.windowanimaiton.low.end.config` | **không** | `OplusAnimationUtils` (hằng static) |

## 2. APK Launcher

| Trường | Giá trị |
|---|---|
| File | `dump/…/com.android.launcher__system_ext__OplusLauncher.apk` |
| Kích thước | 82.675.438 byte |
| SHA-256 | `5b18a28993d5eacc89610fbb46dfd53aa298bbc14f3aa75746e7d35be24c11ff` |
| Dex | 6 file, 47.145.608 byte |
| Smali | 39.474 file (classes2–6), 114 MB |
| Java (jadx 1.5.7) | 217 MB, kết thúc với 171 lỗi (không ảnh hưởng các lớp đã đọc) |

## 3. Artifact phụ đã dùng

| Artifact | Vai trò | Ghi chú |
|---|---|---|
| `oplus-framework.jar` (12 MB) | `OplusAnimationUtils`, `OplusPlatformLevelUtils` | jadx xong, 3 lỗi |
| `oplus__system_ext__oplus-framework-res.apk` | `res/anim/oplus_*_slide_*.xml` | apktool decode OK (112 anim XML) |
| `system_ext__BlurService.apk` | `lib/arm64-v8a/librenderkit.so` (858.424 B, sha256 `1d1775f8…24e2`) | trích ra scratch, chỉ đọc `readelf` |
| `oplus-services.jar` | nghi vấn `app_v2` parser | jadx đang chạy khi viết báo cáo |

## 4. Môi trường

- OpenJDK 21 (`/usr/lib/jvm/java-21-openjdk-amd64`), jadx 1.5.7, apktool 3.0.3, baksmali 3.0.10, binutils 2.44 (`readelf`, `c++filt`).
- Scratch: `/workspace/analysis-out/phase-05-6b/` (dex, smali, jadx, res, renderkit, index, logs, scripts).
- Không ghi gì vào `dump/`; mọi file dẫn xuất nằm ngoài `dump/`.
