# Workstream 3.5 — Resources, Overlays & Configuration Resolution

**Target:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`
**Scope:** 60 RRO overlays in `dump/`, `dump/config/` (311 files), unpacked resource trees in `resources/`, and the COUI material state resolvers in the decompiled artifacts.
**Method:** offline static only. Overlay manifests parsed with `scripts/overlay_inventory.py` (custom AXML reader), config symbols with `scripts/config_symbol_scan.py`, resource/feature gates cross-checked against `decompiled/` sources.

Machine-readable outputs:
- `catalogues/overlays.json` / `catalogues/overlays.md` — full 60-RRO table (package → target, priority, `isStatic`, activation state)
- `catalogues/config-symbols.json` — every declaration/reference of the 30 properties and 27 app-features of interest

---

## 1. Overlay inventory (parsed from `AndroidManifest.xml`, not from filenames)

| Metric | Value |
|---|---|
| APKs in `dump/` | 104 |
| RRO overlays (`<overlay targetPackage=…>` present) | **60** |
| Non-overlay APKs | 44 |
| Enabled (`[x]` in `overlay_list.txt`) | **22** |
| Disabled (`[ ]`) | **33** |
| Not installed (`---`) | **4** |
| Unlisted in `overlay_list.txt` | **1** (`com.oplus.overlay.comms`) |

Target distribution: `com.android.systemui` 27, `android` 22, `oplus` 3, `com.android.settings` 2, and one each for bluetooth / safetycenter resources / permissioncontroller / connectivity resources / settings provider / telecom resources.

### 1.1 Enabled overlays that matter for animation, blur and material

| Overlay | Target | Priority | `isStatic` |
|---|---|---|---|
| `com.android.systemui.oplus.res.overlay` | `com.android.systemui` | 100 | true |
| `com.android.systemui.overlay.fingerprint.anim.huanying.press` | `com.android.systemui` | 1000 | null |
| `com.android.systemui.overlay.fingerprint.anim.jijian.icon` | `com.android.systemui` | 1000 | null |
| `com.oplus.framework.res.overlay` | `oplus` | 100 | true |
| `com.oplus.framework.rro.realme` | `oplus` | **1000** | true |
| `android.frameworkres.overlay.android.product` | `android` | 700 | true |
| `android.frameworkres.overlay.display.product` | `android` | 700 | true |
| `com.mediatek.FrameworkResOverlayExt` | `android` | 2 | true |
| `com.mediatek.frameworkresoverlay` | `android` | 1 | true |
| `android.frameworkres.overlay.Network` / `.mt6835` | `android` | 501 / 500 | true |
| `android.auto_generated_rro_product` | `android` | 1 | true |
| `com.android.internal.systemui.navbar.gestural` | `android` | 1 | null |
| `com.oplus.dtpb.dw.overlay` | `android` | 100 | true |
| `com.oplus.framework_bluetooth.overlay` | `android` | 1000 | true |
| `com.android.bluetooth.oplus.overlay` | `com.android.bluetooth` | 1000 | true |
| `com.google.android.overlay.settings.safetycenter` | `com.android.settings` | 0 | true |
| `com.google.android.connectivity.resources.overlay.oplus` | `com.google.android.connectivity.resources` | 1000 | true |
| `com.android.safetycenter.styles.overlay` / `.resources.overlay` | permissioncontroller / safetycenter | 11 / 10 | true |
| `com.google.android.overlay.financedcontroller` | `android` | 0 | true |
| `android.connectivity.base.overlay` | `android` | 1000 | true |

### 1.2 Decisive negatives (stated explicitly because they *remove* candidate explanations)

1. **`com.oplus.framework.rro.devicecase` — `NOT_INSTALLED`.** The device-case RRO (`oplus_framework_res_rro_devicecase_24723`) unpacked in `resources/` is **inactive**; nothing it contains can affect the live device. Any conclusion that relies on the devicecase overlay is therefore invalid.
2. **`com.android.systemui.oplus.res.overlay` (enabled, priority 100) contains only `res/values/{dimens,strings,public}.xml` plus one PNG.** It overrides exactly one dimen (`qs_footer_date_search_width=120.0dp`) and QS tile-list strings. It does **not** override any `bool`, `anim`, `interpolator`, `color` or corner dimension. The SystemUI material/blur resource gates therefore come from the **base APK**:
   - `res/values/bools.xml:114` → `coui_blur_enable = true`
   - `res/values/bools.xml:143` → `is_immersive_theme = false`
3. **`com.oplus.framework.rro.realme` (enabled, priority 1000) overrides a single colour** (`oplus_bootmessage_message_text_color = #000000`). No animation, dimen or material resource.
4. **`com.oplus.framework.res.overlay` (enabled, priority 100) is a translation/config overlay** — `values*/strings.xml`, `arrays.xml`, `integers.xml` only. It does not re-map `anim/` or `interpolator/`.

