# Hypothesis verification (prompt section 6)

Target: realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`
Generated from `research.db` by `scripts/generate_reports.py`; offline static analysis only.

Verdict vocabulary: **STATICALLY VERIFIED** (proved by shipped code/resources), **STRONG INFERENCE** (all verified dependencies agree but one link is not directly observable), **REFUTED** (contradicted by firmware evidence), **UNVERIFIED** (needs runtime or missing artifacts).

## H1 - Does anim_level=1 activate flagship animation implementations on RMX3943?

**Verdict: STRONG INFERENCE**

Partially: flagship springs (ta.gdx), HWUI backdrop RenderEffect, OplusBlurManager SF blur request, seamless A+ config, ENABLE_SPRING_SLIDE_ANIM turn on; but window/activity anims stay _low (platform level 1), corner radius stays 0 (windowanimaiton.light), recents/wallpaper stay light (light_weight_os), gauss blur stays paused, and COUI spotlight/stroke stay off (texture_effect.Enable undeclared, stroke_enable=0).

Evidence: `F-3.2-02`, `F-3.2-03`, `F-3.2-04`, `F-3.3-01`, `F-3.3-04`, `F-3.3-06`, `F-3.3-07`, `F-3.5-01`, `F-3.5-03`

## H2 - Do LightOS XML gates override, coexist with, or take precedence over animation tier checks?

**Verdict: STATICALLY VERIFIED**

Coexist and win where they are read unconditionally: gauss_blur_disabled (SystemUI blur engine), light_weight_os (launcher recents/folder/wallpaper/preview), windowanimaiton.light (WM corner radius and rotation), device_rm (kills home_gesture_light_animation). They are read independently of anim_level, so tier changes cannot override them.

Evidence: `F-3.1-05`, `F-3.1-06`, `F-3.2-05`, `F-3.3-08`

## H3 - Does ScrimUtil directly or indirectly depend on anim_level?

**Verdict: STATICALLY VERIFIED**

Directly, in <clinit>, via persist.sys.oplus.anim_level with debug.systemui.gaussblur_level as higher-priority override and OplusPlatformLevelUtils.getPlatformGaussianLevel() as fallback. sys.oplus.* is never read.

Evidence: `F-3.1-01`, `F-3.1-02`

## H4 - Do Launcher and WindowManager select incompatible animation paths?

**Verdict: STATICALLY VERIFIED**

Yes. At anim_level=1 launcher uses flagship underdamped springs (250/160, d=0.84, alpha delay 110-140 ms) and requests SF blur, while WM still emits the _low 162-283 ms slide vocabulary with 0.0f corner radius and a framework blur gate that returns false.

Evidence: `F-3.2-02`, `F-3.2-04`, `F-3.3-07`, `F-3.3-08`, `F-3.5-03`

## H5 - Is ComposeUni genuinely required by any tier-1 animation implementation?

**Verdict: REFUTED**

GlobalUniRenderRUSHelper forces persist.sys.unirender.composeuni.enable=false, sys.unirender.composeuni.boot=0 and sys.unirender.com.android.launcher.enable=0 because sys_global_uni_render_list.xml is absent; RenderNode/BlurDrawableManager paths operate without ComposeUni at every tier.

Evidence: `F-3.3-01`, `F-3.4-01`

## H6 - Does debug.renderengine.graphite=false establish the actual graphics backend?

**Verdict: REFUTED**

The literal is absent from surfaceflinger and libhwui; SF reads vendor.debug.sf.renderengine.backend, persist.renderengine.graphite and debug.renderengine.graphite_{preview,preview2,desktop}_optin. The vendor build.prop also sets it twice (true at :66, false at :262) and nothing consumes the result.

Evidence: `F-3.5-05`

## H7 - Is the difference between sys.oplus.anim_level=1 and persist.sys.oplus.anim_level=3 intentional?

**Verdict: REFUTED**

sys.oplus.{anim_level,blur.level,device_level,high_end_device} appear only in getprop.txt; zero producers and zero consumers across all decompiled framework/app trees. They are not part of the shipped tier mechanism.

Evidence: `F-3.3-02`, `F-3.3-03`

## H8 - Are material settings present in the captured Settings.System snapshot?

**Verdict: STATICALLY VERIFIED**

Yes: system_material_blur_enable=1, system_material_blur_changed_by_user=1, animationBlurrySwitch=1, system_material_stroke_enable=0. Resource gates also resolve favourably (coui_blur_enable=true, is_immersive_theme=false, neither overridden by the enabled SystemUI RRO). The binding constraint is instead the undeclared app feature com.oplus.appcompat.texture_effect.Enable.

Evidence: `F-3.5-01`, `F-3.5-02`

## H9 - Are G2 corner geometry and QS deformation coupled to material rendering or independent?

**Verdict: STATICALLY VERIFIED**

Independent. Corners switch on anim_level<3 and DEFAULT_G1_WEIGHT only; QS deformation runs unconditionally (qs_deform_enable declared but never queried); material rendering additionally needs the texture feature (false) and stroke setting (0). Level 1 therefore switches corners/deform on while the accompanying material decoration stays off.

Evidence: `F-3.1-09`, `F-3.5-01`

## H10 - Do tier 3 and tier 4 share identical execution branches?

**Verdict: REFUTED**

They differ in ScrimUtil (BP vs B), ViewBlurManager (BlendWallpaper vs Non), ShellContinuousTransition (ENABLE_FULL_SCENE true vs false), launcher ui.gdc.gde/gdh, OplusViewSeamlessTransition (enabled at 3, disabled at 4), LiteOSAnimController scale (0.8 vs 0.9), InternalPopupWindowExtImpl (>3 only) and volume/corner paths.

Evidence: `F-3.1-02`, `F-3.3-10`

## Summary

- REFUTED: 4
- STATICALLY VERIFIED: 5
- STRONG INFERENCE: 1

The four refutations (H5, H6, H7, H10) each remove a candidate explanation that earlier phases considered plausible: ComposeUni is not required, `debug.renderengine.graphite` does not select a backend, the `sys.oplus.*` properties are inert, and tiers 3 and 4 are not the same code path.
