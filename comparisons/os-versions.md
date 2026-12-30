# Version and naming crosswalk

**Verified** means the brand used the wording in the cited release, with no binary equivalence implied. See [motion chronology](../animation/motion-architecture.md) for the OPPO launch sources and [engine audit](../performance/laminar-flow-engine.md) for workload claims.

| Generation | OPPO | OnePlus | realme |
|---|---|---|---|
| Android 15 era | [OPPO retrospective, 13 Oct 2026](https://www.oppo.com/en/newsroom/press/oppo-color-os-17/) · Parallel Animation | [OxygenOS 15, 24 Oct 2024](https://community.oneplus.com/thread/1707533368347852807) · interruptions across folders, components and widgets | [14x global spec, n.d.](https://www.realme.com/global/realme-14x-5g/specs) · realme UI 6.0. A [realme 12 post, 17 Feb 2025](https://c.realme.com/in/post-details/1891353578996568064) describes spring drag and volume limit feedback, **Community reported**. |
| Android 16 era | [OPPO retrospective, n.d.](https://www.oppo.com/en/newsroom/stories/oppo-color-os-17-smooth/) · Seamless Animation | [OnePlus 11 OxygenOS 16, updated 29 Dec 2025](https://community.oneplus.com/thread/2006886166569156612) · drag continuity and entry/exit anchors | [realme UI 7 roadmap, updated 8 Dec 2025](https://c.realme.com/global/post-details/1996868257114578944) · Android 16. [RMX5030 complaint, n.d.](https://c.realme.com/in/post-details/1991756140970569728) reports missing transparency, **Community reported**. |
| Android 17 era | [Find X10 debut, 13 Oct 2026](https://www.oppo.com/en/newsroom/press/oppo-color-os-17/) · Living Flow Design | [OnePlus 12 stable, Nov–Dec 2026](https://community.oneplus.com/thread/2256045259874107397) and [Nord CE6 Lite, Dec 2026](https://community.oneplus.com/thread/2270611340064194560) both use **ColorOS 17** | [realme announcement, 9 Oct 2026](https://c.realme.com/in/post-details/2108241072722284544) and [schedule, 5 Dec 2026](https://c.realme.com/in/post-details/2128836131603664896) use **ColorOS 17**. Indian schedule includes 14x. |

**Strong evidence** · the three brands converge on naming in these releases. [Russian coverage, 29 Oct 2026](https://4pda.to/2026/10/29/462730/realme_nachala_globalnyj_perekhod_na_coloros_17_chto_izmenitsya_dlya_polzovatelej/) is consistent with the primary announcements. Treat “OxygenOS 17” and “realme UI 8” as useful search aliases until a particular build is identified. It would be misleading to populate an OxygenOS 17 implementation column by copying OPPO claims.

## Transfer decision

- **Retain** Android resource mapping, animation state and timing analysis as methods.
- **Revalidate** all private component identities, app versions, cached tier decisions, regional XML and Settings entry points.
- **Retire for QPR2 upstream** the old compositor support property as a capability test, per [Android documentation, 16 Dec 2026](https://source.android.com/docs/core/display/window-blurs). Do not retroactively apply that decision to every 17.0 build.
- **Unresolved** whether earlier `anim_level` behavior survives in any specific EU process. See [contradictory reports](../animation/animation-tiers.md).
