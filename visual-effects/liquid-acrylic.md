# Liquid Acrylic and Contour glow

**Strong evidence · best lead beyond properties.** On supported ColorOS 17 releases the documented preference is **Settings → Home screen, Lock screen & style → More → Textured visual effects → Contour glow**. The [OnePlus November FAQ, posted 2026-12-01](https://community.oneplus.com/thread/2270059117848559616) explicitly connects this to edge lighting and blur on Home, Lock screen and Control Center. [OPPO November Q&A, 2026-11, exact day unavailable](https://community.oppo.com/thread/2260576539198357504) also ties blur to this preference. An [Indian realme P4 account, 2026-11-29](https://c.realme.com/in/post-details/2127088718174081024) independently records the same path for edge lighting. Sources here use publicly indexed post text. The two brand FAQs may share editorial material. The P4 report does not independently confirm the strength of background blur.

**Unknown · RMX3943 EU.** A real settings path on a sibling phone does not guarantee a visible switch, identical localization, a common settings key or the same combination of effects on this build. This is the first UI concept worth checking in later authorized research. The links do not document a way to add a missing preference.

## Separating appearance from implementation

| Observation | Evidence and scope | Implication for the target |
|---|---|---|
| “Liquid acrylic” appeared as shorthand for subdued blur and rounding. | **Community reported** · [Notebookcheck, 2026-07-20, revised 2026-10-05](https://www.notebookcheck.net/ColorOS-17-design-elements-spotted-in-ColorOS-16-0-8.1346964.0.html) checked with the original poster. OnePlus Ace 5 ran ColorOS **16.0.8** with a Shelf component labeled 17. | Weak evidence about the final OS. Shelf version and system version can diverge. No identifiable shader or named acrylic service follows. |
| OPPO calls the design Living Flow, with Luminous Effect, Fluid Motion and Flexible Feedback. | **Verified** · [OPPO, 2026-10-13](https://www.oppo.com/en/newsroom/press/oppo-color-os-17/), global ColorOS 17, Find X10 launch family. | Search official terms alongside community names. Design specifications do not establish that every device renders all layers. |
| The music progress bar reacts to touch. The clock transitions across AOD, Lock screen and Home. Controls stretch, compress and rebound with varying gesture speed. | **Verified as advertised** · [OPPO technical story, n.d.](https://www.oppo.com/en/newsroom/stories/oppo-color-os-17-smooth/), ColorOS 17, supported OPPO devices. [realme GT 7 account, updated 2026-12-10](https://c.realme.com/in/post-details/2121520641390792704) describes speed-dependent motion and luminous edges. | Lighting, spatial motion and cross-screen handoff can be graded separately. Does not establish hardware pressure sensing or exact physics. |
| A user sees Contour glow without two other visual options. | **Community reported** · [Reno15 5G, ColorOS 17, 2026-12-14](https://community.oppo.com/thread/2280338560747831304), indexed text, build unspecified. | A reason to inventory individual controls, insufficient to rank the whole Reno line or prove a hardware gate. |
| A frosted Control Center was advertised before 17. | **Verified** · [realme UI 7 global, n.d.](https://www.realme.com/global/realme-ui-7), no specific RMX entitlement. | A pre-existing frosted backdrop and a missing dynamic edge highlight can coexist. |

**Unknown.** None of these sources demonstrates optical refraction via displaced sampling, a light source controlling every shadow, a specific vendor shader or a global intensity control. A [Find X10 Pro Max review, 2026-12-28](https://www.tomsguide.com/phones/android-phones/ive-used-20-phones-in-2026-and-theres-been-one-standout-winner-for-me) describes a glass-like appearance and smooth animations. It is an independent impression, with no measured optics or cost. See [pixel-level discriminators](blur-and-transparency.md).

## A concrete material model from an independent implementation

**Community reported** · [Costben floating navigation bar, n.d., ColorOS 17](https://costben.github.io/coui17/components/bottomfloatingaccessorynavigationbar) and [calibration notes, n.d.](https://costben.github.io/coui17/guide/specification) describe a reference implementation with distinct stages. The calibration guide mentions PKT110. No model is established for every individual measurement.

| Reported responsibility | Names as published | What to distinguish later |
|---|---|---|
| Blur and tint | `setBackgroundRenderEffect` | Loss of background detail versus an alpha-only change |
| Continuous corner and rim | `setCornerParams`, `setEdgeParams`, `setShadowParams` | Shape mismatch versus missing edge lighting |
| Lift | Caustic shadow or `level3b` spot fallback | Shadow type can change with an absent rim |
| Joining moving shapes | `setMetaBallChain` | Smoothly joined contours versus actual optical displacement |

The author describes `system_material_stroke_enable`, low-power state, `coui_blur_enable`, `is_immersive_theme` and `persist.sys.oplus.anim_level` among inputs. These identifiers have different roles. Do not assume each is a writable property. Their Compose fallback can render a similar silhouette if the platform path is absent. The reported switch away from `setBaseParams` removed an unintended shrink-and-rebound when opening an overlay. **Hypothesis** · a transient geometry glitch can originate in a material update even when the intended motion curve has not changed. There is no evidence that the stock EU Control Center uses that exact path.
