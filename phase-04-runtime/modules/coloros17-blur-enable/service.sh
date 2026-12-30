#!/system/bin/sh
# Stage 2/3 levers. All disabled by default: uncomment one group at a time and reboot.
# Measure after each change; do not enable several at once.

# --- Stage 2: framework blur support (ro.oplus.gaussianlevel=1 -> 3) ---
# resetprop ro.oplus.gaussianlevel 3

# --- Stage 3: platform (window/activity) transition level: unset -> lightos fallback 1 ---
# resetprop ro.oplus.animationlevel 3

# --- Stage 1 (repeat after every boot): app features are re-imported from XML at boot,
#     so the gauss_blur_disabled row must be deleted again. Runs as root.
# content delete --uri content://com.oplus.customize.coreapp.configmanager.configprovider.AppFeatureProvider/app_feature --where _id=50

log -t blurmod "service.sh ran (no lever enabled)"
