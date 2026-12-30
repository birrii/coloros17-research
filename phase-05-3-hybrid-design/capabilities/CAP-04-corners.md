# CAP-04 — Hợp đồng thiết kế khả năng: Window & Smooth Corner Geometry

> **Phán quyết (Verdict):** **`DEFER FOR SPECIFIC EVIDENCE`**  
> **Thiết bị / Firmware mục tiêu:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light` (`inherited report`).  
> **Phạm vi tài liệu:** Chỉ tài liệu thiết kế ngoại tuyến (§10). Giữ nguyên chính tả gốc OEM: **`oplus.software.windowanimaiton.light`**, **`HIGN_END`**.

> [!IMPORTANT]
> **`CAP-01` KHÔNG phụ thuộc vào `CAP-04`:** Không có cạnh phụ thuộc kỹ thuật nào chứng minh `CustomRectFSpringAnim` (`ta.gdx`/`ta.gdc`) yêu cầu thay đổi `OplusSmoothRoundedManager` hoặc `oplus.software.windowanimaiton.light` (`target static evidence`). Hai năng lực được đánh giá hoàn toàn độc lập.

---

## 1. Kiểm kê quyền sở hữu hình học (Geometry Ownership) trên `RMX3943`

| Chủ sở hữu / Phương thức | Artifact & SHA-256 | Cổng điều khiển | Loại hình học thực tế | Giá trị trên `RMX3943` (mức `3`/`4` → `1`) | Nhãn bằng chứng |
|---|---|---|---|---|---|
| **`OplusSmoothRoundedManager.SMOOTH_ON`** | `oplus-framework.jar` (`2a28d4af...6db7`) | `persist.sys.oplus.anim_level` (def `3`), `upgrade_anim_level` (def `3`), `DEFAULT_G1_WEIGHT != 2.0f` | **Thuật toán bo góc view/outline** (G2 superellipse) | `false` → **`true`** (ở `1`/`2`) | `target static evidence` (`F-3.3-06`) |
| **`RoundCornerUtil.isSmoothRoundRectOn()`** (`Hc.s()` ở plugin) | `SystemUI.apk` (`c4a87e39...261d`) / `SystemUIPlugin.apk` (`d65ee44f...66e9`) | Tương tự trên (+ `SDK_INT > 31`, COUI ver trên bản lịch sử) | **Thuật toán bo góc view/COUI** (G2) | `false` → **`true`** (ở `1`/`2`) | `target static evidence` (`F-3.1-09`) |
| **`OplusWindowAnimationManager.getWindowCornerRadius()`** | `oplus-services.jar` (`b22f50fa...298`) | **`oplus.software.windowanimaiton.light`** (`true`, `my_product/.../com.oplus.oplus-feature.xml:39`) | **Bán kính góc cửa sổ / transition surface trong WM** | **`0.0f`** (ở **mọi** mức `1`–`4`) | `target static evidence` (`F-3.3-08`) |
| **`TransitionAnimationExtImpl`** | `oplus-framework.jar` (`2a28d4af...6db7`) | **`oplus.software.windowanimaiton.light`** | **Tài nguyên XML bo góc transition** (`oplus_rounded_corners_anim_*`) | Tắt ở **mọi** mức `1`–`4` | `target static evidence` (`ws3.3-framework.md` §3.8) |
| **`InternalPopupWindowExtImpl.shouldUseSmoothCorner()`** | `oplus-framework.jar` (`2a28d4af...6db7`) | `persist.sys.oplus.anim_level > 3` (đọc động, **đảo chiều**) | **Thuật toán bo góc riêng cho popup window** | `false` (`1`–`3`) / **`true`** (`4`) | `target static evidence` (`ws3.3-framework.md` §3.7) |
| **`ViewSeamlessSpringConfigFactory`** | `oplus-framework.jar` (`2a28d4af...6db7`) | `persist.sys.oplus.anim_level` (đọc động) | **Cấu hình góc seamless transition** | `1`: `weight=2.7f, type=1`; `2`/`3`: không A+ | `target static evidence` (`ws3.3-framework.md` §3.6) |
| **`ui.gdc.gde()`** | `OplusLauncher.apk` (`5b18a289...1ff`) | `adaptive_smooth_animation && gdf(4)` | **Bán kính góc gesture / swipe / open / close** trong Launcher | Khác `0` (`1`–`3`) / **`0.0f`** (`4`) | `target static evidence` (`F-3.2-03`) |
| **`TileDeformOutlineProvider` / `CornerOutlineProvider`** | `SystemUI.apk` (`c4a87e39...261d`) | Không đọc `anim_level` / `qs_deform_enable` | **View outline** cho tile QS | Vô điều kiện | `target static evidence` (`F-3.1-13`) |

---

## 2. Phân biệt *thuật toán bo mượt* và *bán kính khác 0*

Không được đánh đồng hai khái niệm khác nhau có tên gọi tương tự (`design requirement` / `target static evidence`):
1. **Thuật toán bo góc mượt (`SMOOTH_ON` / `isSmoothRoundRectOn()`):** Quyết định hình dạng đường cong (G2 superellipse so với cung tròn G1 tiêu chuẩn) bên trong view/outline. Giá trị này có thể **`true`** ngay cả khi cửa sổ WM không có bán kính bo.
2. **Bán kính góc hiệu dụng (`getWindowCornerRadius()` / `ui.gdc.gde()`):** Quyết định cửa sổ/leash transition có được cắt góc hay vuông `0.0f`. Trên `RMX3943`, `oplus.software.windowanimaiton.light=true` ép bán kính này bằng **`0.0f`** ở mọi tier (`target static evidence`).
3. **Phạm vi tách biệt của `InternalPopupWindowExtImpl.shouldUseSmoothCorner()`:** Kiểm tra `anim_level > 3` (đọc động, **chỉ bật ở mức `4`**), ngược chiều hoàn toàn với `OplusSmoothRoundedManager` (`< 3`). Chưa có bằng chứng giải thích chủ đích thiết kế của phép đảo chiều này (`unknown`).

---

## 3. Bản đồ không gian tọa độ & quyền sở hữu qua một transition

```text
[App View / COUI Outline]  --(OplusSmoothRoundedManager / RoundCornerUtil)-->  G2 curve (không gian view, px/dp)
                                         (không đồng bộ tự động!)
