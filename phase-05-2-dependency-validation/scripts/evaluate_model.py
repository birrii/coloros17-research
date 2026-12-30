#!/usr/bin/env python3
"""
Bộ đánh giá logic 3 giá trị (Kleene: TRUE / FALSE / UNKNOWN) ngoại tuyến
cho mô hình phụ thuộc LightOS trên ColorOS 17 (Phase 05.2).

Không truy cập thiết bị thật, không chỉnh sửa dữ liệu Phase 01–05.1.
Bảo toàn chính xác tên gốc OEM: `oplus.software.windowanimaiton.light`, `HIGN_END`.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

# Hằng số logic 3 giá trị (Kleene K3)
TRUE = "TRUE"
FALSE = "FALSE"
UNKNOWN = "UNKNOWN"

VALID_K3 = {TRUE, FALSE, UNKNOWN}


def k_not(a: str) -> str:
    if a == TRUE:
        return FALSE
    if a == FALSE:
        return TRUE
    return UNKNOWN


def k_and(*vals: str) -> str:
    if any(v == FALSE for v in vals):
        return FALSE
    if all(v == TRUE for v in vals):
        return TRUE
    return UNKNOWN


def k_or(*vals: str) -> str:
    if any(v == TRUE for v in vals):
        return TRUE
    if all(v == FALSE for v in vals):
        return FALSE
    return UNKNOWN


def k_int(val: Any, default: int | None) -> int | str:
    """Mô phỏng `SystemProperties.getInt(key, default)` khi thiếu/rỗng/sai định dạng."""
    if val == UNKNOWN:
        return UNKNOWN
    if val is None or val == "":
        return UNKNOWN if default is None else default
    if isinstance(val, bool):
        return UNKNOWN
    if isinstance(val, int):
        return val
    try:
        return int(str(val).strip())
    except (ValueError, TypeError):
        return UNKNOWN if default is None else default


def k_bool_eq(val: Any, target: bool) -> str:
    if val == UNKNOWN or val is None:
        return UNKNOWN
    return TRUE if bool(val) is target else FALSE


def k_num_cmp(val: Any, op: str, threshold: int) -> str:
    if val == UNKNOWN or val is None:
        return UNKNOWN
    if not isinstance(val, int):
        return UNKNOWN
    if op == "<":
        return TRUE if val < threshold else FALSE
    if op == "<=":
        return TRUE if val <= threshold else FALSE
    if op == "==":
        return TRUE if val == threshold else FALSE
    if op == "!=":
        return TRUE if val != threshold else FALSE
    if op == ">":
        return TRUE if val > threshold else FALSE
    if op == ">=":
        return TRUE if val >= threshold else FALSE
    raise ValueError(f"Toán tử không hỗ trợ: {op}")


# Định nghĩa danh mục vị từ (predicates) ngoại tuyến
PREDICATES: list[dict[str, Any]] = [
    {
        "predicate_id": "P-01",
        "name": "platform_animation_level_is_low",
        "consumer": "com.oplus.util.OplusPlatformLevelUtils.getPlatformAnimationLevel",
        "domain": "classification",
        "expression": "ro.oplus.lightos == true OR ro.oplus.animationlevel <= 1 (unset -> 0)",
        "inputs": ["ro.oplus.lightos", "ro.oplus.animationlevel"],
        "timing": "system_server_boot_static",
        "source_finding": "F-3.3-02",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-02",
        "name": "fwk_blur_supported",
        "consumer": "com.android.server.wm.floathandle.OplusBlurViewUtils.isSupportBlur",
        "domain": "rendering",
        "expression": "ro.oplus.gaussianlevel > 1 AND ro.surface_flinger.supports_background_blur == 1",
        "inputs": ["ro.oplus.gaussianlevel", "ro.surface_flinger.supports_background_blur"],
        "timing": "per_call_with_static_platform_level",
        "source_finding": "F-3.3-07",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-03",
        "name": "scrim_transparent_colors",
        "consumer": "com.oplus.systemui.notification.color.MaterialColorManager.access$shouldSetTransparentColors",
        "domain": "systemui",
        "expression": "anim_level_sysui IN {1,2} OR (anim_level_sysui == 3 AND NOT is_keyguard_state)",
        "inputs": ["anim_level_sysui", "debug.systemui.gaussblur_level", "is_keyguard_state"],
        "timing": "systemui_clinit_cached",
        "source_finding": "F-3.1-04",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-04",
        "name": "blur_engine_init_allowed",
        "consumer": "com.oplus.systemui.blur.OplusBlurStartable.start",
        "domain": "rendering",
        "expression": "NOT com.android.systemui.gauss_blur_disabled AND NOT (isLowGaussianLevel AND NOT isLightOsGaussianLevel)",
        "inputs": ["com.android.systemui.gauss_blur_disabled", "anim_level_sysui", "ro.oplus.gaussianlevel"],
        "timing": "systemui_start",
        "source_finding": "F-3.1-05",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-05",
        "name": "blur_service_installed_and_bindable",
        "consumer": "com.oplus.blur.BlurService (via ServiceConnector.bindService)",
        "domain": "package_policy",
        "expression": "NOT app_v2_disables_blur AND blur_service_exported_ok",
        "inputs": ["app_v2_disables_blur", "blur_service_exported_ok"],
        "timing": "package_scan_boot",
        "source_finding": "F-4.01,F-4.02,F-4.04",
        "evidence_kind": "archived_target_runtime",
    },
    {
        "predicate_id": "P-06",
        "name": "live_blur_end_to_end_possible",
        "consumer": "SystemUI live blur pipeline (Blur.initBlur -> BlurService)",
        "domain": "rendering",
        "expression": "blur_engine_init_allowed AND blur_service_installed_and_bindable",
        "inputs": ["P-04", "P-05"],
        "timing": "runtime_service_bind",
        "source_finding": "F-4.02",
        "evidence_kind": "archived_target_runtime",
    },
    {
        "predicate_id": "P-07",
        "name": "view_blur_manager_returns_non",
        "consumer": "com.oplus.systemui.notification.blur.ViewBlurManager.decideBlurType",
        "domain": "systemui",
        "expression": "anim_level_sysui == 4 OR (anim_level_sysui IN {1,2} AND com.android.systemui.gauss_blur_disabled)",
        "inputs": ["anim_level_sysui", "com.android.systemui.gauss_blur_disabled"],
        "timing": "per_update_cached_tier",
        "source_finding": "F-3.1-03",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-08",
        "name": "launcher_flagship_springs",
        "consumer": "ta.gdw.gdw (Launcher spring table / ta.gdx vs ta.gdc)",
        "domain": "launcher",
        "expression": "anim_level_launcher <= 2",
        "inputs": ["anim_level_launcher"],
        "timing": "launcher_process_clinit",
        "source_finding": "F-3.2-04",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-09",
        "name": "launcher_requests_sf_blur",
        "consumer": "ui.gdg.gdi / com.android.quickstep.OplusDepthController.setBlur",
        "domain": "launcher",
        "expression": "anim_level_launcher <= 2 AND animationBlurrySwitch == 1",
        "inputs": ["anim_level_launcher", "animationBlurrySwitch"],
        "timing": "launcher_process_clinit_plus_setting",
        "source_finding": "F-3.2-02",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-10",
        "name": "launcher_light_recents_wallpaper",
        "consumer": "jj.gdd.gde (Launcher light_weight_os)",
        "domain": "launcher",
        "expression": "com.android.launcher.light_weight_os == true",
        "inputs": ["com.android.launcher.light_weight_os"],
        "timing": "launcher_process_clinit",
        "source_finding": "F-3.2-05",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-11",
        "name": "wm_low_anim_resources",
        "consumer": "com.oplus.util.OplusAnimationUtils.getPlatformAnimation",
        "domain": "window_manager",
        "expression": "platform_animation_level_is_low (oplus_*_slide_*_low 162-283 ms)",
        "inputs": ["P-01"],
        "timing": "system_server_boot_static",
        "source_finding": "F-3.5-03",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-12",
        "name": "wm_corner_radius_zero",
        "consumer": "com.android.server.wm.OplusWindowAnimationManager.getWindowCornerRadius",
        "domain": "window_manager",
        "expression": "oplus.software.windowanimaiton.light == true",
        "inputs": ["oplus.software.windowanimaiton.light"],
        "timing": "per_transition_feature_check",
        "source_finding": "F-3.3-08",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-13",
        "name": "fwk_smooth_rounded_corners_on",
        "consumer": "com.oplus.view.OplusSmoothRoundedManager / RoundCornerUtil.isSmoothRoundRectOn",
        "domain": "geometry",
        "expression": "anim_level_fwk < 3 AND default_smooth_weight != 200",
        "inputs": ["anim_level_fwk", "persist.sys.oplus.default_smooth_weight"],
        "timing": "process_clinit_cached",
        "source_finding": "F-3.1-09,F-3.3-06",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-14",
        "name": "popup_smooth_corner_inverted",
        "consumer": "com.android.internal.policy.InternalPopupWindowExtImpl.shouldUseSmoothCorner",
        "domain": "geometry",
        "expression": "anim_level_fwk > 3 (nghịch đảo: chỉ TRUE ở tier 4)",
        "inputs": ["anim_level_fwk"],
        "timing": "dynamic_per_popup",
        "source_finding": "F-3.3-06",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-15",
        "name": "coui_material_base_blur_on",
        "consumer": "com.coui.appcompat.COUIMaterialStateManager.updateState$coui_support_effect_release",
        "domain": "coui",
        "expression": "1 <= anim_level_sysui < 3 AND system_material_blur_enable == 1 AND coui_blur_enable == true AND NOT is_immersive_theme",
        "inputs": ["anim_level_sysui", "system_material_blur_enable", "coui_blur_enable", "is_immersive_theme"],
        "timing": "view_update_cached_tier",
        "source_finding": "F-3.5-01,F-3.5-02",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-16",
        "name": "coui_texture_lighting_enabled",
        "consumer": "com.coui.appcompat.COUIMaterialStateManager (spotlight/caustic/stroke)",
        "domain": "coui",
        "expression": "com.oplus.appcompat.texture_effect.Enable == true AND system_material_stroke_enable == 1",
        "inputs": ["com.oplus.appcompat.texture_effect.Enable", "system_material_stroke_enable"],
        "timing": "app_feature_plus_setting",
        "source_finding": "F-3.5-01",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-17",
        "name": "hwui_rendernode_backdrop_allowed",
        "consumer": "android.graphics.RenderNode.setBackgroundRenderEffect",
        "domain": "rendering",
        "expression": "anim_level_fwk <= 2",
        "inputs": ["anim_level_fwk"],
        "timing": "per_call_dynamic",
        "source_finding": "F-3.3-01",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-18",
        "name": "nms_is_low_anim_level_ux_boost",
        "consumer": "com.android.server.notification.NotificationManagerService.IS_LOW_ANIM_LEVEL",
        "domain": "non_ui_perf",
        "expression": "anim_level_ss >= 3",
        "inputs": ["anim_level_ss"],
        "timing": "system_server_boot_static",
        "source_finding": "F-3.3-05",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-19",
        "name": "view_cache_device_enabled",
        "consumer": "com.android.server.wm.viewcache.OplusViewCacheRusHelper.isDeviceEnableViewCache",
        "domain": "non_ui_perf",
        "expression": "anim_level_ss != 1",
        "inputs": ["anim_level_ss"],
        "timing": "system_server_boot_static",
        "source_finding": "F-3.3-09",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-20",
        "name": "seamless_transition_enabled",
        "consumer": "com.android.server.wm.OplusViewSeamlessTransition.isFeatureEnable",
        "domain": "window_manager",
        "expression": "anim_level_ss <= 3",
        "inputs": ["anim_level_ss"],
        "timing": "dynamic_with_cached_prop",
        "source_finding": "F-3.3-10",
        "evidence_kind": "target_static_code",
    },
    {
        "predicate_id": "P-21",
        "name": "mixed_transparent_without_blur",
        "consumer": "Cross-subsystem conflict C1 (SystemUI)",
        "domain": "conflict",
        "expression": "scrim_transparent_colors AND NOT live_blur_end_to_end_possible",
        "inputs": ["P-03", "P-06"],
        "timing": "composite_state",
        "source_finding": "C1,F-3.1-04,F-3.1-05,F-4.02",
        "evidence_kind": "model_prediction",
    },
    {
        "predicate_id": "P-22",
        "name": "ams_lightos_policy_active",
        "consumer": "AMS / process limit reader for ro.oplus.lightos.ams",
        "domain": "non_ui_perf",
        "expression": "ro.oplus.lightos.ams == true (chưa có consumer xác minh trong repo)",
        "inputs": ["ro.oplus.lightos.ams"],
        "timing": "unknown",
        "source_finding": "UNRESOLVED",
        "evidence_kind": "model_prediction",
    },
    {
        "predicate_id": "P-23",
        "name": "unirender_composeuni_active",
        "consumer": "com.android.server.wm.GlobalUniRenderRUSHelper",
        "domain": "rendering",
        "expression": "sys_global_uni_render_list_present == true",
        "inputs": ["sys_global_uni_render_list_present"],
        "timing": "boot_plus_rus_update",
        "source_finding": "F-3.3-14",
        "evidence_kind": "target_static_code",
    },
]


def evaluate_state(state: dict[str, Any]) -> dict[str, str]:
    """Đánh giá toàn bộ 23 vị từ trên một trạng thái đầu vào bằng logic 3 giá trị."""
    # Lấy giá trị anim_level riêng theo process (hỗ trợ kiểm thử lệch cache!)
    base_anim = k_int(state.get("persist.sys.oplus.anim_level", UNKNOWN), -1)
    anim_sysui_raw = state.get("anim_level_sysui", base_anim)
    dbg_gauss = k_int(state.get("debug.systemui.gaussblur_level", -1), -1)
    anim_sysui = dbg_gauss if isinstance(dbg_gauss, int) and dbg_gauss >= 0 else k_int(anim_sysui_raw, -1)
    anim_launcher = k_int(state.get("anim_level_launcher", base_anim), -1)
    anim_fwk = k_int(state.get("anim_level_fwk", base_anim), -1)
    anim_ss = k_int(state.get("anim_level_ss", base_anim), -1)

    ro_lightos = state.get("ro.oplus.lightos", UNKNOWN)
    ro_anim_level = k_int(state.get("ro.oplus.animationlevel", None), 0)
    ro_gauss = k_int(state.get("ro.oplus.gaussianlevel", UNKNOWN), None)
    ro_sf_blur = k_int(state.get("ro.surface_flinger.supports_background_blur", UNKNOWN), None)
    ro_lightos_ams = state.get("ro.oplus.lightos.ams", UNKNOWN)

    gauss_disabled = state.get("com.android.systemui.gauss_blur_disabled", UNKNOWN)
    win_light = state.get("oplus.software.windowanimaiton.light", UNKNOWN)
    lw_os = state.get("com.android.launcher.light_weight_os", UNKNOWN)
    tex_en = state.get("com.oplus.appcompat.texture_effect.Enable", UNKNOWN)
    mat_blur = k_int(state.get("system_material_blur_enable", UNKNOWN), None)
    mat_stroke = k_int(state.get("system_material_stroke_enable", UNKNOWN), None)
    anim_blur_sw = k_int(state.get("animationBlurrySwitch", UNKNOWN), None)
    coui_blur = state.get("coui_blur_enable", UNKNOWN)
    imm_theme = state.get("is_immersive_theme", UNKNOWN)
    def_weight = k_int(state.get("persist.sys.oplus.default_smooth_weight", UNKNOWN), 170)
    is_keyguard = state.get("is_keyguard_state", FALSE)
    app_v2_disable = state.get("app_v2_disables_blur", UNKNOWN)
    blur_exported = state.get("blur_service_exported_ok", UNKNOWN)
    uni_list = state.get("sys_global_uni_render_list_present", UNKNOWN)

    res: dict[str, str] = {}

    # P-01: OplusPlatformLevelUtils.getPlatformAnimationLevel() == 1 (LOW)
    res["P-01"] = k_or(k_bool_eq(ro_lightos, True), k_num_cmp(ro_anim_level, "<=", 1))
    # P-02: OplusBlurViewUtils.isSupportBlur()
    res["P-02"] = k_and(k_num_cmp(ro_gauss, ">", 1), k_num_cmp(ro_sf_blur, "==", 1))
    # P-03: ScrimUtil / MaterialColorManager transparent colors
    is_1_or_2 = k_or(k_num_cmp(anim_sysui, "==", 1), k_num_cmp(anim_sysui, "==", 2))
    is_3_non_kg = k_and(k_num_cmp(anim_sysui, "==", 3), k_not(k_bool_eq(is_keyguard, True)))
    res["P-03"] = k_or(is_1_or_2, is_3_non_kg)
    # P-04: OplusBlurStartable.start() allowed
    is_low_gauss = k_num_cmp(anim_sysui, ">=", 3)
    is_lightos_gauss = k_num_cmp(ro_gauss, "==", 1)
    res["P-04"] = k_and(
        k_not(k_bool_eq(gauss_disabled, True)),
        k_not(k_and(is_low_gauss, k_not(is_lightos_gauss))),
    )
    # P-05: BlurService installed and bindable
    res["P-05"] = k_and(k_not(k_bool_eq(app_v2_disable, True)), k_bool_eq(blur_exported, True))
    # P-06: End-to-end live blur possible
    res["P-06"] = k_and(res["P-04"], res["P-05"])
    # P-07: ViewBlurManager returns BlurTypeNon
    res["P-07"] = k_or(k_num_cmp(anim_sysui, "==", 4), k_and(is_1_or_2, k_bool_eq(gauss_disabled, True)))
    # P-08: Launcher flagship springs
    res["P-08"] = k_num_cmp(anim_launcher, "<=", 2)
    # P-09: Launcher requests SF blur
    res["P-09"] = k_and(k_num_cmp(anim_launcher, "<=", 2), k_num_cmp(anim_blur_sw, "==", 1))
    # P-10: Launcher light_weight_os
    res["P-10"] = k_bool_eq(lw_os, True)
    # P-11: WM _low animation resources
    res["P-11"] = res["P-01"]
    # P-12: WM corner radius 0.0f
    res["P-12"] = k_bool_eq(win_light, True)
    # P-13: Framework smooth rounded corners ON
    res["P-13"] = k_and(k_num_cmp(anim_fwk, "<", 3), k_num_cmp(def_weight, "!=", 200))
    # P-14: InternalPopupWindowExtImpl inverted (>3 only)
    res["P-14"] = k_num_cmp(anim_fwk, ">", 3)
    # P-15: COUI material base blur ON
    res["P-15"] = k_and(
        k_num_cmp(anim_sysui, ">=", 1),
        k_num_cmp(anim_sysui, "<", 3),
        k_num_cmp(mat_blur, "==", 1),
        k_bool_eq(coui_blur, True),
        k_not(k_bool_eq(imm_theme, True)),
    )
    # P-16: COUI texture/lighting enabled
    res["P-16"] = k_and(k_bool_eq(tex_en, True), k_num_cmp(mat_stroke, "==", 1))
    # P-17: HWUI RenderNode.setBackgroundRenderEffect allowed
    res["P-17"] = k_num_cmp(anim_fwk, "<=", 2)
    # P-18: NMS.IS_LOW_ANIM_LEVEL (UX boost preserved at >=3)
    res["P-18"] = k_num_cmp(anim_ss, ">=", 3)
    # P-19: OplusViewCacheRusHelper.isDeviceEnableViewCache (!=1)
    res["P-19"] = k_num_cmp(anim_ss, "!=", 1)
    # P-20: OplusViewSeamlessTransition.isFeatureEnable (<=3)
    res["P-20"] = k_num_cmp(anim_ss, "<=", 3)
    # P-21: Conflict C1 — transparent without blur
    res["P-21"] = k_and(res["P-03"], k_not(res["P-06"]))
    # P-22: ro.oplus.lightos.ams policy active (chưa có consumer xác minh)
    res["P-22"] = k_bool_eq(ro_lightos_ams, True)
    # P-23: UniRender / ComposeUni active
    res["P-23"] = k_bool_eq(uni_list, True)

    return res


def stock_base_state() -> dict[str, Any]:
    """Ảnh chụp trạng thái stock RMX3943_17.0.0.110(EX01), giữ nguyên các giá trị UNKNOWN."""
    return {
        "persist.sys.oplus.anim_level": 4,
        "debug.systemui.gaussblur_level": -1,
        "ro.oplus.lightos": True,
        "ro.oplus.lightos.ams": UNKNOWN,
        "ro.oplus.animationlevel": None,  # unset -> 0
        "ro.oplus.gaussianlevel": 1,
        "ro.surface_flinger.supports_background_blur": 1,
        "com.android.systemui.gauss_blur_disabled": True,
        "oplus.software.windowanimaiton.light": True,
        "com.android.launcher.light_weight_os": True,
        "com.oplus.appcompat.texture_effect.Enable": False,
        "system_material_blur_enable": 1,
        "system_material_stroke_enable": 0,
        "animationBlurrySwitch": 1,
        "coui_blur_enable": True,
        "is_immersive_theme": False,
        "persist.sys.oplus.default_smooth_weight": UNKNOWN,  # chưa pin runtime -> giữ UNKNOWN
        "is_keyguard_state": False,
        "app_v2_disables_blur": True,
        "blur_service_exported_ok": False,
        "sys_global_uni_render_list_present": False,
    }


def build_scenarios() -> list[dict[str, Any]]:
    base = stock_base_state()

    def variant(sid: str, group: str, desc: str, intervention_boundary: str, overrides: dict[str, Any]) -> dict[str, Any]:
        st = dict(base)
        st.update(overrides)
        return {
            "scenario_id": sid,
            "spec_group": group,
            "description": desc,
            "intervention_boundary": intervention_boundary,
            "synthetic": sid != "S1_stock_reconstructed",
            "inputs": st,
        }

    return [
        variant("S1_stock_reconstructed", "§13.1", "Ảnh chụp stock tái dựng (anim_level=4, giữ UNKNOWN)", "baseline_stock", {}),
        variant("S2_anim_level_1", "§13.2", "Chỉ đổi persist.sys.oplus.anim_level = 1 (HIGN_END)", "runtime_prop_change", {"persist.sys.oplus.anim_level": 1}),
        variant("S2_anim_level_2", "§13.2", "Chỉ đổi persist.sys.oplus.anim_level = 2 (MID_END)", "runtime_prop_change", {"persist.sys.oplus.anim_level": 2}),
        variant("S2_anim_level_3", "§13.2", "Chỉ đổi persist.sys.oplus.anim_level = 3 (LOW_END / live)", "runtime_prop_change", {"persist.sys.oplus.anim_level": 3}),
        variant("S2_anim_level_4", "§13.2", "Chỉ đổi persist.sys.oplus.anim_level = 4 (ULTRA_LOW_END / stock)", "runtime_prop_change", {"persist.sys.oplus.anim_level": 4}),
        variant("S3_lightos_classification_only", "§13.3", "Giả lập chỉ đổi ro.oplus.lightos=false & ro.oplus.animationlevel=3 (giữ khai báo độc lập)", "hypothetical_build_profile", {"ro.oplus.lightos": False, "ro.oplus.animationlevel": 3}),
        variant("S4_service_availability_only", "§13.4", "Giả lập chỉ đổi com.oplus.blur khả dụng (giữ gauss_blur_disabled=true)", "hypothetical_package_scan", {"app_v2_disables_blur": False, "blur_service_exported_ok": True}),
        variant("S5_gate_material_only", "§13.5", "Đổi cổng vật liệu độc lập (texture_effect.Enable=true, stroke=1)", "runtime_appfeature_and_setting", {"com.oplus.appcompat.texture_effect.Enable": True, "system_material_stroke_enable": 1}),
        variant("S5_gate_launcher_only", "§13.5", "Đổi cổng Launcher độc lập (light_weight_os=false)", "runtime_appfeature", {"com.android.launcher.light_weight_os": False}),
        variant("S5_gate_framework_only", "§13.5", "Đổi cổng framework độc lập (windowanimaiton.light=false)", "hypothetical_build_feature", {"oplus.software.windowanimaiton.light": False}),
        variant("S5_gate_compositor_only", "§13.5", "Đổi cổng compositor/gaussian độc lập (ro.oplus.gaussianlevel=3)", "hypothetical_build_profile", {"ro.oplus.gaussianlevel": 3}),
        variant("S6_mixed_cache_ages", "§13.6", "Lệch tuổi cache: SystemUI restart ở 1, Launcher/system_server còn cache 3", "partial_process_restart", {"persist.sys.oplus.anim_level": 3, "anim_level_sysui": 1, "anim_level_launcher": 3, "anim_level_fwk": 3, "anim_level_ss": 3}),
        variant("S6_synchronized_reads", "§13.6", "Đọc đồng bộ: toàn bộ tiến trình khởi động lại ở anim_level=1", "full_reboot_sync", {"persist.sys.oplus.anim_level": 1, "anim_level_sysui": 1, "anim_level_launcher": 1, "anim_level_fwk": 1, "anim_level_ss": 1}),
        variant("S7_backend_loss_after_transparent", "§13.7", "Mất backend blur sau khi đã chọn bề mặt trong suốt ở anim_level=1", "runtime_backend_loss", {"persist.sys.oplus.anim_level": 1, "com.android.systemui.gauss_blur_disabled": False, "app_v2_disables_blur": True, "blur_service_exported_ok": False}),
        variant("S8_candidate_ui_hybrid", "§13.8", "Ứng viên UI-only hybrid (giữ nguyên non-UI stock: anim_level_ss=4, ro.oplus.lightos=true)", "synthetic_design_model", {"persist.sys.oplus.anim_level": 4, "anim_level_ss": 4, "anim_level_launcher": 1, "anim_level_sysui": 4, "anim_level_fwk": 4, "oplus.software.windowanimaiton.light": False, "com.android.launcher.light_weight_os": False}),
    ]


def evaluate_all_scenarios() -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    scenarios = build_scenarios()
    baseline_res = evaluate_state(scenarios[0]["inputs"])
    results: list[dict[str, Any]] = []

    for sc in scenarios:
        out = evaluate_state(sc["inputs"])
        changed = sorted([pid for pid, val in out.items() if val != baseline_res[pid]])
        unchanged = sorted([pid for pid, val in out.items() if val == baseline_res[pid] and val != UNKNOWN])
        indeterminate = sorted([pid for pid, val in out.items() if val == UNKNOWN])
        results.append(
            {
                "scenario_id": sc["scenario_id"],
                "spec_group": sc["spec_group"],
                "synthetic": sc["synthetic"],
                "predicate_values": out,
                "changed_vs_stock": changed,
                "unchanged_determined": unchanged,
                "indeterminate": indeterminate,
            }
        )
    return scenarios, results


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Chạy bộ đánh giá logic 3 giá trị ngoại tuyến Phase 05.2.")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parents[1] / "model",
        help="Thư mục xuất predicates.jsonl, scenarios.jsonl, results.jsonl",
    )
    args = parser.parse_args()
    scenarios, results = evaluate_all_scenarios()
    write_jsonl(args.output_dir / "predicates.jsonl", PREDICATES)
    write_jsonl(args.output_dir / "scenarios.jsonl", scenarios)
    write_jsonl(args.output_dir / "results.jsonl", results)
    print(f"Đã xuất {len(PREDICATES)} predicates, {len(scenarios)} scenarios, {len(results)} results vào {args.output_dir}")


if __name__ == "__main__":
    main()
