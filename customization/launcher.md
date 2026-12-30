# Home, widget picker and Recents

**Verified · reference architecture** · [AOSP OverviewProxyService, revision 0059931, n.d.](https://android.googlesource.com/platform/frameworks/base/%2B/005993172f1163ad6fc7c69e2073dbd56b11087f/packages/SystemUI/src/com/android/systemui/recents/OverviewProxyService.java) derives a package from the configured Recents component for a Quickstep binding. A replacement default Home app alone is poor evidence of who owns swipe-up or a live task thumbnail.

**Community reported** · [OPPO widget launcher, n.d.](https://github.com/Nielk74/oppo-widget-launcher) reports a permission-free entry into the stock widget sheet on Find X9 Ultra PMA120, Android 16 / COS16.1. The author names `com.android.launcher.Launcher` and an undocumented state extra. This shows how a regional catalog and a standard picker can coexist. The entry is private to that implementation.

**Community reported** · [iput-object, n.d.](https://github.com/iput-object/Oplus-Launcher) advertises adjustable quality and dock blur for Android 15+. Contrast [ColorOS-Enhance 1.34.4, 24 Dec 2026](https://github.com/Howard-Tse/ColorOS-Enhance/blob/main/CHANGELOG.md), whose experimental desktop glass is documented specifically for COS17 Launcher 17.6.3 in portrait. The latter describes its own supported case, not a universal requirement for glass. Both leave RMX3943 unverified.

## Diagnostic split

- Icon launch versus task-card launch tests whether a source icon is required.
- Returning to a folder versus a direct icon changes the destination geometry while keeping the app constant.
- A gesture reversed before release tests cancellation. Reopening after release tests interruption of the settling animation.
- A changed default Home app introduces a routing variable. Prefer the stock configuration for the first comparison.

These are proposed observations. For interpretation see [motion](../animation/motion-architecture.md).