[Launcher Gesture Leash]   --(ui.gdc.gde(), CustomRectFSpringAnim radius)---->  Leash crop/radius (không gian màn hình)
                                         (không đồng bộ tự động!)
[WM Window / Rotation]     --(OplusWindowAnimationManager, windowanimaiton.light)--> 0.0f (vuông, tắt rounded_corners_anim)
                                         (không có hợp đồng handoff!)
[Task Snapshot / Popup]    --(InternalPopupWindowExtImpl > 3)----------------->  UNKNOWN scale/crop/radius đồng bộ
```

- **Đơn vị bán kính, tỷ lệ (scale) & vùng cắt (crop) tại điểm bàn giao (handoff):** **`UNKNOWN`** cho task snapshot và leash scale giữa `OplusLauncher` và `system_server` (`unknown` — cần bytecode đầy đủ của `OplusWindowAnimationManager` và `RectTransformHelper`).

---

## 4. So sánh 4 phương án hình học

| Phương án | Hành vi góc App / View | Hành vi góc WM Window | Rủi ro thị giác & kiến trúc | Khả thi cô lập |
|---|---|---|---|---|
| **Stock (`anim_level=3`/`4`)** | G2 OFF (`SMOOTH_ON=false`) | `0.0f` (vuông) | Nhất quán (đều không bo G2 trên transition) | Có (`PRESERVE STOCK`) |
| **Một phía (`anim_level=1`/`2` hoặc chỉ bật `SMOOTH_ON`)** | G2 ON | `0.0f` (vuông) | **Mâu thuẫn `C3`**: radius pop, lộ góc vuông khi mở/đóng/xoay, lệch với snapshot | **Không đạt** (vi phạm tính nhất quán) |
| **Điều phối cục bộ đồng bộ cả hai phía (CAP-04 mục tiêu)** | G2 ON trong đúng transition | Bán kính khớp trong đúng transition | Cần cơ chế đồng bộ **cross-process** giữa `OplusLauncher`/`App` và `system_server` (WM), **không** tắt `oplus.software.windowanimaiton.light` toàn cục | **Chưa có cơ chế được chứng minh** |
| **Một đầu không sẵn sàng / stale** | Đầu A giữ góc bo, đầu B giữ `0.0f` (hoặc cache cũ sau restart) | Lệch hình học | Double clipping, giật góc vuông giữa chừng animation | Cần fallback an toàn về `0.0f`/stock |

---

## 5. Phán quyết & Lý do hoãn

- **Phán quyết cuối cùng cho `CAP-04`:** **`DEFER FOR SPECIFIC EVIDENCE`**
- **Bằng chứng mạnh nhất chống lại `PROCEED TO DETAILED DESIGN`:**
  1. Để gỡ `0.0f` trong `OplusWindowAnimationManager`, nhánh mã hiện biết chỉ kiểm tra feature toàn cục **`oplus.software.windowanimaiton.light`** (`target static evidence` — `F-3.3-08`). Việc tắt feature này còn kéo theo đổi **rotation animation** (`getLightScreenRotationAnimations()`), **back-color**, **`useOplusCustomScreenRotateAnimation()`** và **`TransitionAnimationExtImpl`** trên mọi cửa sổ — vi phạm yêu cầu cô lập một transition.
  2. Chưa có bằng chứng về **cơ chế đồng bộ hình học cross-process** (hoặc đơn vị tọa độ/scale/crop bàn giao) giữa view outline, Launcher leash và WM window surface; đồng thời lý do đảo chiều của `InternalPopupWindowExtImpl.shouldUseSmoothCorner()` vẫn là `unknown`.
- **Quan sát / artifact đầu tiên có thể đảo ngược phán quyết:** Trích xuất bytecode đầy đủ của `OplusWindowAnimationManager`, `TransitionAnimationExtImpl`, `RectTransformHelper` và đường bàn giao snapshot/leash để xác minh có tồn tại **cổng per-transition cục bộ** không đụng tới `oplus.software.windowanimaiton.light` toàn cục hay không.
