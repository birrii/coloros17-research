# OPlus extensions and configuration provenance

**Strong evidence** · two independent implementation artifacts refer to the same regional XML name. [ColorFeatureEnhance documentation, n.d.](https://github.com/Itosang/ColorFeatureEnhance/blob/master/README.md) describes a **module's copy** for ColorOS 14/15 testing. The [oos2cos issue, 23 Apr 2025](https://github.com/kooritea/oos2cos/issues/2) describes a regional port. This corroborates historical naming, not load order, filesystem presence on Android 17 or compatibility.

| Relative path as published | Scope and limit |
|---|---|
| `my_product/etc/extension/com.oplus.app-features.xml` | [Editor layout, n.d.](https://github.com/Itosang/ColorFeatureEnhance/blob/master/README.md) · app-features collection. Consumer mappings remain unknown. |
| `my_product/etc/extension/com.oplus.oplus-feature.xml` | [Editor layout, n.d.](https://github.com/Itosang/ColorFeatureEnhance/blob/master/README.md) · a second product file. A matching string in two files cannot establish precedence. |
| `my_region/etc/extension/com.oplus.oplus-feature.xml` | [Port report, 2025](https://github.com/kooritea/oos2cos/issues/2) and [editor](https://github.com/Itosang/ColorFeatureEnhance/blob/master/README.md) · regional source, distinct from an Android RRO. |
| `system_ext/oplus/startup_config.xml` | **Community reported** · [PJV110 CN Android 16 public listing, n.d.](https://gitlab.com/rama-firmware-dumps/oppo/PJV110/-/blob/sys_mssi_64_cn_armv82-user-16-BP2A.250605.015-1767630260594-release-keys/system_ext/oplus/startup_config.xml). Filename only. No XML semantics or EU path inferred. |

**Community reported** · a [Vietnamese OPPO IR app portability write-up, n.d.](https://github.com/KhanhNguyen9872/IRRemote_Xposed/blob/main/walkthrough.md) describes failure to resolve `com.oplus.content.OplusFeatureConfigManager` in another environment. It identifies a vendor dependency in that app. It cannot establish which service backs the class on Android 17, or that Launcher uses it for motion.

**Unknown** · no public source here establishes a global OPlus capability resolver for RMX3943. Keep separate records for the declaring file, parser, returned value, caller, cached decision and later override. A Settings switch can be absent while a code path exists, or visible while the renderer ignores it. [Classification](../device-capabilities/classification.md) gives discriminating tests.
