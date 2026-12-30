# Animation Tiers & `persist.sys.oplus.anim_level`

## 1. Master Tier Property: `persist.sys.oplus.anim_level`

Across ColorOS 15, 16, and 17 (as well as OxygenOS and realme UI 6/7), OPlus uses `persist.sys.oplus.anim_level` to gate animation fidelity and blur pipelines by hardware tier (**Verified** — [TrueColorOS](https://github.com/thedeadunknown/TrueColorOS), [AnimLevel](https://github.com/Unknown06901/AnimLevel), [NukeColoros](https://github.com/Aashu731/NukeColoros)).

| Value | Tier | Documented Behavior | Evidence |
|---|---|---|---|
| **`1`** | **Flagship** | Full real-time Gaussian blur, stacked recents animations, complex spring transitions, flagship fingerprint/charging ripple animations, blurred Quick Settings & Smart Sidebar | **Verified** |
| **`2`** | **Midrange** | Balanced transitions, lighter or partially static blur layers; some advanced launch/parallel animations scaled back | **Verified** |
| **`3`** (or higher) | **Low-end / Budget** | Minimal animations, simplified transitions, opaque solid surfaces substituting real-time blur | **Verified** |

### Behavior Changes in ColorOS 16 / 17
- **Still Active, Not Deprecated:** Contrary to older speculation, `persist.sys.oplus.anim_level` remains actively read in ColorOS 16 and ColorOS 17 (**Strong evidence** — `TrueColorOS`, `NukeColoros`, 2026).
- **Split Runtime Overrides in ColorOS 17:** Community utilities targeting ColorOS 17 (`TrueColorOS`, `NukeColoros`, `Matte`) reveal that SystemUI now also reads granular `debug.systemui.*` and `Settings.System` keys alongside `persist.sys.oplus.anim_level` (**Verified**):
  - `debug.systemui.gaussblur_level` (read once at SystemUI startup by `ScrimUtil.DEBUG_LEVEL`; `1` or `2` enables glass blur, `3`/`4`/`5` disables card blur and switches shade to Dark/Grey/Light solid, `-1` restores device default, `6` breaks the shade).
  - `debug.systemui.anim_level` (`1` forces blurred glass on Live Alerts / Fluid Cloud capsule cards).
  - `Settings.System`: `system_material_blur_enable` (`1`/`0`), `system_material_stroke_enable` (`1`/`0` — Contour Glow), `animationBlurrySwitch` (`1`/`0` — wallpaper/transition blur).
- **TrueColorOS ColorOS 17 Gate:** In `TrueColorOS/BlursScreen.kt`, the `"Control center glass blur and animations"` toggle (`debug.systemui.gaussblur_level = 1`) explicitly checks `ccGlassSupported` requiring **ColorOS 17+** (`osMajor >= 17`) (**Verified**).

---

## 2. Persistence & Enforcement Caveats

1. **`persist.sys.oplus.anim_level` (`persist.*` namespace):**
   - Stored in `/data/property/` and survives reboots *if* the setter has permission (`root` or privileged shell; on modern ColorOS builds, unprivileged `adb shell setprop` against `persist.sys.oplus.*` may fail or be overridden at boot by vendor init/product overlays) (**Community reported** — Reddit/4PDA).
   - With **KernelSU-Next**, `resetprop persist.sys.oplus.anim_level 1` in `post-fs-data.sh` or `service.sh` cleanly overrides any `ro.*` or `persist.*` vendor default before SystemUI/Launcher initialize (**Strong evidence** — 4PDA, `Bye-Blur`, `ONextBox`).
2. **`debug.systemui.*` properties:**
   - Because `debug.*` properties live in RAM, they reset to default on every reboot (**Verified** — `Matte.java`, `NukeColoros/Tweaks.kt`, `TrueColorOS/BlursScreen.kt`).
   - Require either a KernelSU boot script (`service.sh` running `resetprop` before/alongside `zygote`/SystemUI) or a Shizuku/ADB boot receiver + `am crash com.android.systemui`.
3. **Why `setprop` Alone Can Be Ignored:**
   - Even if `persist.sys.oplus.anim_level` is set to `1`, XML kill-switches in `/my_product/etc/extension/com.oplus.app-features.xml` or `com.oplus.oplus-feature.xml` (such as `gauss_blur_disabled`, `pan_view_gauss_blur_disabled`) can independently suppress blur in Launcher or SystemUI (**Verified** — `BlurEnabler_KernalSU_Module`).

---

## 3. Target Device (`RMX3943` EU / Dimensity 6300) Verified Baseline

Direct inspection of `prop.txt` and `oplus_dump` from `RMX3943_17.0.0.110(EX01)` resolves the exact animation-tier configuration (**Verified**):

- **System Properties (`prop.txt`):**
  - `[persist.sys.oplus.anim_level]: [3]` — Device ships locked to **Tier 3 (Low-end)**!
  - `[sys.oplus.anim_level]: [1]` and `[sys.oplus.high_end_device]: [true]` — Runtime system props read `1`/`true`, but **`persist.sys.oplus.anim_level=3`** + **`sys.oplus.device_level=3`** + **`ro.oplus.os_type=light_low`** + **`ro.oplus.lightos=true`** enforce budget tiering.
  - `[persist.sys.oplus.platformlevel]: [c:2,g:2]` — CPU tier 2, GPU tier 2.
- **XML Animation & LightOS Switches (`oplus_dump`):**
  - `/my_product/etc/extension/feature_com.android.launcher.xml`: `<app_feature name="com.android.launcher.home_gesture_light_animation" />` (*"add for whether use gesture to slide up light animation"*)
  - `/my_product/etc/extension/com.oplus.oplus-feature.xml`: `<oplus-feature name="oplus.software.windowanimaiton.light"/>` (note OEM spelling `windowanimaiton`) alongside `<oplus-feature name="oplus.software.adaptive_smooth_animation"/>`, `oplus.software.view.spring_over_scroller`, and `oplus.software.support_blockable_animation`.
  - `/my_product/etc/extension/com.oplus.app-features.xml`: `com.android.systemui.light_os`, `com.android.systemui.kg_light_os_level=2`, `com.oplus.sys_opt.light_os_level=2`, `com.android.systemui.qs_deform_enable=true`, `com.android.systemui.enable_soa_vfx_in_light_os=true`.
  - `/my_stock/etc/extension/com.oplus.app-features.xml` (`GDPR_realme-Light`): `com.android.launcher.light_weight_os` and `com.android.launcher.OVERLAY_DISABLED`.
- **Implication for KernelSU-Next Modding:**
  - Changing `persist.sys.oplus.anim_level` alone will NOT restore full Launcher/SystemUI animations because `home_gesture_light_animation`, `windowanimaiton.light`, `com.android.launcher.light_weight_os`, `OVERLAY_DISABLED`, and `com.android.systemui.light_os` independently route ColorOS 17 into the **LightOS** animation codepaths!
  - Because the user has **KernelSU-Next**, both `resetprop persist.sys.oplus.anim_level 1` and dynamic bind-mount removal of those `LightOS` flags across `/my_product/etc/extension/` and `/my_stock/etc/extension/` are directly viable.
  - **Thermal/GPU Trade-off:** Separating animation tier unlock (removing `home_gesture_light_animation`, `windowanimaiton.light`, `light_weight_os`) from heavy blur intensity (`gaussblur_level`) lets Mali-G57 MC2 retain 120Hz fluidity without overheating.
