# Motion architecture and the limits of product claims

**Decision for RMX3943 EU.** Investigate task transitions, local feedback and visual composition as separate systems. The public design progression describes increasingly broad continuity. It does not expose a single OPlus animation engine API, a stable vendor class map or a numeric setting controlling all three.

## Published changes

Each **Verified** label here covers what the manufacturer documents. It does not independently validate latency, implementation or coverage on the realme 14x.

| Release and original source | Verified product description | Boundary for the target |
|---|---|---|
| [ColorOS 15, Find X8 series](https://www.oppo.com/en/newsroom/stories/oppo-coloros-15-launch-smooth/), n.d. | OPPO attributes simultaneous animation and combining rendering tasks to Luminous Rendering Engine. Rebound is described for volume, icon dragging and shade pull-down. | Elastic feedback predates 17. The rendering engine name alone does not identify the thread or compositing path. |
| [ColorOS 16, Find X9 series announcement](https://www.oppo.com/en/newsroom/press/coloros-16-upcoming-global-unveil/), 2025-10-15 | Seamless Animation expands the emphasis to entering and exiting from Home, app drawer and search, gesture switching and widgets. OPPO describes native-app transitions anchored to the touch point. | Different entry points deserve separate tests. No proof of identical handling in third-party apps. |
| [realme UI 7.0 global](https://www.realme.com/global/realme-ui-7), n.d., models unspecified | Flux Engine is associated with parallel and interruptible effects. Footnote 3 qualifies laboratory results by software, hardware and use conditions. | Shared vocabulary cannot establish shared code or a compatible tier table. |
| [ColorOS 17 global, Find X10 series debut](https://www.oppo.com/en/newsroom/press/oppo-color-os-17/), 2026-10-13 | Living Flow Design groups Luminous Effect (lighting and translucency), Fluid Motion (transformation between states) and Flexible Feedback (button and toolbar compression, stretch and rebound). OPPO includes app transitions and Fluid Cloud in the experience. | This is evidence for behavior categories. Solver coefficients, frame deadlines, resource names and the EU budget-device subset remain **Unknown**. |

## Working architecture map

**Hypothesis** · Use the following divisions for analysis. The linked references verify Android examples, with no binary equivalence assumed for this phone.

1. **Selection.** A launch origin, current task, velocity and cancel state can influence destination. [Gesture transitions](gesture-transitions.md) lists concrete AOSP decision points.
2. **Trajectory.** Position and size may have different tuning. The upstream [spring implementation](spring-physics.md) exposes a resource-based path worth checking before investigating any global setting.
3. **Interruption.** A moving target, an accepted Shell merge and an independent button response can all look like instant adaptation. Diagnose first whether a second action changes the destination, the motion of the existing window, or only a local control.
4. **Composition.** Log background treatment, light response and corner clipping independently from geometry. A frame can show the correct trajectory with a missing visual treatment. [Community evidence](animation-tiers.md) is mixed on whether effects are coupled.

## Search record · 2026-12-30

English searches covered OPPO launch materials, realme UI 7.0, Launcher3, Shell, AndroidX, GitHub and model-specific community reports. Chinese queries included “ColorOS 17 动画 分级 低端机” and “动效 流体 阻尼”. The [Bilibili discussion by STRAY_洋葱, 2026-09-17](https://www.bilibili.com/video/BV1mneK6QEQ2) surfaced descriptive metadata only, so no frame-level or implementation claim was attributed to the video. A direct Coolapk search did not resolve the port author's original notes. Russian “anim_level realme анимации” with a 4PDA filter and Vietnamese “anim_level hoạt ảnh realme hiệu ứng” produced no useful independent target confirmation. Searches for the exact build prefix and realme 14x with the property returned no applicable indexed test. These are search limits, not evidence that a feature is absent.
