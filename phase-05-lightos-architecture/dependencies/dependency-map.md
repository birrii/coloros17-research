# Dependency Map — Phase 05.1 LightOS Architecture

Target: **realme 14x 5G** (`RMX3943` / `RE6092`), firmware `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.

Generated from verified Phase 02/03/04 evidence indexed in `phase-05-lightos-architecture/database/lightos.db` and `dependencies/graph.json`.

> **Graph summary:** 136 nodes, 109 edges (`102` verified edges in `verified-edges.jsonl`, `7` inferred/strong-evidence/hypothesis edges in `inferred-edges.jsonl`), `6` cross-subsystem conflicts (`C1`–`C6`).
> Exact OEM spellings preserved: `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Core LightOS Classification

```mermaid
flowchart TD
    PROF["Device profile: GDPR_realme-Light (RMX3943 / RE6092)"]
    P_LIGHT["ro.oplus.lightos = true"]
    P_OSTYPE["ro.oplus.os_type (light_base checks)"]
    P_ANIML["ro.oplus.animationlevel (unset = 0)"]
    P_GAUSSL["ro.oplus.gaussianlevel = 1"]
    P_4GB["ro.oplus.4gb_device"]
    APPV2["/my_stock/etc/config/app_v2.xml"]
    AFP["AppFeatureProvider (/data/system/config_feature.db)"]

    C_PLAT["OplusPlatformLevelUtils.clinit"]
    C_FO["FeatureOption.clinit (SystemUI)"]
    C_PMS["PackageManagerService (disables com.oplus.blur)"]
    C_SCRIM["ScrimUtil.clinit (SystemUI)"]

    OUT_ANIM["getPlatformAnimationLevel() = 1"]
    OUT_GAUSS["getPlatformGaussianLevel() = 1"]
    OUT_NOBLUR["com.oplus.blur not installed (memory=4,6,8)"]

    PROF --> P_LIGHT
    PROF --> P_GAUSSL
    PROF --> APPV2
    PROF --> AFP
    P_LIGHT --> C_PLAT
    P_ANIML --> C_PLAT
    P_GAUSSL --> C_PLAT
    C_PLAT --> OUT_ANIM
    C_PLAT --> OUT_GAUSS
    P_OSTYPE --> C_FO
    P_4GB --> C_SCRIM
    APPV2 --> C_PMS --> OUT_NOBLUR
```

---

## 2. Animation Classification

```mermaid
flowchart LR
    P_PERSIST["persist.sys.oplus.anim_level (1=HIGN_END, 2=MID_END, 3=LOW_END, 4=ULTRA_LOW_END)"]
    P_DBG["debug.systemui.anim_level (override)"]
    P_UPG["persist.sys.oplus.upgrade_anim_level"]
    P_RO_ANIM["ro.oplus.animationlevel (unset = 0)"]
    P_RO_LIGHT["ro.oplus.lightos = true"]
    F_WIN["oplus.software.windowanimaiton.light"]
    F_ADAPT["oplus.software.adaptive_smooth_animation"]

    PLAT["OplusPlatformLevelUtils.getPlatformAnimationLevel() = 1"]
    ADAPT["AdaptiveSmoothAnimUtils.clinit (LIGHT_OS = 3 or 4)"]
    SEAM["OplusViewSeamlessTransition.isFeatureEnable()"]
    RN["RenderNode.setBackgroundRenderEffect() (>2 rejected)"]
    COUI["COUIMaterialStateManager.getAnimLevelVersion()"]
    ROUND["RoundCornerUtil / OplusSmoothRoundedManager"]
    ACT["ActivityOptionsExtImpl.clinit"]
    WM["OplusWindowAnimationManager.getWindowCornerRadius()"]

    P_RO_ANIM --> PLAT
    P_RO_LIGHT --> PLAT
    P_PERSIST --> ADAPT
    F_ADAPT --> ADAPT
    P_PERSIST --> SEAM
    P_PERSIST --> RN
    P_PERSIST --> COUI
    P_PERSIST --> ROUND
    P_UPG --> ROUND
    P_PERSIST --> ACT
    P_DBG --> P_PERSIST
    F_WIN --> WM
```

