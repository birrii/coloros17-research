# Bàn giao 05.6D — ưu tiên nghiên cứu native/rendering

## 1. Trạng thái U3/U4/U5 (còn mở, đã thu hẹp)

| # | Câu hỏi | Trạng thái | Bằng chứng hiện có |
|---|---|---|---|
| U3 | Launcher có ghi transaction trong lúc vuốt vào Recents? | **Có ghi** (nhiều writer), **chưa** xác định writer nào cho leash app | 12 file trong `com/android/quickstep` tạo `SurfaceControl.Transaction` (`nb`, `v`, `e3`, `g3`, `m0`, `lb`, `e1`, `p1`, `RecentsActivity`, `LauncherBackAnimationController`, `util/gdb`, `ea`) |
| U4 | Khi nào chuyển từ live surface sang snapshot/thumbnail? | **chưa** | `RecentsTransitionHandler` có `mRecentTasksController`, `BubbleHelper`; chưa đọc luồng snapshot |
| U5 | Ai giữ finish callback? | **một phần** | `RecentsTransitionHandler.mFinishTransactionSupplier`, `mIRemoteTransitionFinishedCallback`; `Transitions.onTransitionReadyInner` nhận cả start và finish transaction |

## 2. Ưu tiên cho 05.6D (native/rendering)

| # | Đối tượng | Câu hỏi cụ thể | Đầu vào |
|---|---|---|---|
| N1 | `RenderEngine::blur(int, float, int, float, float)` trong `librenderkit.so` | 5 tham số nghĩa là gì; bán kính; số pass; kích thước FBO | `renderkit/librenderkit.so`, sha256 `1d1775f8…24e2` |
| N2 | `OneSixteenthKawaseBlurFilter::getFboScaleValue()` | hệ số 1/16 dùng thế nào; có phụ thuộc mức animation? | cùng file |
| N3 | `FastBlurFilter::blur(float, Texture2D*, float, float)` | khác `BlurFilter` ở đâu; điều kiện chọn | cùng file |
| N4 | `SharedTexture` + EGL fence | ai cấp texture cho SystemUI; đồng bộ ra sao | cùng file + client Binder của `BlurService` |
| N5 | Shader (GLSL) nhúng | kernel blur, số tap | cần Ghidra/strings trên `.so` |

## 3. Câu hỏi Java → native cần trả lời trước khi vào 05.6D

1. Ai gọi `BlurService` (Binder) từ SystemUI/Launcher? (chưa tìm thấy client trong 2 APK đã đọc)
2. Tham số nào được truyền từ `BlurUtils.isMaterialBlurJumpSupported` / `OplusBlurStartable` xuống native?
3. Blur có phụ thuộc `anim_level` / `IS_LIGHTOS` / `LIGHT_OS_ANIM_LEVEL` không?

## 4. Những gì 05.6D **không** cần làm lại

- Không cần dựng lại bảng spring Launcher (đã có, 05.6B + sửa P ở 05.6C).
- Không cần dựng lại phân cấp Shell (đã có: `LIGHT_OS_ANIM_LEVEL`, `IS_LIGHTOS`, 28 lớp).
- Không cần đoán 183/280/350 ms (đã truy đủ ba họ resource).

## 5. Rủi ro nếu bỏ qua

| Bỏ qua | Hậu quả cho Blurnie |
|---|---|
| N1/N2 | blur không khớp "flagship look"; có thể quá đắt trên MT6835 |
| N4 | race texture giữa SystemUI và app → nhấp nháy khi vuốt |
| U4 | chuyển live→snapshot sai thời điểm → "nhảy" hình khi vào Recents |

## 05.6C Part 2 — bổ sung bàn giao native

### Điểm vào Java → native đã xác định (mức tĩnh)

| Chuỗi Java | Biên giới | Ghi chú |
|---|---|---|
| `Material3ColorManager.getUxSn(Context,int,boolean,double,MaterialStyle)` | `com.oplus.materialsdk` (Java thuần trong APK) | **không** phải native; tính màu UX |
| `ViewBlurProxy(view, BlurConfig, StaticBlurManager, 0x18)` + `BlurTypePlatformStatic` | `librenderkit` / RenderEffect | cần 05.6D |
| `ScrimUtil.isWallpaperBlurDisable()` | `ro.oplus.4gb_device` + feature | không native |
| `OplusBlurStartable.start()` | service/blur engine | chưa đọc thân |
| `Blur.initBlur()` / `BlurTypeNon` | `com.oplus.blur` | chưa đọc |

### Lead RenderKit (giữ nguyên, chưa kiểm chứng)

- `RenderEngine::blur(int, float, int, float, float)`
- `OneSixteenthKawaseBlurFilter::getFboScaleValue()`
- `FastBlurFilter::blur(float, Texture2D*, float, float)`
- `SharedTexture` + EGL fence lifecycle

Phân biệt: `librenderkit.so` (RenderKit của OEM, dùng cho `ViewBlurProxy`) **khác** `RenderEngine` của compositor SurfaceFlinger. Không suy ra số pass, độ phân giải hay hiệu năng từ tên hàm.

### Vì sao bắt đầu ở `ViewBlurProxy` (không phải `RenderEngine::blur`)

Trên RMX3943 blur bị tắt ở **feature** (`gauss_blur_disabled`) và ở **prop** (`ro.oplus.display.disable.volume_blur=1`), nên gọi thẳng vào `RenderEngine::blur` sẽ không tái hiện được hành vi thật. `ViewBlurProxy` là nơi Java quyết định *có* gọi blur engine hay không (`BlurTypePlatformStatic`, `BlurConfig` với `QSBlurConfigProvider.getDefaultBlurRadius()`), nên nó là **ranh giới đúng** để 05.6D bắt đầu: xác định `BlurConfig` → JNI → `librenderkit`, rồi mới xuống filter.

### Câu hỏi chưa giải

1. `BlurConfig` truyền bán kính nào khi `isGaussBlurDisabled=true`?
2. `BlurTypePlatformStatic` có đọc screenshot tĩnh (nên vẫn "chạy" dù gauss tắt) hay không?
3. `system_material_stroke_enable=0` chặn stroke ở đâu (Java hay native)?

## 05.6C-3 — Knowledge delta và quy trình

Knowledge base: `BLURNIE-KNOWLEDGE-INDEX.json` + `BLURNIE-KNOWLEDGE-CHECKLIST.md` (184 mục).
Delta của phase này:

| Hành động | ID |
|---|---|
| Nâng lên `STATICALLY_VERIFIED` | SHL-13 (finish callbacks), GEO-04 (IS_LIGHTOS origin), GEO-05 (0x10000), BLR-05 (ViewBlurProxy) |
| Hạ xuống `PARTIALLY_UNDERSTOOD` | SHL-11 (per-frame writers — mở lại U3) |
| Mục mới thêm | CFG-14 (Group F), BLR-11 (Gaussian), GEO-06 (chuỗi getRoundedCornersIfNeed) |
| Sửa kết luận | U3: `p1` là lambda tổng hợp, `lb` là observer; C1: mệnh đề level-3-ngoài-keyguard đảo chiều |

Mọi phase sau phải chạy `python3 tools/blurnie_knowledge.py validate` trước khi commit.
