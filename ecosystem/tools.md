# Utilities, Rootless Enablers & Reverse-Engineering Tooling

## 1. Rootless / ADB / Shizuku ColorOS 17 Utilities

| Tool & URL | Mechanism | Documented Functions | Limitations |
|---|---|---|---|
| **TrueColorOS**<br>https://github.com/thedeadunknown/TrueColorOS | Built-in Wireless ADB pairing, Shizuku, or Root | Reads/writes `persist.sys.oplus.anim_level` (`1`/`2`/`3`), `debug.systemui.gaussblur_level=1` (gated on ColorOS 17+), `debug.systemui.anim_level=1`, `system_material_blur_enable`, `system_material_stroke_enable`, `animationBlurrySwitch`, 7-key Panoramic AOD, `wm density`, `am crash com.android.systemui`. | `debug.*` props and `wm density` reset on reboot without root boot script; Panoramic AOD unsafe on LCD (`RMX3943`). |
| **NukeColoros**<br>https://github.com/Aashu731/NukeColoros | Built-in Wireless ADB (`adb tcpip 5555` / Wireless Debugging) — no root, no Shizuku | Toggles `system_material_blur_enable`, `debug.systemui.gaussblur_level`, `debug.systemui.anim_level`; cleanly restores real `persist.sys.oplus.anim_level` when toggled off; includes QS reapply tile & boot reminder. | Cannot alter `persist.sys.oplus.anim_level` if vendor blocks unprivileged `setprop`; resets on reboot. |
| **Matte**<br>https://github.com/nathanrodrigues2111/matte | Shizuku or `matte.sh` ADB script | Writes `debug.systemui.gaussblur_level` = `3` (Dark), `4` (Grey), or `5` (Light) to disable ColorOS 17 glass notification cards and improve text contrast; `-1` restores stock glass. | Resets on reboot (includes Shizuku auto-reapply on refresh); `6` breaks notification shade. |
| **AnimLevel**<br>https://github.com/Unknown06901/AnimLevel | Shizuku or `su` fallback | Dedicated switcher for `persist.sys.oplus.anim_level` (`1`/`2`/`3`). | Requires reboot or SystemUI restart; Shizuku may lack write permission on locked builds. |
| **HomeSnap**<br>https://github.com/mostrowski123/homesnap | Shizuku (no root) | Ends ColorOS 17's ~1s post-swipe hidden delay on 3rd-party launchers (`17.0.0.101`, `17.0.2.301`). | Cuts closing app animation short; relies on internal Android API. |
| **Launcher Lag Guard**<br>https://github.com/fabien0008/launcher-lag-guard | Android Accessibility Service (no root, no ADB) | Post-boot task cleanup dismissing stock `com.android.launcher` Recents card on 3rd-party launchers. | Visible 2-second Recents sequence after first unlock. |

---

## 2. Firmware & Symbol Analysis Utilities (Relevant for Phase 2)

| Tool & URL | Purpose | How It Helps Phase 2 |
|---|---|---|
| **`find_launcher_symbols.py`** (inside `ColorOS17HomeToolkit`)<br>https://github.com/raj601822-debug/ColorOS17HomeToolkit | Python 3 + `androguard` offline DEX scanner | Automatically resolves R8-obfuscated `OplusLauncher` classes/methods/fields (`141+` symbols) from a stock `OplusLauncher.apk` and outputs Java tables + JSON. Zero runtime DexKit bloat! |
| **`dex_inspector.py` / `check_rom_contracts.py`** (inside `What-Color-OS`)<br>https://github.com/AYwlilwYA/What-Color-OS | Offline DEX/contract verification scripts | Validates ColorOS 16/17 class/field contracts (`Cos17Contract.kt`) and shader/blur symbols across firmware updates. |
| **OnePlus_Updater / OTA Tools**<br>https://github.com/WajahatNaeem056/OnePlus_Updater | Unpack/inspect OPlus payload OTA ZIPs | Extracts `boot.img`, `init_boot.img`, `my_product`, etc. from OTA URLs without full manual extraction (primarily OnePlus endpoints; standard `payload-dumper-go` works on extracted OTAs). |
| **Android-CN-To-Global-Toolkit**<br>https://github.com/Faferer/Android-CN-To-Global-Toolkit | Windows debloater/customizer (ColorOS 17 support) | Reference for safe vs unsafe package lists and CN-to-Global adjustments. |
| **TelemetryCleaner**<br>https://github.com/Eynnzerr/TelemetryCleaner | Shizuku privacy/telemetry package cleaner | Reference for `SystemHelper`, `RegService`, and OPlus telemetry packages. |
| **`cleanup-onextbox-props.sh`** (inside `ONextBox`)<br>https://github.com/MiToverG422/ONextBox | `resetprop -P` / `resetprop -p --delete` audit/cleanup | Reference for safe KernelSU/Magisk `resetprop` persistence hygiene (never delete `/data/property` manually). |
