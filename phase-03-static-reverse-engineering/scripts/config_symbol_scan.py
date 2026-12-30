#!/usr/bin/env python3
"""Phase 03.2 / WS 3.5 — symbol resolution scan over dump/config.

For each requested property / app-feature name, report every declaration or
reference found in the acquisition config tree, so partition precedence can be
established (my_product vs my_stock vs my_region vs vendor ...).

Usage: python3 config_symbol_scan.py [dump_config_dir] [out_json]
"""
import json
import os
import re
import sys

PROPS = [
    "persist.sys.oplus.anim_level", "sys.oplus.anim_level", "debug.systemui.anim_level",
    "sys.oplus.blur.level", "debug.systemui.gaussblur_level", "sys.oplus.device_level",
    "sys.oplus.high_end_device", "ro.oplus.lightos", "ro.oplus.os_type",
    "ro.oplus.fusionlight", "ro.oplus.gaussianlevel", "ro.oplus.animationlevel",
    "persist.sys.unirender.composeuni.enable", "sys.unirender.composeuni.boot",
    "sys.unirender.com.android.launcher.enable", "debug.renderengine.graphite",
    "ro.oplus.bufferqueue.count_minus1", "debug.sf.disable_backpressure",
    "persist.sys.oplus.upgrade_anim_level", "persist.sys.oplus.default_smooth_weight",
    "persist.sys.oplus.systemui.dynamic_blur", "ro.oplus.4gb_device",
    "ro.oplus.ltw.ability_level", "ro.oplus.display.disable.volume_blur",
    "persist.sys.oplus.blur.async_capture", "ro.oplus.sf.blurshot_double_buffer",
    "ro.surface_flinger.supports_background_blur", "ro.soc.model", "ro.separate.soft",
    "persist.wm.debug.spring_slide_anim", "debug.systemui.blur_level",
]

FEATURES = [
    "gauss_blur_disabled", "pan_view_gauss_blur_disabled", "disable_volume_blur",
    "light_weight_os", "OVERLAY_DISABLED", "home_gesture_light_animation",
    "oplus.software.windowanimaiton.light", "qs_deform_enable",
    "enable_soa_vfx_in_light_os", "apply_light_os_qs_tile",
    "system_material_blur_enable", "animationBlurrySwitch", "system_material_stroke_enable",
    "com.oplus.appcompat.texture_effect.Enable",
    "com.oplus.blur.support_upgrade_anim_material_blur",
    "oplus.software.adaptive_smooth_animation", "oplus.software.support_quick_launchapp",
    "com.android.launcher.device_rm", "com.android.launcher.animation_level_disable",
    "com.android.launcher.support_dynamic_blur", "com.android.launcher.light_animator",
    "com.android.launcher.rlm_c_animation_level",
    "oplus.software.windowanimaiton.low.end.config",
    "oplus.software.light.os", "light_os", "system_material_blur_changed_by_user",
]


def scan(root, needles):
    hits = {}
    for dirpath, _dirs, files in os.walk(root):
        for fn in files:
            path = os.path.join(dirpath, fn)
            if os.path.getsize(path) > 8 * 1024 * 1024:
                continue
            try:
                with open(path, encoding="utf-8", errors="replace") as f:
                    lines = f.readlines()
            except OSError:
                continue
            for i, line in enumerate(lines, 1):
                for n in needles:
                    if n in line:
                        hits.setdefault(n, []).append({
                            "file": os.path.relpath(path, root),
                            "line": i,
                            "text": line.strip()[:400],
                        })
    return hits


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "dump/config"
    out = sys.argv[2] if len(sys.argv) > 2 else "catalogues/config-symbols.json"
    props = scan(root, PROPS)
    feats = scan(root, FEATURES)
    data = {"props": props, "features": feats}
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=1)
    for group, name in ((props, "PROPS"), (feats, "FEATURES")):
        print("=====", name)
        for k in (PROPS if name == "PROPS" else FEATURES):
            v = group.get(k, [])
            print("%-52s %d hit(s)" % (k, len(v)))
            for h in v[:6]:
                print("      %s:%d  %s" % (h["file"], h["line"], h["text"][:150]))


if __name__ == "__main__":
    main()
