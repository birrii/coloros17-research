# ColorOS 17 — Internet Research & Modding Knowledge Base

> **Phase:** 01 → 05.4 — Phase 01 internet research & knowledge synthesis; Phase 02–03 offline firmware analysis; Phase 04 on-device runtime validation; Phase 05.1–05.4 LightOS architecture, dependency validation, hybrid design and owner observations. Trạng thái hiện hành, số liệu chuẩn và phán quyết: [`handoff.md`](handoff.md)  
> **Research Date:** 2026-12-30 (cập nhật 2026-12-31)  
> **Target Environment:** `realme 14x 5G` (`RMX3943` EU) · Firmware `RMX3943_17.0.0.110(EX01)` · ColorOS 17 (Android 17 / API 37) · MediaTek Dimensity 6300 (`MT6835` / Arm Mali-G57 MC2) · Root: KernelSU-Next

---

## Purpose

This knowledge base consolidates publicly available technical documentation, open-source ColorOS 16/17 modding implementations, AOSP Android 17 graphics/windowing changes, and multilingual community discoveries (English, Simplified Chinese, Russian, Vietnamese) to establish an evidence-classified foundation for Phase 2 firmware inspection and targeted modding.

## Evidence Classification Standard

Every significant technical claim in this repository is tagged with one of five evidence levels:

| Level | Definition |
|---|---|
| **Verified** | Directly supported by inspectable public source code, official documentation, or reproducible technical evidence. |
| **Strong evidence** | Supported by credible independent research or multiple consistent technical reports/implementations. |
| **Community reported** | Reported by community members (forums, blogs, issue trackers) without independent source-level verification. |
| **Hypothesis** | Technically plausible explanation inferred from adjacent versions/hardware requiring Phase 2 firmware verification. |
| **Unknown** | Insufficient publicly available evidence; queued for Phase 2 analysis. |

## Knowledge Base Directory Map

- **Meta & Index**
  - [research-log.md](research-log.md) — Chronological research methodology, search waves, and verification steps.
  - [sources.md](sources.md) — Master catalog of primary repositories, official docs, and community references with dates and reliability notes.
  - [findings-index.md](findings-index.md) — Cross-referenced index of verified classes, properties, XML flags, settings keys, and hooks.
- **Architecture**
  - [architecture/system-overview.md](architecture/system-overview.md) — Unified OPPO/OnePlus/realme ColorOS 17 architecture & Android 17 (API 37) baseline.
  - [architecture/oplus-framework.md](architecture/oplus-framework.md) — Proprietary OPlus framework JARs, feature managers, post-effect AGSL pipeline, and system services.
  - [architecture/component-map.md](architecture/component-map.md) — Exact package names, class paths, partition paths, and runtime dependencies.
- **Animation (Highest Priority)**
  - [animation/motion-architecture.md](animation/motion-architecture.md) — Living Flow Design, Fluid Motion, Flexible Feedback, Aurora/Luminous pipeline.
  - [animation/animation-tiers.md](animation/animation-tiers.md) — `persist.sys.oplus.anim_level`, `debug.systemui.anim_level`, and ColorOS 17 tier gating.
  - [animation/gesture-transitions.md](animation/gesture-transitions.md) — Quickstep, `FallbackSwipeHandler`, `MultiTriggerPanelView`, `FlexibleTaskController`, third-party launcher bugs.
  - [animation/spring-physics.md](animation/spring-physics.md) — `CustomRectFSpringAnim`, `MultiDynamicAnimation`, `LauncherContentAnimManager`, `AbsAnimation`, stiffness/damping hooks.
- **Visual Effects & Rendering**
  - [visual-effects/liquid-acrylic.md](visual-effects/liquid-acrylic.md) — Liquid Acrylic / Luminous Effect / Liquid Glass vs frosted acrylic trade-offs.
  - [visual-effects/blur-and-transparency.md](visual-effects/blur-and-transparency.md) — `com.oplus.posteffect.BlurDrawable`, `DrawableShader`, `BackgroundBlurDrawable`, `debug.systemui.gaussblur_level`, `ScrimUtil.DEBUG_LEVEL`.
  - [visual-effects/rendering.md](visual-effects/rendering.md) — SurfaceFlinger, RenderEngine (`SkiaGL`/`GaneshVk`/`GraphiteVk`), `KawaseBlurDualFilter`, `OplusRenderEffect`, `HardwareRenderer`.