**Consequence:** on RMX3943 the animation/blur/material behaviour is determined by the **base framework resources + `persist.sys.oplus.anim_level` + partition feature XML + two `Settings.System` keys**. There is no overlay that masks or re-tiers animation behaviour, so every tier-dependent difference observed in WS 3.1–3.4 is directly attributable to the property value.

---

## 2. COUI material resource gates — resolved values

`com.coui.appcompat.COUIMaterialStateManager` (`SystemUI.apk`) resolves its state as follows (Java sources verified, `decompiled/c4a87e3906d5__SystemUI/sources/com/coui/appcompat/COUIMaterialStateManager.java`):

```java
public final boolean checkThemeEnable(Context context) {
    boolean z = getBooleanCompat(context, "coui_blur_enable", R.bool.coui_blur_enable, true)
             && !getBooleanCompat(context, "is_immersive_theme", R.bool.is_immersive_theme, false);
    ...
}

public final boolean isLowAnimationLevel() {          // "low" = COUI B/B+ tiers
    int l = getAnimationLevel();
    boolean z = false;
    if (1 <= l && l < 3) z = true;
    return !z;
}

public final void updateState$coui_support_effect_release(Context context, int i) {
    if (isLowAnimationLevel()) {                       // anim_level 3 or 4 -> early return
        ... "Material effect disabled." ; return;
    }
    ...
    MATERIAL_STROKE_ENABLE = !z && Settings.System.getInt(cr, "system_material_stroke_enable", 0) == 1;
    MATERIAL_BLUR_ENABLE   = !z && Settings.System.getInt(cr, "system_material_blur_enable", 0) == 1;
    MATERIAL_FEATURE_ENABLE = AppFeatureProviderUtils.getBoolean(cr, "com.oplus.appcompat.texture_effect.Enable", false);
```

Resolved on RMX3943 (`coui_blur_enable=true`, `is_immersive_theme=false`, no low-power/super-save, `system_material_blur_enable=1`, `system_material_stroke_enable=0`, feature **undeclared**):

| State | `anim_level` 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| `IS_THEME_ENABLE` (`checkThemeEnable`) | true | true | true | true |
| early return (`isLowAnimationLevel`) | **no** | **no** | **YES** | **YES** |
| `MATERIAL_BLUR_ENABLE` | **true** | **true** | false (never computed) | false |
| `MATERIAL_STROKE_ENABLE` | **false** (`…stroke_enable=0`) | false | false | false |
| `MATERIAL_FEATURE_ENABLE` (`texture_effect.Enable`) | **false** (*undeclared*) | false | false | false |
| `WINDOW_BACKGROUND_BLUR_ENABLE` | **true** | **true** | false | false |
| spotlight effect (`MATERIAL_BLUR_ENABLE && MATERIAL_FEATURE_ENABLE`) | **false** | false | false | false |
| caustic shadow (`MATERIAL_STROKE_ENABLE && MATERIAL_FEATURE_ENABLE`) | false | false | false | false |

`com.oplus.appcompat.texture_effect.Enable` is **declared nowhere** on this firmware (0 hits across all 304 partition configs and `pm_features.txt`), and every reader supplies `false` as default:

```
SystemUI      COUIMaterialStateManager.java:33   MATERIAL_FEATURE = "com.oplus.appcompat.texture_effect.Enable"  (default false)
SystemUI      FeatureOption.java:54,7974         enableMaterialFeature = hasAppFeature(context, ENABLE_MATERIAL_FEATURE)
SystemUIPlugin com/coui/appcompat/a.java:202     AbstractC0324kl.u(cr, "com.oplus.appcompat.texture_effect.Enable", "boolean")
ColorfulEngine COUIMaterialStateManager.java:186 AppFeatureProviderUtils.c(cr, "...texture_effect.Enable", false)
UXDesign      COUIMaterialStateManager.java:394  AppFeatureProviderUtils.c(cr, "...texture_effect.Enable", false)
OplusLauncher COUIMaterialStateManager.java:344  AppFeatureProviderUtils.getBoolean(cr, "...texture_effect.Enable", false)
```

