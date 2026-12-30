# Component and dependency map

Every row describes its cited reference only. Package identifiers are candidates until matched to the EU build.

| Candidate | Role and dependency | Evidence and target boundary |
|---|---|---|
| `com.android.systemui` | Status clock, notification presentation. A redraw and a process initialization can observe different state. | **Community reported** · [clock module, COS17, n.d.](https://github.com/coolzyd9107/oplus_coloros17_status_bar_force_show_seconds) and [Matte, OnePlus 15 .102, n.d.](https://github.com/nathanrodrigues2111/matte). Verify plugin ownership separately. |
| `com.android.settings` | Exposes user preferences. A hidden Recents memory toggle is reported here. | **Community reported** · [COS17 project, n.d.](https://github.com/coolzyd9107/oplus_coloros17_status_bar_force_show_seconds). A preference controller need not draw the result. |
| `com.android.launcher` | Home and Recents in the same project. [Widget picker report, n.d.](https://github.com/Nielk74/oppo-widget-launcher) names `com.android.launcher.Launcher` on PMA120 16.1. | **Strong evidence** for recurring package name across [these projects, n.d.](https://github.com/coolzyd9107/oplus_coloros17_status_bar_force_show_seconds). No proof of identical activity or gestures on EU. |
| `android.intent.action.QUICKSTEP_SERVICE` | Service action scoped using `config_recentsComponentName`. | **Verified** · [AOSP 0059931, n.d.](https://android.googlesource.com/platform/frameworks/base/%2B/005993172f1163ad6fc7c69e2073dbd56b11087f/packages/SystemUI/src/com/android/systemui/recents/OverviewProxyService.java). Action, not an APK. |
| `com.android.server.wm.TransitionController` | Server-side collection and synchronization. | **Verified** · [AOSP 44018e9, n.d.](https://android.googlesource.com/platform/frameworks/base/%2B/44018e9f517167510a728f84f90aa3013c0e0699/services/core/java/com/android/server/wm/TransitionController.java). Class, not an installable component. |
| `com.android.wm.shell.transition.Transitions` | Selects or delegates playback, handles completion. | **Verified** · [AOSP ecbf52a, n.d.](https://android.googlesource.com/platform/frameworks/base/%2B/ecbf52a81dd7f5c07af8436b9fedcc88d62ac477/libs/WindowManager/Shell/src/com/android/wm/shell/transition/Transitions.java). Do not assume a separate Shell process. |
| `com.oplus.posteffect` | Vendor effects pipeline name reported by a shader mod. | **Community reported** · [What Color OS, COS16, n.d.](https://github.com/AYwlilwYA/What-Color-OS). Neither standalone package status nor COS17 persistence established. |
| `OverlayManagerService`, `idmap2` | Resolves overlay state and resource mappings. | **Verified** · [Android RRO documentation, 16 Dec 2026](https://source.android.com/docs/core/runtime/rros). Does not identify a vendor overlay target. |

Do not classify packages for removal from names alone. The Recents service and launcher are a case where the home screen still appearing would be an incomplete functional test.
