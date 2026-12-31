# C3 — Hình học bán kính: từ cổng cấu hình đến surface

Trạng thái: **STATICALLY_VERIFIED** ở mức chuỗi quyết định; **chưa** có bằng chứng frame.

## 1. Chuỗi gọi đầy đủ

```
DefaultTransitionHandler.smali:5473
  -> AdaptiveSmoothShellAnimManager.getRoundedCornersIfNeed(TransitionInfo, int, int, boolean, Animation, AnimationOptions)   [dòng 1924]
     -> OplusAnimationController.getRoundedCornersIfNeed(...)                                                                  [dòng 5533]
        -> isAllowLightOSCornerRadius(info)   = (getFlags(info) & 0x10000) != 0
        -> getWindowCornerRadius(allowLightOs) -> float
```

## 2. Nguồn của `IS_LIGHTOS`

```java
// OplusShellLightOSTransition.<clinit>
IS_LIGHTOS = OplusFeatureConfigManager.getInstance()
                .hasFeature("oplus.software.windowanimaiton.light");   // giữ nguyên lỗi chính tả OEM
OPLUS_FEATURE_WINDOW_ANIM_LOW_END_CONFIG = hasFeature("oplus.software.windowanimaiton.low.end.config");
```

Thiết bị: `com.oplus.oplus-feature.xml:39` khai báo `oplus.software.windowanimaiton.light` ⇒ **IS_LIGHTOS = true**.

## 3. Cờ `0x10000`

| Điểm | Kết quả |
|---|---|
| Định nghĩa | `OplusAnimationController.FLAG_ALLOW_LIGHTOS_CORNER_RADIUS = 0x10000` |
| Nơi OR cờ vào transition flags | **không có** trong 9 DEX SystemUI (grep `const/high16 x, 0x10000` chỉ khớp chỗ *đọc* ở dòng 2049 và hai chỗ không liên quan trong `DragToDesktopTransitionHandler`) |
| Hệ quả | `isAllowLightOSCornerRadius` = **false** với mọi transition thông thường |

## 4. Đường ra của hàm

```java
float r = getWindowCornerRadius(allowLightOs);
if (allowLightOs && r > 0f) animation.setHasRoundedCorners(true);

if (animation.hasRoundedCorners()) return r;      // chỉ khi cờ 0x10000 có
if (animation instanceof AlphaAnimation) return 0f;
if (animation instanceof AnimationSet && size==1 && get(0) instanceof AlphaAnimation) return 0f;

if (IS_LIGHTOS) {                                  // true trên RMX3943
    if (p3 == 3 && p4) goto keep;
    return 0f;                                     // ← mặc định của máy này
}
// nhánh non-LightOS: p2 trong [1..5] ...
```

## 5. Ba việc khác nhau (phân biệt rõ)

| Việc | Ai làm | Trạng thái |
|---|---|---|
| **Trả** 0 cho caller | `getRoundedCornersIfNeed` | đã xác minh |
| **Ghi** `setCornerRadius(leash, 0f)` | `AdaptiveSmoothShellAnimManager` khi dựng animation | **chưa đọc thân** (dòng 1924-1940) |
| **Không ghi gì** (giữ bán kính cũ) | cũng có thể, nếu caller bỏ qua giá trị 0 | **chưa xác định** |

## 6. Verdict theo ngữ cảnh

| Ngữ cảnh | Bán kính | Cơ sở |
|---|---|---|
| Home (mở/đóng app) | **0** | IS_LIGHTOS=true, cờ 0x10000 vắng |
| Recents | **0** | cùng nhánh |
| Mở app thường | **0** | cùng nhánh |
| Đóng app thường | **0** | cùng nhánh |
| Rotation | **chưa xác định** | dùng TransitionInfo khác |

## 7. `p3` và `p4` là gì?

Chưa xác định. `p3 == 3` xuất hiện như ngoại lệ duy nhất giữ bán kính. Cần đọc `AdaptiveSmoothShellAnimManager:1924` để biết caller truyền gì. **Không suy đoán.**

## 8. Quan hệ với smooth corner (squircle)

Hai lớp độc lập trên cùng một đầu ra:

| Lớp | Trạng thái trên máy | Tác động |
|---|---|---|
| `OplusSmoothRoundedManager.SMOOTH_ON` | **false** (mức 3) | tắt thuật toán squircle |
| `getRoundedCornersIfNeed` | trả **0** | tắt bán kính trên leash |

Kể cả khi bật squircle, nhánh LightOS vẫn trả 0 ⇒ bán kính vẫn mất. Đây **không** phải cùng một nguyên nhân.

## 9. Điều kiện để tuyên bố C3 "xác nhận vận hành"

Cần một frame/ảnh cho thấy góc vuông trên leash trong khi cấu hình yêu cầu bo. Hiện chỉ có **suy luận tĩnh**. Không tuyên bố xác nhận vận hành.