**Consequence:** at `anim_level=1` RMX3943 gets a **partially enabled material stack**: COUI *base* blur (`MATERIAL_BLUR_ENABLE`, `WINDOW_BACKGROUND_BLUR_ENABLE`) turns on, while the *decorative* half (spotlight, caustic shadow, stroke, `FeatureOption.enableMaterialFeature`) stays off. Consumers that react to `MATERIAL_BLUR_ENABLE` alone therefore change appearance at level 1 while consumers that also require the texture feature do not — one direct source of *inconsistent* rendering between components at the same tier.
`getEnableMaterialFeature()` has only three consumers in SystemUI: `VolumeMaterialCapability` and the two QS media panel views (`OplusQsBaseMediaPanelView`, `OplusMediaViewPagerAdapter`).

---

## 3. Partition feature/property resolution (precedence proven from files)

Every feature of prompt §4 resolves to a single declaring file; the same feature is *not* re-declared with a conflicting value on another partition, so precedence never becomes ambiguous for the gates that matter.

| Symbol | Declared in | Effective value |
|---|---|---|
| `com.android.systemui.gauss_blur_disabled` | `my_product/etc/extension/com.oplus.app-features.xml:41` | **true** |
| `com.android.systemui.pan_view_gauss_blur_disabled` | `my_product/.../com.oplus.app-features.xml:40` | **true** |
| `com.android.systemui.light_os` | `my_product/.../com.oplus.app-features.xml:36` | **true** |
| `com.android.systemui.qs_deform_enable` | `my_product/.../com.oplus.app-features.xml:17` | **true** |
| `com.android.systemui.enable_soa_vfx_in_light_os` | `my_product/.../com.oplus.app-features.xml:16` | **true** |
| `com.android.systemui.apply_light_os_qs_tile` | `my_product/.../com.oplus.app-features.xml:37` | **false** |
| `com.android.systemui.disable_volume_blur` | `my_product/etc/extension/feature_com.android.systemui.xml:5` | **true** |
| `com.android.launcher.light_weight_os` | `my_stock/.../com.oplus.app-features.xml:10` | **true** |
| `com.android.launcher.OVERLAY_DISABLED` | `my_stock/.../com.oplus.app-features.xml:41` | **true** |
| `com.android.launcher.device_rm` | `my_stock/.../com.oplus.app-features.xml:124` | **true** → `isRLMDevice()` |
| `com.android.launcher.home_gesture_light_animation` | `my_product/etc/extension/feature_com.android.launcher.xml:5` | declared but **neutralised** by `&& !isRLMDevice()` |
| `oplus.software.windowanimaiton.light` | `my_product/etc/extension/com.oplus.oplus-feature.xml:39` | **true** |
| `oplus.software.adaptive_smooth_animation` | `my_product:14` **and** `my_stock:24` (same value) | **true** |
| `oplus.software.support_quick_launchapp` | `my_product:15` | **true** |
| `com.oplus.appcompat.texture_effect.Enable` | — | **undeclared → false** |
| `com.oplus.blur.support_upgrade_anim_material_blur` | — | **undeclared → false** |
| `com.android.systemui.volume_dynamic_blur.enable` | — | **undeclared → false** |
| `com.android.launcher.animation_level_disable`, `support_dynamic_blur`, `light_animator`, `rlm_c_animation_level` | — | undeclared → false |
| `oplus.software.windowanimaiton.low.end.config` | — | **undeclared** |

Properties (declaration file → effective value):

| Property | Declarations | Effective |
|---|---|---|
| `persist.sys.oplus.anim_level` | `my_product/build.prop:250` = `4` (stock); `getprop.txt:1489` = `3` (live snapshot) | runtime-mutable, no XML pin |
| `sys.oplus.anim_level` | `getprop.txt:3142` = `1` only | **no consumer / producer in firmware** |
| `sys.oplus.blur.level` / `sys.oplus.device_level` / `sys.oplus.high_end_device` | `getprop.txt:3145/3158/3163` only | **no consumer / producer** |
| `ro.oplus.lightos` | `my_product/build.prop:102,127`, `my_stock/build.prop:17` — all `true` | **true** |
| `ro.oplus.os_type` | `my_stock/build.prop:22` = `light_low` | `light_low` |
| `ro.oplus.fusionlight` | `my_product/build.prop:95=false`, `:120=false`, **`:143=true`** | **true** (last duplicate wins) |
| `ro.oplus.gaussianlevel` | `my_product/build.prop:105,130` = `1` | **1** |
| `ro.oplus.animationlevel` | not set | `0` → `getPlatformAnimationLevel()` falls back to `1` via `IS_LIGHT_OS` |
| `debug.renderengine.graphite` | `vendor/build.prop:66=true`, **`:262=false`** | **false** (last duplicate wins) — and no consumer (WS 3.4 §3) |
| `ro.oplus.bufferqueue.count_minus1` | `my_product/build.prop:196` = `1` | `1` |
| `debug.sf.disable_backpressure` | `vendor/build.prop:173`, `my_product/build.prop:199` | `1` |
| `ro.oplus.ltw.ability_level` | `my_product/build.prop:251` = `light` | `light` |
| `ro.oplus.display.disable.volume_blur` | `my_product/build.prop:207` = `1` | `1` — **no consumer found** (see §5.3) |
| `ro.surface_flinger.supports_background_blur` | `getprop.txt:2734` = `1` | `1` |

