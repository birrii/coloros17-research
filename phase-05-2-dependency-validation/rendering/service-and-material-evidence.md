# Bằng chứng Dịch vụ Blur & Vật liệu COUI (Phase 05.2)

> **Phạm vi & Nguồn:** Báo cáo chỉ đọc (offline), tổng hợp và kiểm toán lại từ Phase 03 (`ws3.1-systemui.md`, `ws3.2-launcher.md`, `ws3.3-framework.md`, `ws3.4-material-graphics.md`, `ws3.5-overlays-config.md`, `ws3.6-reconciliation.md`, `native-analysis/surfaceflinger-and-renderengine.md`, `research.db`) và Phase 04 (`findings.md`, `evidence-log.md`). APK/JAR gốc của `RMX3943` không được check-in vào repo; mọi nhãn kiểm định đều giữ nguyên mức độ tin cậy gốc kèm verdict rà soát độc lập (`CONFIRMED` / `NARROWED` / `CONTRADICTED` / `UNRESOLVED`). Tên gốc OEM được bảo toàn: `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Sơ đồ phân nhánh các đường dẫn Blur thay thế

```mermaid
flowchart TD
    UI["Yêu cầu hiệu ứng nền / vật liệu"] --> PA["Path A: HWUI Backdrop RenderEffect<br/>RenderNode.setBackgroundRenderEffect()"]
    UI --> PB["Path B: Offscreen IPC BlurService<br/>BlurDrawableManager -> com.oplus.BlurService"]
    UI --> PC["Path C: SurfaceFlinger Compositor Blur<br/>OplusBlurManager.setBackgroundBlurRadius()"]
    UI --> PD["Path D: OPlus Hardware Material Nodes<br/>OplusMaterialUtil -> RenderNode.setOplusMaterial*"]

    PA -->|"anim_level <= 2 (framework.jar:748)"| HWUI["libhwui.so / liboplushwui_jni.so<br/>(KHÔNG có gate anim_level native)"]
    PB -->|"OplusBlurStartable -> Blur.initBlur()"| GATE_SYS{"com.android.systemui.<br/>gauss_blur_disabled == true?"}
    GATE_SYS -->|"Có (RMX3943 _id=50)"| SKIP["Bỏ qua init -> BlurTypeNon"]
    GATE_SYS -->|"Không (đã xóa row ở S1b)"| BIND{"com.oplus.blur<br/>có trong PackageManager?"}
    BIND -->|"Không (app_v2.xml:20 memory=4,6,8)"| FAIL["bindService success=false"]
    BIND -.->|"Nếu priv-app được cài"| RK["BlurService.apk + librenderkit.so<br/>(Kawase 1/16 -> HardwareBuffer + AGSL)"]

    PC --> SF_GATE{"ro.surface_flinger.<br/>supports_background_blur == 1?"}
    SF_GATE -->|"Có (RMX3943 = 1)"| RE["librenderengineextimpl.so<br/>(BlurGenerator, AcrylicFilter, MaterialFilter)"]
    PC -.->|"Lưu ý: client check độc lập"| FW_DENY["OplusBlurViewUtils.isSupportBlur()<br/>= false (ro.oplus.gaussianlevel=1)"]

    PD --> COUI["COUIMaterialStateManager<br/>(1 <= anim_level < 3)"]
    COUI -->|"MATERIAL_BLUR_ENABLE = true"| HWUI
    COUI -->|"texture_effect.Enable = false<br/>stroke_enable = 0"| OFF_DECOR["Tắt spotlight (flag 4)<br/>& caustic shadow (flag 8)"]