- **Customization**
  - [customization/framework-modding.md](customization/framework-modding.md) — `libxposed` API 101/102, Zygisk Next / ReZygisk, KernelSU-Next 3.0+ meta-modules (`Mountify`/`Magic Mount`), `OplusFeatureConfigManager`.
  - [customization/resource-overlays.md](customization/resource-overlays.md) — `/my_product`, `/my_region`, `/my_heytap` RROs, XML bind-mounts (`com.oplus.app-features.xml`, `com.oplus.oplus-feature.xml`).
  - [customization/launcher.md](customization/launcher.md) — `OplusLauncher` (`com.android.launcher`) R8 obfuscation, `LayerBlurDrawable`, `RenderEffectDrawable`, `MultiOpenPreStartHelper`.
  - [customization/systemui.md](customization/systemui.md) — Status bar, Control Center (`OplusQSSimpleHeader`), Fluid Cloud (`CardBackgroundView`), notifications (`OplusCustomRow`), lockscreen.
  - [customization/themes.md](customization/themes.md) — `.theme` format, `com.oplus.uxdesign`, `com.heytap.themestore`, `OplusBaseFile.rejectTheme`, `/data/theme/`, `/system_ext/media/themeInner/`.
- **Device Capabilities**
  - [device-capabilities/classification.md](device-capabilities/classification.md) — OPlus tier segmentation, XML feature flags, `anim_level`, and Realme/OPlus hardware gating.
  - [device-capabilities/device-restrictions.md](device-capabilities/device-restrictions.md) — Hardware limits (Dimensity 6300 / Mali-G57 MC2 / LPDDR4X) vs software gates on `RMX3943` EU (`EX01`).
- **Performance**
  - [performance/laminar-flow-engine.md](performance/laminar-flow-engine.md) — Marketing vs verified technical reality: Laminar Flow / Tidal / Aurora / Luminous Rendering Engines.
  - [performance/optimization.md](performance/optimization.md) — `com.oplus.athena`, `sys_athena_config_list.xml`, `OplusUIFirstManager`, `Hans`/`OFreezer`, `oiface`, telemetry removal.
- **Ecosystem**
  - [ecosystem/projects.md](ecosystem/projects.md) — Major open-source ColorOS 16/17 projects (`ONextBox`, `c17-statusbar`, `ColorOS-Enhance`, `ThemeEnhancer`, `What-Color-OS`, `OShin`, `LuckyTool`, `Oxygen-Customizer`, etc.).
  - [ecosystem/modules.md](ecosystem/modules.md) — Detailed matrix of LSPosed & KernelSU modules, scopes, APIs, and ColorOS 17 status.
  - [ecosystem/tools.md](ecosystem/tools.md) — ADB/Shizuku utilities (`TrueColorOS`, `NukeColoros`, `matte`, `AnimLevel`, `homesnap`), symbol scanners (`find_launcher_symbols.py`), OTA tools.
- **Comparisons**
  - [comparisons/os-versions.md](comparisons/os-versions.md) — ColorOS 15 vs 16 vs 17, OxygenOS, realme UI convergence, and CN01 vs EX01/EUEX regional differences.
  - [comparisons/device-tiers.md](comparisons/device-tiers.md) — Flagship vs midrange vs budget (`RMX3943` / Dimensity 6300) capability & modding feasibility comparison.
- **Roadmap**
  - [roadmap/modding-opportunities.md](roadmap/modding-opportunities.md) — Ranked modding opportunities tailored to `RMX3943_17.0.0.110(EX01)` with KernelSU-Next.
  - [roadmap/compatibility-matrix.md](roadmap/compatibility-matrix.md) — Compatibility expectations across tools, modules, root/Xposed stacks, and target device constraints.
  - [roadmap/unresolved-questions.md](roadmap/unresolved-questions.md) — Technical gaps that cannot be resolved from public internet sources alone.
  - [roadmap/phase-2-proposal.md](roadmap/phase-2-proposal.md) — Non-destructive Phase 2 local firmware inspection plan (read-only extraction & verification checklist).