---

## 3. Blur Classification

```mermaid
flowchart TD
    APPV2["app_v2.xml: disable com.oplus.blur (memory=4,6,8)"]
    PMS["PackageManagerService (com.oplus.blur absent)"]
    F_GAUSS["com.android.systemui.gauss_blur_disabled (_id=50)"]
    F_PAN["com.android.systemui.pan_view_gauss_blur_disabled (_id=231)"]
    P_GAUSS["ro.oplus.gaussianlevel = 1"]
    P_SF["ro.surface_flinger.supports_background_blur = 1"]
    P_DBG_G["debug.systemui.gaussblur_level (override)"]
    F_VOL["com.android.systemui.volume_dynamic_blur.enable"]

    START["OplusBlurStartable.start()"]
    CONN["BlurDrawableManager -> ServiceConnector.bindService()"]
    PLAT_BLUR["PlatformBlurManagerImpl.updatePlatformBlurState()"]
    VBM["ViewBlurManager.decideBlurType()"]
    OBVU["OplusBlurViewUtils.isSupportBlur()"]
    VOL["VolumeMaterialCapability.resolve()"]
    OUT_NON["BlurTypeNon / 0 of 160 SF layers blurred"]
    OUT_FALSE["Framework blur support = false"]

    APPV2 --> PMS
    F_GAUSS --> START
    F_PAN --> START
    START --> CONN
    PMS --> CONN
    CONN --> OUT_NON
    F_GAUSS --> PLAT_BLUR
    P_DBG_G --> VBM
    F_GAUSS --> VBM --> OUT_NON
    P_GAUSS --> OBVU
    P_SF --> OBVU
    OBVU --> OUT_FALSE
    F_VOL --> VOL
```

---

## 4. Material and Texture Selection

```mermaid
flowchart TD
    P_ANIM["persist.sys.oplus.anim_level"]
    S_BLUR["Settings.System.system_material_blur_enable = 1"]
    S_CHG["Settings.System.system_material_blur_changed_by_user = 1"]
    S_STROKE["Settings.System.system_material_stroke_enable = 0"]
    R_COUI["R.bool.coui_blur_enable = true"]
    R_IMM["R.bool.is_immersive_theme = false"]
    F_TEX["com.oplus.appcompat.texture_effect.Enable (ABSENT = false)"]
    F_UPG["com.oplus.blur.support_upgrade_anim_material_blur"]

    CSM["COUIMaterialStateManager.updateState$coui_support_effect_release"]
    MCM["MaterialColorManager.access$shouldSetTransparentColors"]
    NMC["NotificationMaterialColorExImpl.isSupported()"]
    QS["QsViewBackgroundKt.isMixColorSupport()"]

    OUT_BASE["COUI base blur branch enabled"]
    OUT_NOTEX["Spotlight / caustic / stroke disabled"]
    OUT_TRANS["Transparent fills (color = 0) at level 1/2 (or 3 non-keyguard)"]

    P_ANIM --> CSM
    S_BLUR --> CSM
    S_CHG --> CSM
    S_STROKE --> CSM
    R_COUI --> CSM
    R_IMM --> CSM
    F_TEX --> CSM
    F_UPG --> CSM
    CSM --> OUT_BASE
    CSM --> OUT_NOTEX
    P_ANIM --> MCM --> OUT_TRANS
    P_ANIM --> NMC
    P_ANIM --> QS
```

---

## 5. Launcher Behavior

