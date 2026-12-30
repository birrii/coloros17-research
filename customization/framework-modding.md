# Which layer could change this behavior?

| Goal | Candidate intervention surface | Evidence, scope and constraint |
|---|---|---|
| Match Settings in an independent control | Read resolved colors and dimensions in the app, retain native accessibility behavior | **Community reported** · [Color-Hand-Operation validation, 5 Nov 2026](https://github.com/FallmoonXD/Color-Hand-Operation/blob/main/docs/coloros-ui-validation.md), PKR110 Android 17. The author also describes extracted COUI control springs. No launcher constants supplied. |
| Change a static value | Existing resource eligible for an RRO | **Verified** · [AOSP, 16 Dec 2026](https://source.android.com/docs/core/runtime/rros). Requires a permitted mapping and a real consumer. |
| Expose a hidden preference | Settings controller plus downstream reader | **Community reported** · [COS17 clock project, n.d.](https://github.com/coolzyd9107/oplus_coloros17_status_bar_force_show_seconds). Requires matching LSPosed scopes. A visible switch alone proves little. |
| Alter per-frame behavior | Version-specific code in the process rendering the effect | **Community reported** · [COS16 shader project, n.d.](https://github.com/AYwlilwYA/What-Color-OS). Frame cost, plugin drift and SystemUI failure are significant risks. |
| Change a device profile | Vendor policy source and all consumers | **Unknown** for EU. [April 2025 conversion report](https://github.com/kooritea/oos2cos/issues/2) gives a reason to exclude broad regional replacements. |

**Verified · Android 17, target SDK 37+** · [Android behavior changes, n.d.](https://developer.android.com/about/versions/17/behavior-changes-17) introduce a lock-free MessageQueue with different private internals and restrict modification of static final fields via reflection or JNI. This is a concrete compatibility check for old tools. It does not establish whether a particular injection framework works. Record the host process, target SDK, class loader and plugin build separately. KernelSU-Next alone is insufficient evidence of any of these.

**Decision** · first prefer an independently rendered mock control to test motion hypotheses. Keep any later investigation of a system process contingent on an exact version match and a recovery plan. No deployment in Phase 1.