- **Phase 03 — Static Reverse Engineering of the acquired firmware**
  - [phase-03-static-reverse-engineering/root-cause-report.md](phase-03-static-reverse-engineering/root-cause-report.md) — Executive answer: why `persist.sys.oplus.anim_level=1` renders inconsistently on `RMX3943` (mixed-mode tier configuration).
  - [phase-03-static-reverse-engineering/animation-tier-matrix.md](phase-03-static-reverse-engineering/animation-tier-matrix.md) — 27-component × 4-tier behaviour matrix.
  - [phase-03-static-reverse-engineering/property-consumers.md](phase-03-static-reverse-engineering/property-consumers.md) · [feature-gate-precedence.md](phase-03-static-reverse-engineering/feature-gate-precedence.md) · [dependency-graph.md](phase-03-static-reverse-engineering/dependency-graph.md) · [hypothesis-verification.md](phase-03-static-reverse-engineering/hypothesis-verification.md)
  - [phase-03-static-reverse-engineering/workstream-reports/](phase-03-static-reverse-engineering/workstream-reports/) — per-workstream evidence ledgers (WS 3.1 SystemUI, 3.2 Launcher, 3.3 framework/services, 3.4 material/graphics, 3.5 resources/overlays/config, 3.6 reconciliation).
  - [phase-03-static-reverse-engineering/catalogues/overlays.md](phase-03-static-reverse-engineering/catalogues/overlays.md) — all 60 RRO overlays with target, priority, `isStatic` and activation state.
  - [phase-03-static-reverse-engineering/research.db](phase-03-static-reverse-engineering/research.db) · [evidence.jsonl](phase-03-static-reverse-engineering/evidence.jsonl) — structured evidence (findings, property/feature consumers, tier semantics, hypothesis checks).
- **Phase 04 — Runtime validation (device)**
  - [phase-04-runtime/README.md](phase-04-runtime/README.md) — environment snapshot, headline result, safety model.
  - [phase-04-runtime/findings.md](phase-04-runtime/findings.md) — F-4.01 … F-4.07 (SKU disable list, verified blur-engine chain, AppFeature SQLite provider, data-app export downgrade, BlurService facts, overlay-count reconciliation).
  - [phase-04-runtime/evidence-log.md](phase-04-runtime/evidence-log.md) — chronological lab notebook with every command and trimmed output.
  - [phase-04-runtime/experiment-plan.md](phase-04-runtime/experiment-plan.md) — staged plan 0 → 5 with decision gates and known unavoidable conflicts.
  - [phase-04-runtime/module.md](phase-04-runtime/module.md) · [modules/coloros17-blur-enable-v1.zip](phase-04-runtime/modules/coloros17-blur-enable-v1.zip) — Magisk module that removes `com.oplus.blur` from the SKU disable list (sha256 `c9d1531…8b146a`).
- **Phase 05 — LightOS architecture, dependency validation, hybrid design & owner observations**
  - [handoff.md](handoff.md) — **đọc trước tiên**: trạng thái hiện hành, kết luận đã chốt (`H1`–`H4`), số liệu chuẩn, phán quyết `CAP-01`/`CAP-04`/`CAP-12`, danh sách `ME-01`–`ME-15`, ranh giới an toàn và nhiệm vụ giới hạn kế tiếp.
  - [phase-05-lightos-architecture/README.md](phase-05-lightos-architecture/README.md) — kiến trúc phân tầng LightOS, `database/lightos.db`, `dependencies/graph.json`, 10 sơ đồ Mermaid, `animation/truth-table.md`, `blurnie/` (58 tệp).
  - [phase-05-2-dependency-validation/README.md](phase-05-2-dependency-validation/README.md) — kiểm định độc lập K3, `database/validation.db`, `dependencies/conflicts-C1-C6.md`, 14 điểm hiệu chỉnh Phase 05.1, test `7/7 PASS`.
  - [phase-05-3-hybrid-design/README.md](phase-05-3-hybrid-design/README.md) · [reports/decision.md](phase-05-3-hybrid-design/reports/decision.md) — baseline thiết kế hiện hành (chỉ tài liệu), hợp đồng phát hiện năng lực K3, bất biến *"không trong suốt mồ côi"*.
  - [phase-05-4-owner-observations/README.md](phase-05-4-owner-observations/README.md) — bằng chứng runtime từ chủ sở hữu: đóng `ME-10`, 2 ảnh đối chứng Control Center `anim_level 1–2` vs `3`.

---

## License

© 2026 **birrii** — nội dung nghiên cứu trong repository này (văn bản Markdown, cơ sở dữ liệu trích xuất, JSONL/CSV, script kiểm định, ảnh bằng chứng) được phát hành theo giấy phép [Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE).

Khi sử dụng lại, vui lòng ghi công theo Section 3(a) của giấy phép: nêu tên tác giả (`birrii`), dẫn liên kết tới repository này, dẫn liên kết tới giấy phép, và ghi rõ nếu bạn đã sửa đổi nội dung.

Ngoại lệ: APK/JAR, nhị phân firmware, dump phân vùng và mọi tài sản của bên thứ ba (OPPO / realme / OnePlus / MediaTek và các dự án mã nguồn mở được trích dẫn trong [`sources.md`](sources.md)) **không** thuộc phạm vi giấy phép này; bản quyền của chúng vẫn thuộc chủ sở hữu tương ứng.