```

*(Nét liền `-->`: đường dẫn có bằng chứng tĩnh/runtime trực tiếp trong Phase 03/04. Nét đứt `-.->`: giả định/nhánh có điều kiện hoặc xung đột kiểm tra độc lập.)*

---

## 2. Kiểm toán từng mắt xích code trọng yếu (§10)

| Symbol / API | Chủ sở hữu & Vị trí | Logic / Hành vi xác minh | Tác động & Verdict Phase 05.2 | Loại bằng chứng |
|---|---|---|---|---|
| `OplusBlurStartable.start()` | `SystemUI.apk` (`com.oplus.systemui.blur.OplusBlurStartable`) | Bỏ qua `Blur.initBlur(context)` nếu `GaussBlurUtils.isGaussBlurDisabled()` (`true` trên RMX3943 do `com.android.systemui.gauss_blur_disabled`) HOẶC `(isLowGaussianLevel && !isLightOsGaussianLevel)`. | `CONFIRMED` — Cổng client đầu tiên chặn Path B trong SystemUI. | `target static code` + `archived target runtime` (`S1b–S1d`) |
| `Blur.initBlur(context)` | `SystemUI.apk` (gọi từ `OplusBlurStartable.start()`) | Khởi tạo `BlurDrawableManager.init()` → `ServiceConnector.bindService(Intent { act=com.oplus.BlurService pkg=com.oplus.blur })`. | `CONFIRMED` — Chỉ phụ thuộc `com.oplus.blur` (Path B). Khi xóa row `_id=50` ở `S1b` (anim_level=3) và restart SystemUI, log ghi `BlurApp_1.0.49-ServiceConnector: [bindService] success=false`. | `archived target runtime` (`S1d`, `S1f`) |
| `ScrimControllerExImp.refreshBehindDrawable()` | `SystemUI.apk` (`com.oplus.systemui.statusbar.phone.ScrimControllerExImp`) | Chỉ gắn `WallpaperBlurDrawable` khi `!isWallpaperBlurDisable() && ScrimUtil.isLowGaussianLevel(ctx)` (`3`/`4`). Ở `1`/`2` gỡ `WallpaperBlurDrawable`, gắn `AutoBlurDrawable` rồi `adjudgeScrimBehindBlurType()` ép `BlurTypeNon.INSTANCE` vì `isGaussBlurDisabled()==true`. | `CONFIRMED` — Phân tách rõ hành vi tier `3` (còn `WallpaperBlurDrawable`) vs tier `1`/`2` (mất nền blur). | `target static code` (`F-3.1-07`) |
| `BlurTypeNon` | `SystemUI.apk` (`ViewBlurManager.decideBlurType()`, `ScrimControllerExImp`) | Trả về `BlurTypeNon` trên shade ở `anim_level` `1`/`2`/`4`; chỉ trả `BlurTypeBlendWallpaper` trên shade ở `3`. | `CONFIRMED` — Lưu ý: `BlurTypeNon` không chứng minh GPU không hỗ trợ blur, mà là kết quả của gate chính sách `gauss_blur_disabled` và tier `4`. | `target static code` (`F-3.1-03`) |
| `NotificationMaterialColorExImpl.Companion.isSupported(Context)` | `SystemUI.apk` (`NotificationMaterialColorExImpl.java:278-284`) | `if (GaussBlurUtils.isGaussBlurDisabled()) return false; return !ScrimControllerEx.isThirdTheme && ScrimUtil.isMiddleOrHighAnimLevel(context);` | `CONFIRMED` — Luôn `false` trên RMX3943 ở mọi tier (1–4) khi còn row `_id=50`. | `target static code` (`F-3.1-11`) |
| `NO_BLUR_DARK` / `NO_BLUR_LIGHT` | `SystemUI.apk` (`NotificationBlurMode` enum) | Khi `isRegionB \|\| !NotificationMaterialColorExImpl.isSupported(ctx)` thì ghim vào `NO_BLUR_DARK` / `NO_BLUR_LIGHT`. Các nhánh `WALLPAPER_A/B`, `SHADE_DARK/LIGHT` thành dead code khi `gauss_blur_disabled=true`. | `CONFIRMED` — Cho thấy nhánh *mode* thông báo đã rơi về NO_BLUR, nhưng `MaterialColorManager` lại có nhánh *fill* riêng ghi `0` (trong suốt)! | `target static code` (`ws3.1-systemui.md` §4.1) |
| `WallpaperBlurDrawable` | `SystemUI.apk` (`requireWallpaperBlurDrawableForView`) | Dùng ở `ScrimControllerExImp` khi `isLowGaussianLevel()` (`3`/`4`). Độc lập với `com.oplus.blur` (không cần `BlurService` sống). | `NARROWED` — Chỉ giải thích lớp lót behind-scrim ở tier `3`/`4`. Không thể dùng làm fallback ở `1`/`2` nếu `ScrimControllerExImp` đã gỡ nó. | `target static code` (`ws3.1-systemui.md` §2) |
| `OplusBlurViewUtils.isSupportBlur()` | `oplus-services.jar` (`com.android.server.wm.floathandle.OplusBlurViewUtils`) | Kết hợp `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` và `getGaussianLevelSupport()` (`OplusPlatformLevelUtils.getPlatformGaussianLevel() != 1`). Do `ro.oplus.gaussianlevel=1`, luôn trả `false` ở mọi `anim_level`. | `CONFIRMED` — Gate deny phía framework/client, **không** phải giới hạn của `librenderengineextimpl.so`. | `target static code` (`F-3.3-07`) |
| `BlurUtils.isMaterialBlurJumpSupported` | Tham chiếu từ Launcher `RenderEffectManager.isUniRenderOpen()` | Không có thân hàm/bytecode trong báo cáo Phase 03 hay repo hiện tại. | `UNRESOLVED` — Cần APK `SystemUI.apk` / `framework.jar` gốc để đọc thân hàm. | `model prediction` / thiếu artifact |
| `MATERIAL_BLUR_ENABLE` | `COUIMaterialStateManager` (`SystemUI`, `UXDesign`, `ColorfulEngine`, `OplusLauncher`, `SystemUIPlugin`) | `!z && Settings.System.getInt(cr, "system_material_blur_enable", 0) == 1`, CHỈ chạy khi `!isLowAnimationLevel()` (`1 <= anim_level < 3`). Trên RMX3943 `system_material_blur_enable=1`, nên `true` ở `1`/`2` và không được tính (`false`) ở `3`/`4`. | `CONFIRMED` — Độc lập với `MATERIAL_FEATURE_ENABLE` (`ws3.6` R3). | `target static code` (`F-3.5-01`, `ws3.5` §2) |
| COUI flag `4` (spotlight) & flag `8` (caustic shadow) | `COUIMaterialStateManager` (`ws3.5-overlays-config.md` §2, `ws3.6` R3) | **Flag 4 (spotlight)** = `MATERIAL_BLUR_ENABLE && MATERIAL_FEATURE_ENABLE`. **Flag 8 (caustic shadow)** = `MATERIAL_STROKE_ENABLE && MATERIAL_FEATURE_ENABLE`. | `NARROWED` — Trên RMX3943 cả hai đều `false`, **nhưng vì 2 lý do độc lập**: `MATERIAL_FEATURE_ENABLE=false` (`texture_effect.Enable` chưa khai báo) tắt cả 4 và 8, còn `system_material_stroke_enable=0` tự tắt riêng flag 8! | `target static code` (`ws3.5` §2) |
| `com.oplus.appcompat.texture_effect.Enable` | `AppFeatureProvider` (chưa khai báo trên RMX3943; `content query` trả rỗng ở `S0.2b`) | Đọc với default `false` tại 5 APK (`SystemUI`, `SystemUIPlugin`, `ColorfulEngine`, `UXDesign`, `OplusLauncher`). Chỉ ảnh hưởng `MATERIAL_FEATURE_ENABLE` (spotlight/caustic) và 3 consumer SystemUI (`VolumeMaterialCapability`, `OplusQsBaseMediaPanelView`, `OplusMediaViewPagerAdapter`). | `CONFIRMED` — **Không** chặn toàn bộ material stack; chỉ chặn lớp trang trí/hiệu ứng ánh sáng. | `target configuration` + `target static code` + `archived target runtime` (`S0.2b`) |

---

## 3. Phân biệt 6 cơ chế blur / hậu kỳ độc lập

| Cơ chế | Định nghĩa kỹ thuật | API / Thành phần | Phụ thuộc `com.oplus.blur`? | Trạng thái trên RMX3943 |
|---|---|---|---|---|
| 1. **Compositor background blur** | Compositor (SF) làm mờ các layer phía sau trực tiếp bằng GPU khi ghép khung hình | `SurfaceControl.Transaction.setBackgroundBlurRadius` → `surfaceflinger` / `librenderengineextimpl.so` (`BlurGenerator`, `AcrylicFilter`, `MaterialFilter`) | **Không** | Engine có sẵn (`ro.surface_flinger.supports_background_blur=1`), nhưng không layer nào đang yêu cầu ở baseline (`anim_level=3`). |
| 2. **Blur regions** | Vùng mờ hình chữ nhật/bo góc truyền cho SF per-layer | `SurfaceControl.Transaction.setBlurRegions` (AOSP API chuẩn) | **Không** | Không có trace riêng trong Phase 03/04 (`UNRESOLVED` mức sử dụng của ColorOS 17 trên RMX3943). |
| 3. **App-side effects (HWUI / AGSL / Material Nodes)** | View làm mờ backdrop trong tiến trình app/SystemUI | Path A (`RenderNode.setBackgroundRenderEffect` → `libhwui.so`) & Path D (`OplusMaterialUtil` → `RenderNode.setOplusMaterial*`) | **Không** | Gate Java (`anim_level <= 2`); native `libhwui.so` không có check `anim_level`/`gaussianlevel`. |
| 4. **Cached snapshots / static blur** | Ảnh chụp/mờ tĩnh (`OplusStaticBlurView`, `WallpaperBlurDrawable`, CPU `libgaussgraphic.so`) | `OplusStaticBlurView`, `WallpaperBlurDrawable`, `com.oplus.launcher.graphic.GaussianBlur` | **Không** | `OplusStaticBlurView` chạy ở `2`/`3`/`4`; `WallpaperBlurDrawable` chạy ở `3`/`4`. |
| 5. **Wallpaper processing** | Hiệu ứng blur/zoom của app wallpaper | `com.oplus.wallpapers.wallpaper_blur = int:0`, `isDisableWallPaperZoomOut()` (`light_weight_os`) | **Không** | Đã tắt bằng cấu hình `my_product`/`my_stock`. |
| 6. **Proprietary service output (`BlurService`)** | Dịch vụ riêng chụp `ScreenCapture` → Kawase 1/16 GLES (`librenderkit.so`) → trả `HardwareBuffer` qua IPC cho AGSL `ContinuousBlurDrawable` | `system_ext__BlurService.apk` (`com.oplus.blur`, `c.v`, `c.d0`, `librenderkit.so`) | **Có (bắt buộc)** | **Chết** vì `/my_stock/etc/config/app_v2.xml:20` `<disable pkg="com.oplus.blur" priority="10" memory="4,6,8"/>`. |

> **Lưu ý về "Liquid Acrylic":** Đây là thuật ngữ marketing/sản phẩm. Không tồn tại class `Acrylic`, `LiquidAcrylic`, hay `OplusControlCenter` trong `SystemUI.apk` (ripgrep = 0 hit). Thực thể kỹ thuật gần nhất là chuỗi `COUIMaterialEffect` / `COUIMaterialBlurEffect` / `AcrylicFilter` (`librenderengineextimpl.so`).

---

## 4. Kiểm toán nghiêm ngặt snapshot Phase 04 `160/160 backgroundBlurRadius=0`

Từ `phase-04-runtime/evidence-log.md` (`S0.2` & `S1d`):
- **Thời điểm chụp:**
  - `S0.2`: Baseline read-only **ở `persist.sys.oplus.anim_level = 3`**, `gauss_blur_disabled` row `_id=50` còn nguyên.
  - `S1d`: Sau khi xóa row `_id=50` và `killall com.android.systemui`, **VẪN ở `persist.sys.oplus.anim_level = 3`**.
- **Trạng thái cảnh/màn hình (visible surfaces):** **Không được ghi lại** (không rõ đang ở màn hình Home, Shade mở, Lockscreen hay App).
- **Trường đã lọc:** Chỉ `grep -oE 'backgroundBlurRadius=[0-9]+'` trong `dumpsys SurfaceFlinger` — **không** kiểm tra `blurRegions`, `RenderEffect`, `HardwareBuffer` từ `ContinuousBlurDrawable`, hay `OplusMaterial` nodes.
- **Kết luận ĐƯỢC phép rút ra:** Tại thời điểm `S0.2` và `S1d` (đều ở `anim_level = 3`), không có layer nào gửi `backgroundBlurRadius > 0` tới SurfaceFlinger, và `com.oplus.blur` không chạy.
- **Kết luận KHÔNG ĐƯỢC phép rút ra:** Không được suy ra (a) GPU/phần cứng MT6835 không đủ khả năng render blur, (b) mọi đường dẫn blur đều phụ thuộc `com.oplus.blur`, hay (c) kết quả ở `anim_level = 1` cũng chắc chắn là `160/160 = 0` khi Path C (`OplusDepthController` / `VolumeMaterialCapability`) chưa từng được đo ở `anim_level = 1`!
