# Findings and reading routes

| ID | Conclusion for RMX3943 | Strength and next record |
|---|---|---|
| F01 | RMX3943 identifies 14x 5G. Exact EU .110 provenance remains unconfirmed. | Verified model · [identity](architecture/system-overview.md) |
| F02 | Interruptibility includes gesture cancellation, retargeting and transition merging. | Verified upstream distinctions · [handoffs](animation/gesture-transitions.md) |
| F03 | Position and scale can have separate resource inputs. | Verified AOSP snapshot · [physics](animation/spring-physics.md) |
| F04 | Value 4 occurs in a public preset. No OEM mapping established. | Verified writer, unknown reader · [tiers](animation/animation-tiers.md) |
| F05 | A material implementation reports live stroke and shadow selection. | Community reported · [material](visual-effects/liquid-acrylic.md) |
| F06 | Contour glow links multiple surfaces on supported devices. | Strong evidence across references · [SystemUI](customization/systemui.md) |
| F07 | Window blur support changed at QPR2. Runtime policy still matters. | Verified upstream · [blur](visual-effects/blur-and-transparency.md) |
| F08 | Mapping a resource requires an eligible target. | Verified Android · [RRO](customization/resource-overlays.md) |
| F09 | Historical regional XML does not establish an EU capability profile. | Strong evidence for historical naming · [framework](architecture/oplus-framework.md) |
| F10 | OnePlus and realme announcements use ColorOS 17. | Verified naming · [crosswalk](comparisons/os-versions.md) |
| F11 | Laminar figures cannot predict EU frame times. | Unknown magnitude · [claim audit](performance/laminar-flow-engine.md) |
| F12 | Module compatibility can depend on launcher version, orientation and extension release. | Verified documentation · [matrix](roadmap/compatibility-matrix.md) |

## All 28 technical notes


### Animation

- [What does persist.sys.oplus.anim_level mean?](animation/animation-tiers.md)
- [From finger release to the next task](animation/gesture-transitions.md)
- [Motion architecture and the limits of product claims](animation/motion-architecture.md)
- [Spring motion, velocity and resource candidates](animation/spring-physics.md)

### Architecture

- [Component and dependency map](architecture/component-map.md)
- [OPlus extensions and configuration provenance](architecture/oplus-framework.md)
- [From a gesture to a displayed frame](architecture/system-overview.md)

### Comparisons

- [Cross-device controls](comparisons/device-tiers.md)
- [Version and naming crosswalk](comparisons/os-versions.md)

### Customization

- [Which layer could change this behavior?](customization/framework-modding.md)
- [Home, widget picker and Recents](customization/launcher.md)
- [Runtime resource overlays](customization/resource-overlays.md)
- [SystemUI and Control Center](customization/systemui.md)
- [Theme, icon and lock-screen boundaries](customization/themes.md)

### Device Capabilities

- [A capability record for each effect](device-capabilities/classification.md)
- [Hardware limit, policy choice or implementation gap?](device-capabilities/device-restrictions.md)

### Ecosystem

- [Module evidence and portability](ecosystem/modules.md)
- [Framework and UI projects](ecosystem/projects.md)
- [Supporting tools and research trail](ecosystem/tools.md)

### Performance

- [Separating scheduling from rendering](performance/laminar-flow-engine.md)
- [Evaluating responsiveness without assuming an engine](performance/optimization.md)

### Roadmap

- [Compatibility decisions](roadmap/compatibility-matrix.md)
- [Ranked opportunities for RMX3943 EU](roadmap/modding-opportunities.md)
- [Phase 2 proposal · read-only verification](roadmap/phase-2-proposal.md)
- [Open questions and falsifiable alternatives](roadmap/unresolved-questions.md)

### Visual Effects

- [Which pixels get blurred?](visual-effects/blur-and-transparency.md)
- [Liquid Acrylic and Contour glow](visual-effects/liquid-acrylic.md)
- [Rendering boundaries and effect ownership](visual-effects/rendering.md)

[Source register](sources.md) · [Research log](research-log.md) · [Overview](README.md)