```mermaid
flowchart LR
    P_ANIM["persist.sys.oplus.anim_level"]
    S_AB["Settings.System.animationBlurrySwitch = 1"]
    F_LW["com.android.launcher.light_weight_os"]
    F_OVL["com.android.launcher.OVERLAY_DISABLED"]
    F_RM["com.android.launcher.device_rm"]
    F_HG["com.android.launcher.home_gesture_light_animation"]
    F_QL["oplus.software.support_quick_launchapp"]

    GDG["ui.gdg.gda / gdi"]
    GDC["ui.gdc.gdb (and gde/gdh)"]
    GDW["ta.gdw.gdw (spring table)"]
    DEPTH["OplusDepthController.setBlur()"]
    JJ["jj.gdd.gdc / gdd / gde"]
    AFU["AppFeatureUtils.isRLMDevice / isHomeGestureLightAnimation"]

    OUT_SPR["Flagship underdamped springs (250/160, d=0.84 at <=2)"]
    OUT_BLUR["Requests SF blur radius & drops static blur fade"]
    OUT_LIGHT["Light recents / folder / wallpaper zoom off"]

    P_ANIM --> GDG
    S_AB --> GDG
    P_ANIM --> GDC
    F_QL --> GDC
    P_ANIM --> GDW --> OUT_SPR
    P_ANIM --> DEPTH --> OUT_BLUR
    GDG --> OUT_BLUR
    F_LW --> JJ --> OUT_LIGHT
    F_OVL --> JJ
    F_QL --> JJ
    F_RM --> AFU
    F_HG --> AFU
```

---

## 6. SystemUI Behavior

```mermaid
flowchart TD
    P_ANIM["persist.sys.oplus.anim_level"]
    P_DBG_G["debug.systemui.gaussblur_level"]
    P_DBG_A["debug.systemui.anim_level"]
    P_OSTYPE["ro.oplus.os_type"]
    F_LIGHT["com.android.systemui.light_os"]
    F_QS["com.android.systemui.apply_light_os_qs_tile"]
    F_SOA["com.android.systemui.enable_soa_vfx_in_light_os"]
    F_GAUSS["com.android.systemui.gauss_blur_disabled"]

    SCRIM["ScrimUtil.clinit (cached per process)"]
    FO["FeatureOption.clinit"]
    NFO["NotificationFeatureOption.clinit"]
    SCTRL["ScrimControllerExImp.refreshBehindDrawable()"]
    VBM["ViewBlurManager.decideBlurType()"]
    QSP["QSPanelAnimatorManager.init"]
    TILE["TileDeformOutlineProvider (ignores qs_deform_enable)"]

    P_ANIM --> SCRIM
    P_DBG_G --> SCRIM
    P_DBG_A --> SCRIM
    P_OSTYPE --> FO
    F_LIGHT --> FO
    F_QS --> FO
    F_SOA --> FO
    F_GAUSS --> NFO
    SCRIM --> SCTRL
    SCRIM --> VBM
    NFO --> VBM
    P_ANIM --> QSP
```

---

## 7. WindowManager Transitions

```mermaid
flowchart LR
    P_LIGHT["ro.oplus.lightos = true"]
    P_ANILVL["ro.oplus.animationlevel (unset = 0)"]
    P_ANIM["persist.sys.oplus.anim_level"]
    F_WIN["oplus.software.windowanimaiton.light"]
    F_LOW["oplus.software.windowanimaiton.low.end.config"]
    F_ADAPT["oplus.software.adaptive_smooth_animation"]

    PLAT["OplusPlatformLevelUtils.getPlatformAnimationLevel() = 1"]
    ANIMU["OplusAnimationUtils.getPlatformAnimation()"]
    WAM["OplusWindowAnimationManager.getWindowCornerRadius()"]
    ADAPT["AdaptiveSmoothAnimUtils.clinit"]
    SEAM["OplusViewSeamlessTransition.isFeatureEnable()"]
    POPUP["InternalPopupWindowExtImpl.shouldUseSmoothCorner()"]

    RES_LOW["oplus_*_slide_*_low (162-283 ms)"]
    CORNER_0["Window corner radius = 0.0f"]

    P_LIGHT --> PLAT
    P_ANILVL --> PLAT
    PLAT --> ANIMU
    F_LOW --> ANIMU
    ANIMU --> RES_LOW
    F_WIN --> WAM --> CORNER_0
    P_ANIM --> ADAPT
    F_ADAPT --> ADAPT
    P_ANIM --> SEAM
    P_ANIM --> POPUP
```

