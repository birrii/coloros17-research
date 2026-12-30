# Device Tier Comparison — Flagship vs. Midrange vs. Budget (`RMX3943`)

| Capability / Dimension | Flagship (`Find X9/X10`, `OnePlus 13/15`) | Midrange (`Reno`, `Nord`, `OnePlus Ace`) | Budget (`realme 14x 5G` / `RMX3943` EU) |
|---|---|---|---|
| **Typical SoC / GPU** | Snapdragon 8 Elite / Dimensity 9400–9500 (Adreno 830 / Immortalis-G925) | Snapdragon 7+ Gen 3 / Dimensity 8300–8400 | **Dimensity 6300 (`MT6835`) / Arm Mali-G57 MC2 (2 cores)** |
| **Display** | 1.5K–2K LTPO AMOLED (120Hz) | 1.5K AMOLED (120Hz) | **6.67" HD+ IPS LCD (120Hz)** |
| **Default `persist.sys.oplus.anim_level`** | `1` (Flagship) | `2` (or `1` on upper midrange) | `2` or `3` (**Hypothesis** — verify in Phase 2) |
| **Native Gaussian Blur / Liquid Acrylic** | Enabled across Control Center, Shade, Volume, Dock, Folders, Keyguard | Often partially enabled or reduced radius; sometimes stripped | Commonly stripped/opaque via `gauss_blur_disabled` & `system_material_blur_enable=0` (**Strong evidence**) |
| **AGSL Liquid Glass Mods (`ONextBox` / `ThemeEnhancer`)** | Runs smoothly at 120Hz with moderate battery cost | Viable for panels/QS; heavy full-screen capture adds noticeable heat | **High GPU/RAM cost for 7-tap capture shaders**; lightweight native `DrawableShader` / `BlurDrawable` toning + HD+ pixel count makes *selective* panel blur feasible (**Hypothesis**) |
| **Spring Physics & `CustomRectFSpringAnim` Tuning** | Full parallel + interruptible springs | Sometimes gated by `anim_level` or 2-app parallel cap | **CPU-bound lightweight math** — unlocking flagship springs & `MultiOpenGate` yields huge perceptual smoothness without heavy GPU cost |
| **Panoramic AOD (`Setting_AodState=2`)** | Native OLED low-power AOD | Native OLED AOD | **Physically unsuitable (IPS LCD backlight)** — do not enable |
| **3D Mesh Wallpapers (`NativeEngine`)** | Native | Often gated (`com.oplus.wallpapers.3d_wallpaper`) | Software-gated; runnable at HD+ with moderate wake/idle GPU draw |
| **Athena RAM Aggressiveness** | Moderate (12–24GB RAM + "Memory Background") | Moderate–High (8–12GB RAM) | **High** (6–8GB LPDDR4X); surgical VPN/FGS protection preferred over deleting `com.oplus.athena` |
| **LSPosed / Community Module Testing** | Primary dev targets (`OnePlus 13/15`, `Find X9 Ultra`, `PYK110`) | Secondary | **Rarely tested directly** — expect R8/resource differences and verify symbols offline before enabling Launcher/SystemUI hooks |
