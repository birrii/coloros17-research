# Settings Provider Keys (`Settings.System` / `Settings.Secure` / `Settings.Global`)

**Target firmware:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.

---

## 1. Mandatory Settings Keys (Group C)

| # | Key | Namespace | RMX3943 Runtime Value | Consumer (`research.db`) | Default / Behavior | Evidence Level |
|---|---|---|---|---|---|---|
| 1 | `system_material_blur_enable` | `Settings.System` | `1` (`phase-04-runtime/evidence-log.md` S0.1) | `com.coui.appcompat.COUIMaterialStateManager.updateState$coui_support_effect_release` (`F-3.5-01`) | When `anim_level` is `1`/`2` and `themeOk`, `== 1` sets `MATERIAL_BLUR_ENABLE = true`. Ignored (early return) at `anim_level` `3`/`4`. | `VERIFIED` |
| 2 | `system_material_stroke_enable` | `Settings.System` | `0` (`phase-04-runtime/evidence-log.md` S0.1) | `com.coui.appcompat.COUIMaterialStateManager.updateState$coui_support_effect_release` (`F-3.5-01`) | When `anim_level` is `1`/`2` and `themeOk`, `== 1` sets `MATERIAL_STROKE_ENABLE = true` (`false` on RMX3943). | `VERIFIED` |
| 3 | `system_material_blur_changed_by_user` | `Settings.System` (community lead) | Not recorded in `coloros17.db` or `evidence-log.md` | 0 consumers indexed in `research.db` | Referenced in public community research (spec §5.7 / §6 Group C); unverified on RMX3943 | `COMMUNITY REPORTED` / `UNKNOWN` |
| 4 | `animationBlurrySwitch` | `Settings.System` | `1` (`phase-04-runtime/evidence-log.md` S0.1) | `OplusLauncher.apk` → `ui.gdg.gdi` (`OplusBlurProperties.mSysAnimBlurSwitchEnable`, `F-3.2-02`) | Combined with `gdj()` at `anim_level=1`, flips Launcher `isSupportRealtimeBlur` from `false` → `true` | `VERIFIED` |
| 5 | `is_immersive_theme` | *Actually a resource bool, NOT a Settings key!* | `false` (`res/values/bools.xml:143` in `SystemUI.apk`, `F-3.5-02`) | See [resources.md](resources.md) | Documented here to prevent misclassification as a Settings key | `VERIFIED` |

---

## 2. Related Settings Keys Observed in Workspace

| Key | Namespace | RMX3943 Runtime Value | Notes | Evidence |
|---|---|---|---|---|
| `disable_window_blurs` | `Settings.Global` | `0` (`evidence-log.md` S0.1) | Standard AOSP window blur accessibility kill-switch; `0` means not disabled globally | `VERIFIED` |
| `animator_duration_scale` | `Settings.Global` | `1.0` (`evidence-log.md` S0.2b) | Standard AOSP animation scale | `VERIFIED` |
| `window_animation_scale` | `Settings.Global` | `1.0` (`evidence-log.md` S0.2b) | Standard AOSP animation scale | `VERIFIED` |
| `transition_animation_scale` | `Settings.Global` | `1.0` (`evidence-log.md` S0.2b) | Standard AOSP animation scale | `VERIFIED` |
| `super_powersave_mode_state` | `Settings.System` (community lead) | Not sampled | `VolumeMaterialCapability.resolve` (`F-3.5-04`) and `MaterialColorManager` (`F-3.1-04`) both gate on `superPowerSave` | `STRONG EVIDENCE` |
| `qs_settings_fluid_glass_switch` | `Settings.Secure` | Not sampled | `findings-index.md` — community-reported Fluid Glass QS toggle | `COMMUNITY REPORTED` |
| `is_desktop_wallpaper_blur_enable` | `Settings.Secure` | Not sampled | `findings-index.md` — community-reported wallpaper blur toggle | `COMMUNITY REPORTED` |
| `com.oplus.icons.icon_config` | `Settings.Secure` | Not sampled | Launcher icon configuration JSON/string (`findings-index.md`) | `VERIFIED` (ecosystem source) |

---

## 3. Interaction with `persist.sys.oplus.anim_level`

- At stock RMX3943 runtime (`persist.sys.oplus.anim_level = 3`), both `system_material_blur_enable = 1` and `animationBlurrySwitch = 1` are **already enabled**, yet:
  - `COUIMaterialStateManager.updateState$coui_support_effect_release` returns early (`isLowAnimationLevel() == true`).
  - Launcher `ui.gdg.gdi()` returns `false`.
- Switching `persist.sys.oplus.anim_level` to `1` immediately activates both Settings-gated branches **without** the user changing any Settings toggle, which contributes to mixed-mode visual inconsistencies when `com.oplus.blur` is absent.
