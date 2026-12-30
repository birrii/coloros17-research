# SystemUI and Control Center

**Strong evidence · supported COS17 devices** · the [OnePlus November 2026 FAQ](https://community.oneplus.com/thread/2270059117848559616) links Contour glow to Home, Lock screen and Control Center. A [realme P4 report, 29 Nov 2026](https://c.realme.com/in/post-details/2127088718174081024) describes the feature too. Look for Home screen, Lock screen & style → More → Textured visual effects in applicable documentation. Grouped controls do not establish a single render pass or EU availability.

**Community reported** · [Matte, OnePlus 15 COS17.0.0.102, n.d.](https://github.com/nathanrodrigues2111/matte) attributes notification material selection to a startup decision in `ScrimUtil` involving `debug.systemui.gaussblur_level`. Its reported solid-card level 3 is unrelated evidence to the user's motion value 3. No common enum is established.

**Verified · third-party script text only** · [Bluryy v4.1, n.d.](https://github.com/Sairb1/bluryy/blob/main/customize.sh) references `/my_product/etc/extension/com.oplus.app-features.xml`, `com.android.systemui.light_os`, `com.android.systemui.apply_light_os_qs_tile`, `com.android.systemui.pan_view_gauss_blur_disabled` and `com.android.systemui.gauss_blur_disabled`. It also anticipates a BlurService payload under its own system_ext tree. This bundles multiple changes. A success report cannot attribute the result to one XML entry or establish a stock service.

**Community reported** · [lockscreen lyrics Bridge 5.1.2 release notes, Dec 2026](https://github.com/Xposed-Modules-Repo/io.github.andrealtb.lockscreenlyrics/releases) distinguish SystemUIPlugin 17.000.002 and 16.001.002. [SC17 release 2.2.5, 8 Dec 2026](https://github.com/SANWU5/c17-statusbar/releases) sets a 17.0.1.200 floor for specific glass, Control Center editor and edge-back plugin revisions. Do not generalize that floor to all functionality.

**Target question** · record notification card opacity, shade backdrop blur, quick tile silhouette, outline response and switch-over animation as five separate observations. A flat card over a blurred shade can be internally consistent.
