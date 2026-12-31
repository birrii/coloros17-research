# 05.6B / 02 — Bản đồ lớp và hằng số spring

Tên lớp bị R8 đổi sang `gda/gdb/gdc…`; cột "tên gốc" lấy từ chuỗi `compiled from:` trong metadata Kotlin của jadx.

## 1. Chuỗi phụ thuộc

```
CustomRectFSpringAnim (com.android.quickstep.util.animation)
 ├─ chọn resolver: ui.gdc.gdb() ? ta.gdc : (large display ? ta.c : ta.gdx)      // interface ta.w
 ├─ resolver.gda(AnimationType, boolean) -> ti.gde   (bảng tham số theo tốc độ)
 ├─ ta.v  WindowAnimParams  <- dựng từ ti.gde (7 SpringConfig + alphaDelay + scale + 3 ngưỡng)
 ├─ zi.gdc SpringHolder     (1 kênh: giá trị, vận tốc, ngưỡng, delay)
 │    └─ hj.gdf SpringForce (tích phân lò xo) / hj.gdg SpringForceNs (đơn vị ns)
 └─ SpringChannel enum: RECT_CENTER_X, RECT_Y, RECT_WIDTH, RECT_RADIO, RECT_RADIUS, RECT_ALPHA, RECT_ROTATE
```

| Lớp | Tên gốc (metadata) | Vai trò |
|---|---|---|
| `ta.s` | `SpringConfig` | cặp `(stiffness, dampingRatio)` |
| `ta.v` | `WindowAnimParams` | 12 trường: 7 `SpringConfig`, `alphaStartDelay`, `durationScaleMultiplier`, 3 ngưỡng `*MinChange` |
| `ta.t` | `SpringConfig` (helper) | `float[2] -> SpringConfig` |
| `ta.w` | `AnimParamResolver` | `gda(AnimationType, boolean) -> ti.gde` |
| `ti.gde` | `IWindowSceneParams` | 8 mảng theo tốc độ + 3 ngưỡng mặc định `-1f` |
| `ta.gdc` | `AnimParamResolver` (bản thiết bị) | nhánh "máy" — dùng bảng cứng 750/550 |
| `ta.gdx` | `AnimParamResolver` (bản phổ thông) | nhánh "flagship" — 250/200/420 |
| `ta.c` | `AnimParamResolver` (màn lớn) | nhánh tablet/fold |
| `zi.gdc` | `SpringHolder` | chạy 1 kênh, đặt ngưỡng dừng, delay alpha |
| `hj.gdf` | `SpringForce` | tích phân giải tích 3 nhánh (over/critical/under-damped) |
| `hj.gdg` | `SpringForceNs` | như trên nhưng thời gian ns |
| `ui.gdc` | `AnimLevelUtils` | thang 1..4, các predicate `gda..gdl` |
| `ui.gdg` | `PlatformLevelUtils` | đọc `anim_level`, `getPlatformAnimationLevel/GaussianLevel` |
| `jj.gdd` | `AnimFeatureUtils` | feature flag + `persist.wm.debug.nav_blockable_animation` |
| `jj.gdh` | (eval) | `gda()` = đang chạy chế độ đo → stiffness ×(1/0.36) |
| `com.oplus.animation.core.controller.AnimationType` | — | enum 17 giá trị + 4 predicate |

## 2. Thang mức animation (`ui.gdc`)

Định nghĩa đọc từ smali (`ui/gdc.smali`, `ui/gda.smali`, `ui/gdb.smali`, `j5/gda.smali`):

- `ui.gdg.gda()` = `persist.sys.oplus.anim_level` (mặc định −1); riêng product `24749` + RAM 8 GB → 2.
- `ui.gdg.gdf(n)` = mức hợp lệ **và** bằng `n` (có ngoại lệ: `isAnimationLevelAAsAPlus()` + mức 2 được coi là 1).
- `ui.gdc.gdf()` = mức 1 **hoặc** 2. `ui.gdc.gdg()` = mức 3 **hoặc** 4.
- `ui.gdc.gdb()` = `hasFeature("oplus.software.adaptive_smooth_animation") && (mức 3 hoặc 4)`.
  → **trên RMX3943: đúng** (feature có, mức = 3).
- `ui.gdc.gda()` = `(mức==4 && light_anim_flag) || (gdh() && !gdb())` → **false** trên máy này.

Suy ra: `ui.gdc.gdb()` là công tắc duy nhất chọn `ta.gdc` hay `ta.gdx`. Trên RMX3943 nó **bật** ⇒ resolver = `ta.gdc`.

## 3. Bảng tham số thật (index 0 = tốc độ 0, index 1 = tốc độ 1)

Mỗi ô là `stiffness / dampingRatio`; cột "delay" là `alphaStartDelay` (ms); "rotate" là cặp riêng.

