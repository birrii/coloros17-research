# Theme, icon and lock-screen boundaries

**Verified · OPPO support guidance** · [lock-screen clock FAQ, n.d.](https://support.oppo.com/en/answer/?aid=2220964) explains that a downloaded theme can define its own lock-screen layout and override the user's clock selection. For ColorOS 15+ the documented editor sits within Wallpapers & Style. This gives a specific reason to record theme identity before diagnosing missing clock customization. EU realme theme catalog coverage remains **Unknown**.

**Verified · Android 13+** · [adaptive icon documentation, n.d.](https://developer.android.com/develop/ui/compose/system/icon_design_adaptive) separates foreground, background and a monochrome layer for themed icons. Support depends on launcher behavior and user theming. Themed tint, icon mask and the window outline during return-to-home should be evaluated separately.

**Community reported** · [Glyph, n.d.](https://github.com/Mangi-11/Glyph) distinguishes a tinted notification small icon from a full-color desktop theme icon. [Matte, COS17 OnePlus 15, n.d.](https://github.com/nathanrodrigues2111/matte) reports a separate material path for notification cards. An icon change cannot establish control over card translucency.

**Proposed comparison** · for the same application record Home icon, open folder, task card, notification, lock screen and return animation. Align captures by geometry, not wallpaper brightness. Keep font scale, dark mode and theme constant. Identify a clock layout issue before considering framework work.
