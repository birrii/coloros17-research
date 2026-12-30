# Compatibility decisions

**Target** · user-reported RMX3943 EU 17.0.0.110(EX01), Android 17 API 37, KernelSU-Next. Compatibility includes functional behavior, not just package installation. All third-party positive claims below remain **Community reported** for their named systems. No row is a target pass.

| Technique | Positive reference | EU decision | Missing evidence |
|---|---|---|---|
| Native Contour glow | [P4, 29 Nov 2026](https://c.realme.com/in/post-details/2127088718174081024) | Unknown, investigate first | Preference availability and material coverage |
| Android RRO | [AOSP, 16 Dec 2026](https://source.android.com/docs/core/runtime/rros) | Verified mechanism, target mapping unknown | Overlayable policy and selected values |
| Legacy background blur property | [AOSP, 16 Dec 2026](https://source.android.com/docs/core/display/window-blurs) | Removed in upstream 17 QPR2, earlier branch unresolved | Actual QPR and OEM divergence |
| Level 1 or 2 presets | [Divergent historical evidence](../animation/animation-tiers.md) | Unknown, no recommended value | Per-process semantics and baseline |
| Level 4 | [Bye-Blur script, n.d.](https://github.com/LeanxModulostk/Bye-Blur/blob/main/service.sh) | Verified writer only | Is it a distinct branch or fallback? |
| ColorOS++ 1.34.4 glass | [COS17 Launcher 17.6.3 portrait, 24 Dec 2026](https://github.com/Howard-Tse/ColorOS-Enhance/blob/main/CHANGELOG.md) | Unmatched | Launcher build, orientation, hook context |
| SC17 2.2.5 newer glass, editor and side-back extensions | [8 Dec 2026 releases](https://github.com/SANWU5/c17-statusbar/releases) | Supplied 17.0.0.110 falls below stated 17.0.1.200 under numeric ordering | Cross-brand version comparison is insufficient even if higher |
| Matte | [OnePlus 15 .102, n.d.](https://github.com/nathanrodrigues2111/matte) | Unknown | Notification reader and initialization |
| Oxygen Customizer | [Beta 214 notes and dependencies](../ecosystem/projects.md) | Unknown | Exact beta, ABI, injection API, app and plugin revisions |
| Bluryy | [Conflicting installer and README](../ecosystem/modules.md) | Hold | Actual XML schema, payload, mount mechanism and build support |
| What-Color-OS | [COS16, n.d.](https://github.com/AYwlilwYA/What-Color-OS) | Historical reference | Hardware buffer and effect API continuity |
| Debloat lists | [RMX5061 EEA and earlier artifacts](../ecosystem/tools.md) | No transfer | Package roles, dependent services and measured benefit |

The same regional suffix appears in multiple markets in [OnePlus releases](../comparisons/device-tiers.md). Match model, region, build, app versions, configuration and effect independently.
