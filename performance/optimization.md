# Evaluating responsiveness without assuming an engine

**Scope.** Proposed observations for a later authorized study of RMX3943 EU. No measurements were taken. The Android mechanisms below are **Verified** references. Which of them OPPO customizes, and by how much, remains **Unknown**.

| Question | Technical reference | Useful outcome and limitation |
|---|---|---|
| Does touch feedback arrive on time? | [Perfetto FrameTimeline, n.d., Android 12+](https://perfetto.dev/docs/data-sources/frametimeline) distinguishes expected and actual application and SurfaceFlinger timing. BufferStuffing means queued frames can be presented late even when motion is smooth. | Compare delay to first visual movement separately from steady cadence and total duration. FrameTimeline alone misses the physical touch sampling interval and panel response. |
| Who missed a deadline? | [Perfetto jank types, n.d.](https://perfetto.dev/docs/data-sources/frametimeline) separates AppDeadlineMissed from SurfaceFlinger CPU and GPU misses. SurfaceFlinger can aggregate several layers. | Match frames by token and layer before attributing a delay. At 60/90/120 Hz nominal intervals are 16.67/11.11/8.33 ms, calculated as 1000 divided by Hz. Use actual expected timelines for changing refresh. |
| Did startup improve? | [Android startup metrics, updated 2026-11-16](https://developer.android.com/topic/performance/issues/launch-time) separates cold, warm and hot starts and distinguishes time to initial display from time to full display. | Report these separately and retain a first-interactive marker when available. Earlier splash or transition completion may hide delayed usable content. |
| Was a background app retained? | [AOSP lmkd, updated 2026-12-16](https://source.android.com/docs/core/perf/lmkd) describes pressure monitoring and terminating less essential processes. [OPPO launch claims, 2026-10-13](https://www.oppo.com/en/newsroom/press/oppo-color-os-17/) concern foreground/background coordination. | Record process continuity, restored user state, reload time and visible recents card separately. The last three do not establish process survival. No evidence ties Laminar to a particular kill threshold. |
| Did sustained work alter the result? | [AOSP thermal mitigation, updated 2026-12-16, Android 10+](https://source.android.com/docs/core/power/thermal-mitigation) documents public thermal severity via PowerManager. [Window blur guide, 2026-12-16](https://source.android.com/docs/core/display/window-blurs) documents battery-saver suppression. | Match ambient conditions, charging, brightness, battery mode and thermal state. Treat thermal severity as context, not a wattmeter. Preserve power and thermal safeguards. |

## Predeclare the comparison

**Proposed protocol.** Use one app version and dataset. Separate a cold launch, immediate reopen, return after a fixed app sequence, gesture reversal in mid-launch, and shade expansion over still versus moving detail. Establish repeatability on stock behavior first. Keep per-trial state and failed attempts. Alternate comparable conditions to reduce cache and heating order effects. Report trial counts, medians, ranges and missed-frame counts per displayed frame. Reserve tail percentiles for sufficiently large samples. An unmatched before/after factory reset or different SoC cannot isolate a scheduling effect.

**Independent evidence limit.** [Tom's Guide, 2026-12-28](https://www.tomsguide.com/phones/android-phones/ive-used-20-phones-in-2026-and-theres-been-one-standout-winner-for-me) found the Find X10 Pro Max smooth. Its review does not reproduce OPPO's app-retention or scheduling experiment. No matching controlled RMX3943 EU benchmark surfaced.

## Search record for visuals and performance · 2026-12-30

- English searches followed Liquid Acrylic reports to the Shelf version correction, then official Living Flow descriptions, Contour glow FAQs and realme P4/GT 7 posts. AOSP checks followed the cross-window guide to RenderEffect, compositor source and FrameTimeline.
- Chinese queries included 层流引擎, 潮汐引擎, 记忆后台, 控制中心 模糊 and 动效. The China product page was index-readable only. Launch coverage repeated manufacturer figures. Bilibili evidence was limited to the author's description.
- Russian searches for размытие шторки led to an [A5x discussion on 4PDA, n.d.](https://4pda.to/forum/index.php?showtopic=1110084&st=1380) with insufficient accessible context. Vietnamese searches for hiệu ứng trong suốt and làm mờ surfaced [a prelaunch repost, n.d.](https://tinhte.vn/thread/ro-ri-giao-dien-coloros-17-android-17.4119549/). Neither was used to establish a technical mechanism.
- Searches combining RMX3943, 14x, ColorOS 17, blur and Laminar produced no inspected implementation or controlled experiment on the exact build. Missing evidence is scoped to this search.

## Independent timing example with a narrow scope

**Community reported** · [Costben, n.d., COS17 reference device, build unspecified](https://costben.github.io/coui17/components/bottomfloatingaccessorynavigationbar) compares two interleaved sessions of 500 px drags in its own app. The median DrawFrame slice for Compose / system blur only / full material was 5.82 / 6.04 / 6.56 ms at 120 Hz and 8.97 / 9.39 / 10.46 ms at 90 Hz. The computed full-minus-Compose differences are 0.74 and 1.49 ms. The author reports small differences in missed frames. This is not a total display latency metric. It is a useful comparison design, with no transferable overhead estimate for EU SystemUI and no independent validation of Laminar.