Two duplicate-key cases are resolved by Android's `build.prop` "last assignment wins" semantics (`ro.oplus.fusionlight=false,false,true` → `true`; `debug.renderengine.graphite=true,…,false` → `false`); both match the live `getprop.txt`, which independently validates the precedence rule. Recorded so later phases do not re-litigate them.

---

## 4. Animation resource re-tiering (`OplusAnimationUtils.getPlatformAnimation`)

Windows/activity transitions are **not** selected by `persist.sys.oplus.anim_level`. They are selected by `OplusPlatformLevelUtils.getPlatformAnimationLevel()`, which on RMX3943 is **always `1`** (`ro.oplus.animationlevel` unset → `IS_LIGHT_OS=ro.oplus.lightos=true` → `LEVEL_LOW`, WS 3.3 §3.2). The resulting resource swap (`oplus-framework-res`, ids resolved from `res/values/public.xml`):

| Base resource (id) | Substituted at platformLevel 1 (id) |
|---|---|
| `oplus_open_slide_enter` (`201981966`) | `oplus_open_slide_enter_low` (`201982011`) |
| `oplus_open_slide_exit` (`201981969`) | `oplus_open_slide_exit_low` (`201982012`) |
| `oplus_close_slide_enter` (`201981972`) | `oplus_close_slide_enter_low` (`201982013`) |
| `oplus_close_slide_exit` (`201981973`) | `oplus_close_slide_exit_low` (`201982014`) |

Actual resource diff (`resources/oplus-framework-res/res/anim/`):

| Animation | Normal | `_low` (active on RMX3943) |
|---|---|---|
| `open_slide_enter` translate | 350 ms, `fromXDelta=100%`, interpolator `oplus_open_slide_enter_translate_interpolator` | **283 ms, `fromXDelta=25%`**, `…_low` interpolator |
| `open_slide_enter` alpha | 350 ms, `1.0 → 1.0` (no fade) | **100 ms, `0.0 → 1.0` (fade-in)** |
| `open_slide_exit` translate | 350 ms, `0% → -30%` | **283 ms, `0% → -6.5%`** |
| `open_slide_exit` alpha | 350 ms, `1.0 → 0.5` | **283 ms, `1.0 → 0.7`** |
| `close_slide_enter` translate | 350 ms, `-30% → 0%` | **162 ms, `-6.5% → 0%`** |
| `close_slide_enter` alpha | 350 ms, `0.5 → 1.0` | **162 ms, `0.7 → 1.0`** |
| `close_slide_exit` translate | 350 ms, `0% → 100%`, OPlus interpolator | **183 ms, `0% → 50%`, `@android:interpolator/linear`** |
| `close_slide_exit` alpha | 350 ms, `1.0 → 1.0` | **105 ms, `1.0 → 0.0`, `startOffset=78 ms`** |

**Consequence:** on RMX3943 the *window/activity* transition vocabulary is permanently the low-end 162–283 ms variant with 6.5 %/25 % travel and a *fade-in* on open, while the *in-app/launcher* springs are chosen from `persist.sys.oplus.anim_level` and become the flagship underdamped table at level 1 (WS 3.2 §2.2). The two transition languages are decoded from different inputs and can never be made to agree by changing `anim_level` alone — a structural cause of "level 1 looks broken/inconsistent" that is independent of GPU capability.

---

## 5. Blur consumers resolved against these settings

### 5.1 Volume panel (`VolumeMaterialCapability.resolve`, `SystemUI.apk`)
```java
blurDisabled = (ScrimUtil.isLowGaussianLevel(ctx) && !VolumeFeatureOption.isVolumeDynamicBlurEnable()) || superPowerSave;
baseEffectOk = z && (ScrimUtil.isMiddleGaussianLevel(ctx) || ScrimUtil.isHighGaussianLevel(ctx)) && !superPowerSave;
paintBackend = !z ? THEME_RES : blurDisabled ? SOLID : (z5 ? PLATFORM : VIEW_ROOT);
spotLightEnabled = baseEffectOk && FeatureOption.getEnableMaterialFeature() && MATERIAL_SPOTLIGHT_ENABLE;
```

