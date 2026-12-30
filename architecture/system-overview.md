# From a gesture to a displayed frame

**Verified · target identity.** [realme security list, n.d.](https://www.realme.com/global/legal/AndroidSecurityAdvisories) maps RMX3943 to 14x 5G. The [global specification, n.d.](https://www.realme.com/global/realme-14x-5g/specs) gives Dimensity 6300, ARM G57 MC2, 1604 × 720, up to 120 Hz display and 180 Hz touch reporting, and lists realme UI 6 on Android 15. This is a product specification, not a measurement of the EU unit.

**Verified · distribution scope.** [realme administrator, 9 Oct 2026](https://c.realme.com/in/post-details/2108241072722284544) names Android 17 and ColorOS 17. [Indian schedule, updated 5 Dec 2026](https://c.realme.com/in/post-details/2128836131603664896) lists 14x. [Android release notes, n.d.](https://developer.android.com/about/versions/17/release-notes) establish API 37. **Unknown** · the exact .110(EX01) EU image, quarterly revision, Launcher and SystemUI versions and KernelSU-Next runtime are supplied context. No matched public image metadata was located.

## Separate the control paths

| Responsibility | Evidence and boundary | Question for RMX3943 |
|---|---|---|
| Choose what a gesture means | **Verified** · upstream [OverviewProxyService 0059931, n.d.](https://android.googlesource.com/platform/frameworks/base/%2B/005993172f1163ad6fc7c69e2073dbd56b11087f/packages/SystemUI/src/com/android/systemui/recents/OverviewProxyService.java) connects to a configured Recents package. | Which package actually receives Overview gestures? |
| Collect participating windows | **Verified** · [TransitionController 44018e9, n.d.](https://android.googlesource.com/platform/frameworks/base/%2B/44018e9f517167510a728f84f90aa3013c0e0699/services/core/java/com/android/server/wm/TransitionController.java) separates collection and synchronization from playback. | Does a second launch wait, merge or proceed independently? |
| Choose an animation handler | **Verified** · [Shell ecbf52a, n.d.](https://android.googlesource.com/platform/frameworks/base/%2B/ecbf52a81dd7f5c07af8436b9fedcc88d62ac477/libs/WindowManager/Shell/src/com/android/wm/shell/transition/Transitions.java) provides remote registration, playback and merge callbacks. | Is the visual path local to Shell or delegated? |
| Present surfaces | **Verified** · [AOSP graphics overview, n.d.](https://source.android.com/docs/core/graphics/surfaceflinger-windowmanager) separates window metadata and SurfaceFlinger composition. | Was the buffer late, or did a timely frame contain the wrong geometry? |

These are separate upstream snapshots, not a single Android 17 checkout. A drag can update a launcher view without starting a window transition. Conversely, an app can finish its first frame while its window is still being transformed. **Hypothesis** · a visible jump near the return icon is a useful handoff marker. It does not identify the responsible process by itself.

See [component map](component-map.md), [gesture lifecycle](../animation/gesture-transitions.md) and [rendering](../visual-effects/rendering.md).
