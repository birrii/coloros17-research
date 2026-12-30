# Hardware limit, policy choice or implementation gap?

**Verified** · [global 14x specifications, n.d.](https://www.realme.com/global/realme-14x-5g/specs) give a 1,154,880-pixel panel at up to 120 Hz. At that maximum a display interval is 8.33 ms. At 60 Hz it is 16.67 ms. The advertised 180 Hz touch reporting maximum corresponds to a 5.56 ms period. These are independent clocks. None measures touch-to-photon latency, actual render rate or a sustained GPU limit.

**Verified** · [AOSP blur guidance, 16 Dec 2026](https://source.android.com/docs/core/display/window-blurs) distinguishes pre-QPR2 device support from runtime loss of window blur. It explicitly removes the older compositor property in Android 17 QPR2. An OEM can still choose a flat card design. **Unknown** · target QPR and vendor backports.

| Later observation | Leading hypothesis | Alternative to rule out |
|---|---|---|
| Smooth motion with persistent flat cards but a blurred backdrop | Per-surface style or notification policy | Opaque tint concealing an existing blur |
| Blur absent only with a specific wallpaper or power state | Runtime fallback | The source contains little high-frequency detail |
| Dropped frames rise with moving translucent area | Fill, bandwidth or composition cost | Concurrent decoding or background work |
| Corners jump at release without missed frames | Geometry or clip handoff | Recording artifacts or an intentional change of shape |
| No matching resource and no reader in the apparent app | Unsupported branch | Delegation to service, framework or plugin |

All rows are **Hypothesis**. Absence in a screenshot cannot prove artificial segmentation. Likewise, another device drawing an effect once does not prove sustained performance, power cost or thermal headroom here.