| | `anim_level` 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| `isLowGaussianLevel` | false | false | **true** | **true** |
| `blurDisabled` (`volume_dynamic_blur` undeclared → `false`) | false | false | **true** | **true** |
| `baseEffectOk` | **true** | **true** | false | false |
| `paintBackend` | **PLATFORM** | **PLATFORM** | SOLID | SOLID |
| `spotLightEnabled` (needs `texture_effect.Enable`) | **false** | false | false | false |

So the volume panel is *not* "blur switched off globally": at level 1 it is routed to the **platform (SurfaceFlinger) blur backend** with the spotlight/stroke extras unavailable, and at levels 3/4 it degrades to `SOLID`.

### 5.2 `disable_volume_blur` — declared but unread
`com.android.systemui.disable_volume_blur` appears only as a constant (`FeatureOption.java:60`); no getter, no `isFeatureSupport` call, no other reference in SystemUI, OplusLauncher or any framework JAR. It is declared in `feature_com.android.systemui.xml` and therefore *looks* active in Phase 02 inventories, but it is inert in the code shipped on this build.

### 5.3 `ro.oplus.display.disable.volume_blur=1` — dangling producer
Referenced only as a constant in `VolumeFeatureOption.java:22`; no read site in SystemUI/OplusLauncher/framework JARs, and no occurrence in any of the 37 native binaries (`rg -a` over `dump/native/`, 0 hits). Recorded as **UNVERIFIED / possibly consumed by an unacquired package**; it must not be used to explain volume-panel behaviour on this firmware.

### 5.4 Wallpaper blur feature value
`my_product` declares `com.oplus.wallpapers.wallpaper_blur` with `args="int:0"`, i.e. the wallpaper package's own blur path is disabled on this profile; combined with `com.android.launcher.light_weight_os` → `isDisableWallPaperZoomOut() == true` (WS 3.2 §1.2) this removes wallpaper-blur as a compensating backdrop at *any* tier.

---

## 6. Effect on the open hypotheses (prompt §6)

- **#8 material settings present?** — `STATICALLY VERIFIED`: `system_material_blur_enable=1`, `system_material_blur_changed_by_user=1`, `animationBlurrySwitch=1`, `system_material_stroke_enable=0`; and the resource gates `coui_blur_enable=true` / `is_immersive_theme=false` are **not** overridden by the enabled SystemUI RRO. The material *feature* gate `com.oplus.appcompat.texture_effect.Enable`, however, is **undeclared → false**, which is the missing piece Phase 02.1 could not see.
- **#9 G2 corners / QS deformation coupled to material?** — `STATICALLY VERIFIED` as *independent*: `qs_deform_enable=true` and `TileDeformOutlineProvider` never reads it (WS 3.1 §3), `OplusSmoothRoundedManager.SMOOTH_ON` depends only on `anim_level < 3` and `DEFAULT_G1_WEIGHT`, whereas every COUI material state additionally requires the (false) texture feature and (0) stroke setting. Corner/deform therefore switch at level 1 **even though** the material decoration that is supposed to accompany them stays off.
- **#1 `anim_level=1` activates flagship implementations?** — now precisely bounded: it unlocks flagship *in-app* springs / HWUI backdrop / platform-blur volume panel, but **cannot** change window/activity anims (always `_low`, §4) and **cannot** enable COUI spotlight/stroke (§2).

---

## 7. Limitations

- Overlay *activation* state is taken from the `overlay_list.txt` snapshot; per-user overlay state (`cmd overlay list --user 0`) was out of scope in Phase 03.1, so a disabled-by-policy overlay could in principle be enabled per user. All animation-relevant overlays are `isStatic=true`, which makes this unlikely.
- Resource values were read from apktool-decoded `resources/` trees; `public.xml` id↔name mapping was validated against the `OplusAnimationUtils` numeric ids, but device-side resource-id churn (e.g. an OTA) would invalidate the numeric table.
- `com.oplus.appcompat.texture_effect.Enable` absence is proven only for the acquired config set (304 partition configs + `pm_features.txt` + `settings_*`). A dynamic `AppFeatureProvider` value pushed by an unacquired app cannot be excluded; no such provider row exists in the acquired data.