| Holder | centerX (gdi) | rectY (gdk) | width (gde) | rectRadio (gdj) | radius (gdh) | alpha (gdc) | delay | rotate (gda) |
|---|---|---|---|---|---|---|---|---|
| `ti.gda` Adaptive | 750/1.0 ; 550/1.0 | như centerX | như centerX | như centerX | như centerX | 1000/1.0 ; 1000/1.0 | 20 ; 85 | 550 ; 400 |
| `ti.gdb` | 1000/1.0 ; 600/1.0 | = | = | = | = | 1000 ; 1000 | 20 ; 50 | 550 ; 400 |
| `ti.gdc` | 1000/1.0 ; 390/1.0 | = | = | = | = | 1000 ; 650 | 20 ; 50 | 550 ; 400 |
| `ti.gdd` | 750/1.0 ; 550/1.0 | = | = | = | = | 1000 ; 1000 | 20 ; 80 | 550 ; 400 |
| `ti.gdn` | 250/0.84 ; 160/0.84 | = | = | = | 400 ; 300 | 3000 ; 3000 | 110 ; 140 | 550 ; 400 |
| `ti.gdo` | 420/1.04 ; 420/1.12 | = | = | = | 400 ; 400 | 2000 ; 2000 | 20 ; 20 | 550 ; 400 |
| `ti.gdm` | 250/0.86 | = | = | = | 400/1.0 | 1000/1.0 | 20 ; 85 | 550 ; 400 |
| `ti.gdq` | 200/0.85 ; 132/0.85 | = | 200/0.85 ; 132/0.88 | = | 400 ; 400 | 1000 | 20 ; 80 | 550 ; 400 |
| `ti.gdp` | 400/1.0 | = | = | = | 1000/1.0 | 400/1.0 | 0 | 550 ; 400 |
| `ti.gdt` | 200/0.85 | = | = | = | 400/1.0 | 1000/1.0 | 20 ; 80 | 550 ; 400 |
| `ti.gdu` SpringAnim | 200/0.82 ; 120/0.82 | 200/0.82 ; 110/0.80 | 200/0.82 ; 120/0.82 | 200/0.82 ; 120/0.82 | 400 ; 300 | 1000 ; 3000 | 20 ; 140 | 550 ; 400 |
| `ti.gds` | 250/0.86 | = | = | = | 550 ; 400 | 250/0.86 | 0 | 550 ; 400 |

`ti.gdu` là bộ duy nhất override 3 ngưỡng `gdd/gdf/gdg` → `1.0f`; các bộ khác trả `-1f` (nghĩa: dùng giá trị tính động trong `CustomRectFSpringAnim`).

## 4. Bảng định tuyến `AnimationType -> holder`

Predicate (đọc từ `AnimationType.java`):
`gdf()` = isOpenAnim (LAUNCH_FROM_HOME / LAUNCH_FROM_INTEGRATION / LAUNCH_FROM_RECENTS / RESIDENT_REMOTE);
`gdh()` = nhóm remote-close (REMOTE_CLOSE_TO_HOME/INTEGRATION/ASSISTANT_DEPRECATED/CAPSULE + PREDICTIVE_BACK_TO_HOME);
`gdj()` = nhóm swipe (SWIPE_TO_HOME / SWIPE_TO_CLIENT_HOME / SWIPE_TO_ASSISTANT_DEPRECATED / SWIPE_TO_CAPSULE);
`gda()` = capsule (SWIPE_TO_CAPSULE / REMOTE_CLOSE_TO_CAPSULE).

| AnimationType | `ta.gdc` (máy này) | `ta.gdx` (nếu mức 1–2) |
|---|---|---|
| LAUNCH_* (mở app) | `ti.gdb` hoặc `ti.gdc` (theo `b5.f12695gda` ∈ 25811/25861/25862/25863/26871) | `ti.gdo` |
| SWIPE_TO_HOME | `ti.gdd` (hoặc `ti.gda` nếu `x0…gdd()`) | `ti.gdu` |
| SWIPE_TO_CLIENT_HOME | `ti.gdd` (hoặc `ti.gda` nếu `x0…gdd()`) | `ti.gdu` |
| SWIPE_TO_RECENTS | `ti.gdd` | `ti.gdu` |
| REMOTE_CLOSE_TO_HOME / REMOTE_CLOSE_TO_INTEGRATION | `ti.gda` | `ti.gdn` |
| REMOTE_CLOSE_TO_RECENTS | `ti.gdu` (hoặc `ti.gdn` nếu `x0…gdd()`) | `ti.gdu` |
| PREDICTIVE_BACK_TO_HOME | `ti.gda` | `ti.gdn` |
| SWIPE_TO_CAPSULE | `ti.gdd` (nhánh `gdj()`) | `ti.gdu` |
| REMOTE_CLOSE_TO_CAPSULE | `ti.gda` (nhánh `gdh()`) | `ti.gdn` |
| SWITCH_RECENTS_LAYOUT_EFFECT_PRESET | `ti.gdu` (hoặc `ti.gdn`) | `ti.gdu` |
| SWIPE_BREAK_LAUNCH | `ti.gdp` | `ti.gdp` |

## 5. Nhánh chết (đã kiểm chứng bằng cấu trúc if)

Trong `ta.gdx` (và `ta.gdc`), các nhánh sau **không bao giờ chạy** vì `gdh()`/`gdj()` đã trả về sớm (`ti.gdn` / `ti.gdu` / `ti.gdd`):

- `REMOTE_CLOSE_TO_ASSISTANT_DEPRECATED -> ti.gdt`, `PREDICTIVE_BACK_TO_HOME -> ti.gdq`, `SWIPE_TO_ASSISTANT_DEPRECATED -> ti.gdt` (bị `gdh()`/`gdj()` chặn);
- `SWIPE_TO_CAPSULE -> ti.gds` (bị `gdj()` chặn); `REMOTE_CLOSE_TO_CAPSULE -> ti.gds` (bị `gdh()` chặn);
- `ti.gdm` không có đường vào nào trong hai resolver.

Nghĩa là **`ti.gds` và `ti.gdm` là dead table** ở bản này; capsule thực tế dùng `ti.gdd`/`ti.gda`. Đây là dư lượng refactor, không phải hành vi.
