# 05.6B / 05 — `librenderkit.so`: những gì đọc được từ file

## 1. Danh tính

| Trường | Giá trị |
|---|---|
| Nguồn | `dump/system_ext__BlurService.apk` → `lib/arm64-v8a/librenderkit.so` (STORED, không nén) |
| Kích thước | 858.424 byte |
| SHA-256 | `1d1775f8fb25afd6a9e9300ba486cad9d57ab9cc26191cea8a6eda8e733024e2` |
| ELF | 64-bit, AArch64, `ET_DYN`, SONAME `librenderkit.so` |
| Bảng ký hiệu | `.dynsym` còn (2.292 mục); `.symtab`/debug **đã strip** |
| Export | 967 `FUNC GLOBAL` + 652 `FUNC WEAK` |

Phụ thuộc (`DT_NEEDED`): `libGLESv2.so`, `libEGL.so`, `libandroid.so`, `libjnigraphics.so`, `liblog.so`, `libm.so`, `libdl.so`, `libc.so`. Không có `libc++_shared.so` ⇒ libc++ liên kết tĩnh.

## 2. Lớp nghiệp vụ nhìn thấy được

| Ký hiệu (demangle) | Ý nghĩa |
|---|---|
| `RenderEngine::blur(int, float, int, float, float)` | điểm vào blur chính (5 tham số: có thể là texture id, radius, iterations, alpha, scale) |
| `RenderEngine::setBackground(int)`, `RenderEngine::nativeCreate/ChangeSize` | JNI `org.vfx.renderkit.RenderEngine` |
| `BlurFilter::BlurFilter()`, `FastBlurFilter::blur(float, Texture2D*, float, float)` | hai bộ lọc |
| `OneSixteenthKawaseBlurFilter::getFboScaleValue()` | biến thể Kawase, tên gợi ý hệ số 1/16 |
| `Texture`, `Texture2D`, `SharedTexture` (`Make`, `createEGLFence`, `waitEGLFence`, `bindTexture`) | quản lý texture + đồng bộ EGL fence |
| `Framebuffer::getAttachTexture(int)`, `Shader::Shader(std::string, uint)` | FBO và shader |
| `Java_org_vfx_renderkit_*` | cầu JNI cho `BlurService` |

Import đồ hoạ (một phần): `glGenFramebuffers`, `glBindFramebuffer`, `glBlitFramebuffer`-family, `glTexImage2D`, `glTexParameteri`, `glUniform1f/2fv/Matrix4fv`, `eglGetProcAddress`, `eglGetError`…

Toàn bộ 181 ký hiệu liên quan: `evidence/renderkit/renderkit_symbols.csv`.

## 3. Kết luận có/không

| Câu hỏi | Trả lời | Cơ sở |
|---|---|---|
| RenderKit có phải engine spring/vật lý? | **Không.** Không có ký hiệu `Spring`, `Physics`, `Dynamics` | quét 2.292 ký hiệu |
| Có phải engine blur GPU? | **Có** (EGL/GLES + FBO + shader + Kawase) | `DT_NEEDED` + lớp `*BlurFilter` |
| Biết bán kính / số vòng lặp blur? | **Không** từ ký hiệu; phải dịch ngược `RenderEngine::blur` | cần Ghidra |
| Có trong đường đi Home/Recents? | **Chưa chứng minh.** `BlurService` là APK riêng (system_ext), giao tiếp qua Binder | chưa đọc client |

## 4. Vì sao không kết luận thêm

Bán kính blur, số pass, kích thước FBO… là **hằng số trong thân hàm**, không nằm ở bảng ký hiệu. Muốn có phải:
1. `ghidra` (đã có, 12.2) load `librenderkit.so`, tìm `RenderEngine::blur`, đọc hằng số;
2. hoặc chạy `BlurService` trên máy và đọc log (`adb logcat -s BlurService`), nhưng pha này **không chạy lệnh trên máy**.

Ghi rõ: mọi con số blur cụ thể trong báo cáo này **không** được suy ra từ tên ký hiệu.
