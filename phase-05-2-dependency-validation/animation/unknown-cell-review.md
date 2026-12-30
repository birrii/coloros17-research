# Rà soát độc lập các ô `UNKNOWN` trong bảng chân trị animation

**Thiết bị / Firmware mục tiêu:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`  
**Phase:** 05.2 — Dependency Resolution & Capability Validation (chỉ phân tích tĩnh ngoại tuyến, không chạm thiết bị)  
**Nguồn đối chiếu:** [`truth-table.md`](../../phase-05-lightos-architecture/animation/truth-table.md), [`truth-table-delta.csv`](truth-table-delta.csv), `phase-03-static-reverse-engineering/evidence.jsonl`, `ws3.1-systemui.md`, `ws3.2-launcher.md`, `ws3.3-framework.md`.

> [!IMPORTANT]
> **Phát hiện lệch số đếm ở Phase 05.1:** Phần tóm tắt §3 của `phase-05-lightos-architecture/animation/truth-table.md` ghi có **`21` ô `UNKNOWN`**, nhưng khi phân tích tự động trực tiếp **43 hàng × 8 cột = 344 ô**, thực tế có **`23` ô chứa nhãn `UNKNOWN`**. Hai ô bị sót trong con số tóm tắt là hai ô có `UNKNOWN` nằm trong ngoặc đơn:
> 1. `TT-14__missing_empty_invalid` (`Capsule util a()/b()` — có nội dung `b()=false` **tự mâu thuẫn** với ghi chú `UNKNOWN if -1 <= 2 triggers b()`).
> 2. `TT-15__2` (`SpringOverScroller` `C0604um` — có `L=3.8, M=3.4` nhưng `N=UNKNOWN`).

---

## 1. Tổng hợp kết quả rà soát (toàn bộ 344 ô & 23 ô có `UNKNOWN`)

| Verdict (`review_verdict`) | Số ô trên 344 | Ý nghĩa |
|---|---:|---|
| **`CONFIRMED`** | **287** | Khớp trực tiếp với predicate smali/Java đã xác minh trong kho bằng chứng Phase 03–04 |
| **`NARROWED`** | **34** | Giá trị gốc đúng theo giả định ngầm nhưng có **chắc chắn quá mức** (phụ thuộc biến companion chưa xác minh runtime/ColorOS 17) |
| **`UNRESOLVED`** | **22** | Chưa đủ bytecode smali hoặc nhánh fallback để chốt giá trị |
| **`CONTRADICTED`** | **1** | Ô gốc tự mâu thuẫn (`TT-14__missing_empty_invalid`) |
| **Tổng cộng** | **344** | `43` hàng consumer × `8` trạng thái đầu vào (`missing_empty_invalid`, `lt_0`, `0`, `1`, `2`, `3`, `4`, `gt_4`) |

Trong **`23` ô chứa token `UNKNOWN`** (bao gồm cả `21` ô chính thức và `2` ô ngoặc đơn bị sót):
- **Đã giải quyết dứt điểm (`resolved`):** **`0 / 23`** (không có APK/JAR thô của `RMX3943` trong repo để trích xuất thêm smali ngoài các đoạn Phase 03 đã lưu).
- **Thu hẹp / làm rõ nguyên nhân (`narrowed` về chẩn đoán):** **`0` đổi giá trị**, nhưng **cả `23` đều được giữ mở tường minh** (`22 UNRESOLVED` + `1 CONTRADICTED`), không bị suy diễn thành giả thiết chắc chắn.

---

## 2. Rà soát chi tiết từng ô trong 23 ô `UNKNOWN`

*(Giữ nguyên toàn bộ `21` ô chính của Phase 05.1 + bổ sung `2` ô ngoặc đơn bị sót, đánh dấu rõ `(*)`.)*

| # | Cell ID | Consumer | Trạng thái | Giá trị gốc (Phase 05.1) | Predicate | Đầu vào / bằng chứng còn thiếu | Verdict mới | Bằng chứng đối chiếu | Bất định còn lại |
|---:|---|---|---|---|---|---|---|---|---|
| 1 | `TT-13__0` | `VolumeMaterialCapability.resolve()` | `0` | `` `paintBackend=PLATFORM`? `UNKNOWN` (`isMid/isHigh` both false → `baseEffectOk=false`, `blurDisabled=false`) `` | `blurDisabled=(isLow && !volDynBlur)||superSave; baseEffectOk=z&&(mid||high)&&!superSave; backend=blurDisabled?SOLID:(platform?PLATFORM:VIEW_ROOT)` | Bytecode smali đầy đủ của điều kiện `z5` (chọn `PLATFORM` vs `VIEW_ROOT`) khi `isMid=false, isHigh=false, isLow=false` | `UNRESOLVED` | `F-3.5-04`, `ws3.5-overlays-config.md` §5.1 | Không chắc `z5` trả `true` hay `false` tại giá trị bất thường `0` |
| 2 `(*)` | `TT-14__missing_empty_invalid` | `com.oplus.systemui.plugins.common.util.a` (`a()/b()`) | `missing_empty_invalid` | `` `a()=false`, `b()=false` (`UNKNOWN` if `-1 <= 2` triggers `b()` — smali check needed) `` | `v=getInt("debug.systemui.anim_level", getInt("persist.sys.oplus.anim_level", -1)); a(): v==1; b(): v<=2` | Bytecode smali của `b()` trong `SystemUIPlugin.apk` | **`CONTRADICTED`** | `F-3.1-10`, `ws3.1-systemui.md` §1 | Ô gốc ghi `b()=false` nhưng `predicate` lại là `v <= 2` trên default `-1`; nếu không có guard `v > 0` thì kết quả phải là `true` |
| 3 | `TT-14__lt_0` | `com.oplus.systemui.plugins.common.util.a` (`a()/b()`) | `lt_0` | `` `a()=false`, `b()`=`UNKNOWN` `` | Như trên | Bytecode smali của `b()` trong `SystemUIPlugin.apk` | `UNRESOLVED` | `F-3.1-10` | Chưa rõ `b()` có chặn giá trị âm (`v > 0`) hay không |
| 4 | `TT-15__missing_empty_invalid` | `C0604um` (`SpringOverScroller`) | `missing_empty_invalid` | `` `UNKNOWN` `` | `switch(anim_level): 1, 2, >=3` | Bytecode smali default value & nhánh default trong `SystemUIPlugin.apk` | `UNRESOLVED` | `ws3.1-systemui.md` §1 | Không có trích đoạn default của `C0604um` |
| 5 | `TT-15__lt_0` | `C0604um` (`SpringOverScroller`) | `lt_0` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.1-systemui.md` §1 | Không biết nhánh `< 1` |
| 6 | `TT-15__0` | `C0604um` (`SpringOverScroller`) | `0` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.1-systemui.md` §1 | Không biết nhánh `0` |
| 7 `(*)` | `TT-15__2` | `C0604um` (`SpringOverScroller`) | `2` | `` `L=3.8, M=3.4` (`N`=`UNKNOWN`) `` | Như trên | Hằng số `N` ở nhánh `anim_level == 2` | `UNRESOLVED` | `ws3.1-systemui.md` §1 | `L` và `M` đã xác minh, riêng `N` không có trong báo cáo Phase 03 |
| 8 | `TT-16__missing_empty_invalid` | `ShellContinuousTransitionUtils.ENABLE_FULL_SCENE_CONTINUOUS` | `missing_empty_invalid` | `` `UNKNOWN` `` | `anim_level != 4` (từ Phase 03: chỉ `4` là `false`) | Bytecode smali exact điều kiện default & so sánh | `UNRESOLVED` | `ws3.1-systemui.md` §1 | Chưa rõ dùng `!= 4` hay `in {1,2,3}` và default `getInt` |
| 9 | `TT-16__lt_0` | `ShellContinuousTransitionUtils` | `lt_0` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.1-systemui.md` §1 | Tùy thuộc `!= 4` hay `in {1,2,3}` |
| 10 | `TT-16__0` | `ShellContinuousTransitionUtils` | `0` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.1-systemui.md` §1 | Như trên |
| 11 | `TT-16__gt_4` | `ShellContinuousTransitionUtils` | `gt_4` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.1-systemui.md` §1 | Như trên (`>= 4` vs `== 4`) |
| 12 | `TT-22__missing_empty_invalid` | `OverviewState` / `BackgroundAppState` (`ui.gdg.gdh()`) | `missing_empty_invalid` | `` `UNKNOWN` (fallback when `!gdg()`) `` | `ui.gdg.gdh(ctx)` khi `gdg()==true` | Nhánh fallback của `ui.gdg.gdh(ctx)` khi `!ui.gdg.gdg()` | `UNRESOLVED` | `ws3.2-launcher.md` §1.1, §2.3 | Phase 03 chỉ ghi nhánh `gdg() == true` |
| 13 | `TT-22__lt_0` | `OverviewState` / `BackgroundAppState` | `lt_0` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.2-launcher.md` §1.1 | `gdg() == false` rơi vào nhánh chưa trích xuất |
| 14 | `TT-22__0` | `OverviewState` / `BackgroundAppState` | `0` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.2-launcher.md` §1.1 | `0` không nằm trong `[1..4]` |
| 15 | `TT-22__gt_4` | `OverviewState` / `BackgroundAppState` | `gt_4` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.2-launcher.md` §1.1 | `>4` không nằm trong `[1..4]` |
| 16 | `TT-23__missing_empty_invalid` | `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR` | `missing_empty_invalid` | `` `UNKNOWN` `` | `anim_level in {1,2} ? gdp(0.7,0.0) : gdp(0.5,0.0)` | Nhánh default/invalid của `Interpolators` trong `OplusLauncher.apk` | `UNRESOLVED` | `F-3.2-04`, `ws3.2-launcher.md` §2.2 | Chưa có smali cho giá trị ngoài `{1..4}` |
| 17 | `TT-23__lt_0` | `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR` | `lt_0` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `F-3.2-04` | Như trên |
| 18 | `TT-23__0` | `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR` | `0` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `F-3.2-04` | Như trên |
| 19 | `TT-23__gt_4` | `Interpolators.RECENT_LAUNCH_TASK_INTERPOLATOR` | `gt_4` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `F-3.2-04` | Như trên |
| 20 | `TT-39__missing_empty_invalid` | `SpringScrollHelper` stiffness | `missing_empty_invalid` | `` `UNKNOWN` `` | `isLowPerformanceLevel() (3||4) ? 2300.0d : 1500.0d` | Bytecode smali `isLowPerformanceLevel()` & default `ANIMATION_LEVEL` trong `oplus-framework.jar` | `UNRESOLVED` | `ws3.3-framework.md` §3.7 | Chưa xác nhận nhánh `!= 3 && != 4` có fallback `1500.0` hay giá trị khác |
| 21 | `TT-39__lt_0` | `SpringScrollHelper` stiffness | `lt_0` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.3-framework.md` §3.7 | Như trên |
| 22 | `TT-39__0` | `SpringScrollHelper` stiffness | `0` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.3-framework.md` §3.7 | Như trên |
| 23 | `TT-39__gt_4` | `SpringScrollHelper` stiffness | `gt_4` | `` `UNKNOWN` `` | Như trên | Như trên | `UNRESOLVED` | `ws3.3-framework.md` §3.7 | Như trên |

---

## 3. Kiểm toán "chắc chắn quá mức" ở các ô đã điền (`34` ô `NARROWED`)

Ngoài 23 ô `UNKNOWN`, rà soát độc lập phát hiện **`34` ô đã điền ở Phase 05.1** cần hạ mức từ chắc chắn tuyệt đối xuống **`NARROWED`** vì phụ thuộc biến companion chưa được xác minh runtime:

| Row ID | Các ô | Giả định ngầm chưa được chốt | Bằng chứng |
|---|---|---|---|
| `TT-01` | `0` | `ScrimUtil` cho `0 < 3` là đúng toán học, nhưng `0` không phải tier OEM hợp lệ và chưa có dữ liệu runtime | `F-3.1-01` |
| `TT-06` | `missing_empty_invalid`, `lt_0`, `4`, `gt_4` | `MaterialColorManager` chỉ trả `false` khi `isThirdTheme == false && superPowerSave == false` | `F-3.1-04` |
| `TT-12`, `TT-31` | Cả 8 ô (`16` ô) | `RoundCornerUtil` và `OplusSmoothRoundedManager` giả định `DEFAULT_G1_WEIGHT != 2.0f` và `upgrade_anim_level == 3` (giá trị fallback integer của `persist.sys.oplus.default_smooth_weight` trên ColorOS 17 vẫn chưa trích xuất) | `F-3.1-09`, `F-3.3-06` |
| `TT-20` | `missing_empty_invalid`, `lt_0`, `0`, `gt_4` | Phase 05.1 tự ghi `(falls to ta.gdx when !gdg() — verify!)` nhưng lại điền sẵn `false (ta.gdx)` | `F-3.2-03` |
| `TT-35` | `missing_empty_invalid`, `lt_0`, `0`, `1`, `2`, `gt_4` | `ENABLE_SPRING_SLIDE_ANIM` phụ thuộc `persist.wm.debug.spring_slide_anim` (giả định mặc định `true`) | `F-3.3-04` |
| `TT-42` | `2`, `3`, `4` | `OplusViewCacheRusHelper.isDeviceEnableViewCache()` còn nhân với `sDebugViewCache`, biến này chưa đo runtime | `F-3.3-10` |

---

## 4. Quan sát biên ngoài ma trận gốc (tách riêng theo §9)

1. **Missing / Empty / Invalid (`""`, `"abc"`):** `SystemProperties.getInt(key, def)` trả về `def` của từng class riêng lẻ. Do `def` phân tán làm **ba nhóm** (`-1`, `0`, `3`), việc xóa hoặc để rỗng `persist.sys.oplus.anim_level` **không** đưa toàn hệ thống về một tier thống nhất — trái lại tạo split-brain giữa `RenderNode` (cho phép `-1 <= 2`), `OplusSmoothRoundedManager` (coi là `3`), `OplusViewCacheRusHelper` (tắt cache vì `0` không thuộc `{2,3,4}`), và `ScrimUtil` (fallback về `getPlatformGaussianLevel()=1`).
2. **Giá trị ngoài khoảng (`< 0`, `0`, `> 4`):** Không có bộ chuẩn hóa (sanitizer) tập trung. Các phép so sánh `< 3`, `<= 2`, `<= 3`, `> 3`, `>= 3`, `in [1..4]` cho các kết quả trái ngược nhau (ví dụ ở `> 4`: `ScrimUtil` coi là Low, `RenderNode` tắt HWUI blur, `NMS` bật UX boost, `InternalPopupWindowExtImpl` bật smooth corner, còn `AdaptiveSmoothAnimUtils.LIGHT_OS_ANIM_LEVEL` lại trả `false`!).
3. **Ghi chú chính tả gốc OEM:** Tất cả định danh giữ nguyên chính tả từ firmware: `oplus.software.windowanimaiton.light`, `HIGN_END`.
