# Sửa lại các kết luận trước (C3, C4, ME-01/02) — trạng thái sau 05.6C

## C4 — "183 ms linear nằm dưới spring"

### Kết luận mới: có **ba** họ animation trùng tên, không phải một

| Họ resource | Bản thường | Bản `_low` | Ai chọn | Ai dùng |
|---|---|---|---|---|
| `oplus-framework-res` (`oplus_close_slide_exit_low`) | 350 ms | **183 ms** (0→50 % X, linear) | `OplusAnimationUtils.getPlatformAnimation` | `com.oplus.resolver.OplusResolverPinnedUtil` |
| `SystemUI` / `com.android.wm.shell.R.anim` | 350 ms (0→100 % X) | **280 ms** | `OplusAnimationController.getPlatformLevelAnimation` | `DefaultTransitionHandler` (đóng/mở app) |
| Launcher `CustomRectFSpringAnim` | không có duration | — | `ui.gdc.gdb()` | `SwipeToHomeAnimCreator`, `AppCloseAnimatorCreator` |

Bằng chứng mới (05.6C):

```java
// OplusAnimationController.getPlatformLevelAnimation(Context, int animResId)
int level = OplusPlatformLevelUtils.getPlatformAnimationLevel();
if (level == 1 || OplusShellLightOSTransition.OPLUS_FEATURE_WINDOW_ANIM_LOW_END_CONFIG) {
    if (sAnimMapLowEnd.containsKey(animResId)) return sAnimMapLowEnd.get(animResId);
}
return animResId;
```

`sAnimMapLowEnd` (dựng trong `initAnimMap()`):

| Anim gốc | → `_low` |
|---|---|
| `oplus_close_slide_enter` | `oplus_close_slide_enter_low` |
| `oplus_close_slide_exit` | `oplus_close_slide_exit_low` |
| `oplus_open_slide_enter` | `oplus_open_slide_enter_low` |
| `oplus_open_slide_exit` | `oplus_open_slide_exit_low` |

Trên RMX3943: `getPlatformAnimationLevel() == 1` (do `ro.oplus.lightos = true`) ⇒ **Shell dùng bản 280 ms**, không phải 350 ms.

### Verdict C4 (cập nhật)

| Nhánh | Verdict | Ghi chú |
|---|---|---|
| "183 ms linear là animation đóng app/Home" | **BÁC BỎ** (giữ nguyên từ 05.6B) | 183 ms chỉ thuộc `oplus-framework-res` → Resolver |
| "Shell đóng app dùng 350 ms" | **SAI trên máy này** | dùng 280 ms (`_low`) |
| "Có spring chồng lên slide" | **ĐÚNG về cơ chế, SAI về trạng thái** | `SpringSlideAnimationController` tồn tại nhưng bị `LIGHT_OS_ANIM_LEVEL` tắt |
| "250 ms MOVE_EASE" | **BÁC BỎ** (giữ nguyên) | MOVE_EASE dùng 340/550/650/700 ms ở Recents |

## C3 — zero-radius / smooth corner

Chưa thực hiện trong lượt này. Điểm vào đã xác định: `OplusAnimationController.getRoundedCornersIfNeed(...)`, `SpringSlideAnimationController.getSpringWindowCornerRadius(...)`. Cần đọc `OplusSmoothRoundedManager`, `RoundCornerUtil` (chưa tìm thấy lớp trong các dex đã quét — **có thể không tồn tại trên bản này**; phải xác nhận bằng `class_defs`).

## ME-01 — `app_v2.xml`

Giữ nguyên kết luận 05.6B (hằng số chết trong `OplusAppConfigManager` 1.0.12). Chưa kiểm tra đường quét thư mục `/etc/config/*.xml` có bao gồm `/my_stock/etc/config/app_v2.xml` hay không — **còn mở**.

## ME-02 — ghi đè `exported`

Giữ nguyên: không thấy trong `oplus-services.jar`. Chưa đọc `services.jar` (PMS) — **còn mở**.

## Bảng "đã sửa" so với 05.6B

| Mục | 05.6B | 05.6C |
|---|---|---|
| `ENABLE_SPRING_SLIDE_ANIM` | "không tồn tại" | **tồn tại ở Shell**, bị tắt bởi `LIGHT_OS_ANIM_LEVEL` |
| 183 ms | "thuộc Resolver" | giữ nguyên + phát hiện Shell có họ 350/280 ms riêng |
| Feature `windowanimaiton.light` | "chưa thấy nơi đọc" | **đọc ở `OplusShellLightOSTransition.IS_LIGHTOS`** |
| Spring Shell | "chưa biết" | `SpringSlideAnimationController` 350/1.0/1.3 |
