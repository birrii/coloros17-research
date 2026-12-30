# Theme Engine, Icons & Personalization Architecture

## 1. Core Theme Packages & Storage Paths

| Component | Package / Path | Function | Evidence |
|---|---|---|---|
| **Wallpapers & Style** | `com.oplus.uxdesign` | Accent colors, icon shapes/packs, fonts, AOD, grid, theme application | **Verified** (`ThemeEnhancer`, [apkmirror.com](https://www.apkmirror.com/)) |
| **Theme Store** | `com.heytap.themestore` / `com.oplus.themestore` | Theme catalog, trial-theme timer/enforcement, "My Themes" | **Verified** (`ThemeEnhancer`, `ONextBox`) |
| **Inner System Themes** | `/system_ext/media/themeInner/` | Pre-installed system theme packages & fallback assets | **Strong evidence** ([github.com](https://github.com/), 4PDA) |
| **Active Per-App Theme Cache** | `/data/theme/<packageName>` | Active `.theme` resource archives loaded per target package (e.g., `/data/theme/com.android.settings`) | **Verified** (`ThemeEnhancer/AppThemeBackgrounds.java` reads `ZipFile("/data/theme/" + packageName)`) |
| **Wallpapers** | `com.oplus.wallpapers` | Live wallpapers, 3D VFX mesh (`com.oplus.vfxsdk.naive.coe.engine.NativeEngine`) | **Verified** (`ONextBox`) |

---

## 2. How Theme Enforcement & Night Mode Work Internally

Direct inspection of `ONextBox` (`ThemeNightResourcesHook.kt`) and `ThemeEnhancer` (`AppThemeBackgrounds.java`, `CHANGELOG.md`) reveals the exact theme resource resolution and trial-lock mechanisms:

### 2.1 Theme Rejection & Dark Mode Fallback (`ONextBox`)
- **`android.content.res.OplusBaseFile.rejectTheme(IResourcesImplExt, String)`** (on boot classpath) decides whether to reject custom theme assets (notably when Dark Mode is enabled, forcing third-party themes back to stock dark assets).
- **`android.content.res.OplusThemeResources.checkUpdate()`** triggers theme resource refreshes.
- **`com.oplus.theme.OplusThirdPartUtil.getDefaultTheme(int userId)`** checks if a non-default third-party theme is active.
- **Modding Hook:** Hooking `rejectTheme` to return `false` when `!OplusThirdPartUtil.getDefaultTheme(userId)` + deoptimizing `checkUpdate()` preserves third-party theme assets in Dark Mode (**Verified** — `ONextBox`, also implemented in `ColorOS-Enhance` v1.34.3+).

### 2.2 Trial Theme Reset & 3-Layer Theme Lock (`ThemeEnhancer`)
ColorOS Theme Store periodically resets unpurchased/trial themes in the background. `ThemeEnhancer` v1.0-preview blocks resets across three layers (**Verified**):
1. `UxDesignApplyGuard` inside `com.oplus.uxdesign`
2. `ThemeStoreApplyGuard` inside `com.heytap.themestore` (handles `applyType=3` third-party theme classification)
3. `DesktopWallpaperServerHook` inside `system_server` (`android`) to block background wallpaper reversion.

### 2.3 Per-App COUI Theme Surface Injection (`AppThemeBackgrounds.java`)
`ThemeEnhancer` demonstrates how ColorOS apps (`com.android.settings`, `com.android.contacts`, `com.android.mms`, `com.android.incallui`, `com.heytap.browser`) resolve themed backgrounds:
- Apps read nine-patch / bitmap assets from `/data/theme/<packageName>` and resolve named COUI color & drawable resources:
  - Colors: `coui_color_background`, `coui_color_background_with_card`, `coui_color_background_elevated`, `coui_color_card`, `coui_color_card_background`, `oplus_nav_bar_background`.
  - Drawables: `coui_window_background`, `coui_toolbar_bg`, `coui_list_preference_bg`, `pb_bg_dialer`, `mms_bg_main_page_card`, `card_list_item_{head,body,foot,full}_bg`.

---

## 3. Systemless Theme Modules & `.theme` Packages

- Community projects (e.g., `ColorOS-Themes` on GitHub) build `.theme` archives and use KernelSU/Magisk overlays into `/system_ext/media/themeInner/` to bypass trial timers and regional store restrictions without modifying system partitions (**Strong evidence** — [github.com](https://github.com/)).
- Icon customization hooks `Settings.Secure` `"com.oplus.icons.icon_config"` (`FoldHook.java`) and COUI / launcher icon drawables (`OplusUxIcon`) (**Verified**).
- On `RMX3943` EU (`EX01`), Theme Store availability and trial enforcement differ slightly from `CN01`, making Phase 2 verification of `com.heytap.themestore` vs `com.oplus.themestore` package presence necessary before applying CN-oriented theme locks.