---

## 8. Performance-Related Side Effects

```mermaid
flowchart TD
    P_ANIM["persist.sys.oplus.anim_level"]
    P_UNI["persist.sys.unirender.composeuni.enable"]
    SYS_UNI_BOOT["sys.unirender.composeuni.boot = 0"]
    SYS_UNI_LNCH["sys.unirender.com.android.launcher.enable = 0"]
    CFG_UNI["sys_global_uni_render_list.xml (ABSENT)"]

    NMS["NotificationManagerService.clinit (IS_LOW_ANIM_LEVEL)"]
    VC["OplusViewCacheRusHelper.clinit (isDeviceEnableViewCache)"]
    UNI["GlobalUniRenderRUSHelper.resetOldProp()"]

    OUT_UX["Notification binder-thread UX boost (differs at >=3 vs 1-2)"]
    OUT_VC["ViewCache check enabled when anim_level != 1"]
    OUT_NOUNIR["UniRender / ComposeUni forced OFF"]

    P_ANIM --> NMS --> OUT_UX
    P_ANIM --> VC --> OUT_VC
    CFG_UNI --> UNI
    UNI --> P_UNI
    UNI --> SYS_UNI_BOOT
    UNI --> SYS_UNI_LNCH
    P_UNI --> OUT_NOUNIR
```

---

## 9. Configuration Initialization and Caching

```mermaid
flowchart LR
    BUILD["Build-time: my_product/build.prop & app_v2.xml"]
    BOOT["Boot: ConfigManager.execAppFeatureInit() -> config_feature.db"]
    SS["system_server: OplusPlatformLevelUtils / NMS / ViewCache / AdaptiveSmoothAnimUtils"]
    PROC_SYSUI["SystemUI start: ScrimUtil / FeatureOption / NotificationFeatureOption"]
    PROC_LNCH["Launcher start: ui.gdg / jj.gdd / ta.gdw"]
    DYN["Per-call / Dynamic: ViewBlurManager / VolumeMaterialCapability / RoundCornerUtil"]

    BUILD --> BOOT
    BOOT --> SS
    BOOT --> PROC_SYSUI
    BOOT --> PROC_LNCH
    SS --> DYN
    PROC_SYSUI --> DYN
    PROC_LNCH --> DYN
```

---

## 10. Cross-Subsystem Conflicts

```mermaid
flowchart TD
    C1_L["C1 LHS: ScrimUtil / MaterialColorManager transparent fills (color=0)"]
    C1_R["C1 RHS: gauss_blur_disabled + com.oplus.blur absent"]

    C2_L["C2 LHS: Launcher requests SF blur radius"]
    C2_R["C2 RHS: OplusBlurViewUtils.isSupportBlur() = false (gaussianlevel=1)"]

    C3_L["C3 LHS: OplusSmoothRoundedManager G2 smooth corners (anim_level < 3)"]
    C3_R["C3 RHS: OplusWindowAnimationManager corner = 0.0f (windowanimaiton.light)"]

    C4_L["C4 LHS: Launcher flagship springs (250/160, d=0.84)"]
    C4_R["C4 RHS: WM _low transitions 162-283 ms (lightos=true)"]

    C5_L["C5 LHS: Launcher drops static blur fallback fade"]
    C5_R["C5 RHS: Blur.initBlur skipped / BlurService disabled"]

    C6_L["C6 LHS: COUI base blur enabled (coui_blur_enable=true)"]
    C6_R["C6 RHS: texture_effect.Enable absent & stroke_enable=0"]

    C1_L -. "CONFLICTS_WITH" .-> C1_R
    C2_L -. "CONFLICTS_WITH" .-> C2_R
    C3_L -. "CONFLICTS_WITH" .-> C3_R
    C4_L -. "CONFLICTS_WITH" .-> C4_R
    C5_L -. "CONFLICTS_WITH" .-> C5_R
    C6_L -. "CONFLICTS_WITH" .-> C6_R
```
