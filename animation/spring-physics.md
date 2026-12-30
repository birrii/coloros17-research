# Spring motion, velocity and resource candidates

**Verified** · [AndroidX SpringForce, updated 2026-12-08](https://developer.android.com/reference/androidx/dynamicanimation/animation/SpringForce), library 1.0.0 and later, generic Android. Stiffness governs restoring strength. Damping ratio governs oscillation decay. Below critical damping (ratio 1), overshoot is possible. At critical damping the response from rest settles without ringing. A zero ratio leaves sustained oscillations in the ideal model. These properties describe a library API. OPPO has disclosed no target constants in the [ColorOS 17 launch description, 2026-10-13](https://www.oppo.com/en/newsroom/press/oppo-color-os-17/).

## A concrete resource path worth checking later

**Verified** · AOSP Launcher3 [RectFSpringAnim, revision 533abfb, n.d.](https://android.googlesource.com/platform/packages/apps/Launcher3/%2B/533abfb4438a7becbffbcca169edb5a318aa9dcc/quickstep/src/com/android/quickstep/util/RectFSpringAnim.java) supports the following distinctions. No specific phone or release is implied.

| Channel | What the snapshot does | Why it matters |
|---|---|---|
| Position | Lines 222–245 convert px/ms to px/s, attenuate each component with OverScroll.dampedScroll and preserve sign. Separate FlingSpringAnim instances track center X and a selected Y anchor. | Release velocity is an input. Two same-distance swipes may settle differently. Velocity attenuation precedes spring damping. |
| Translation tuning | Lines 400–403 initialize both axes from swipe_up_rect_xy_stiffness and swipe_up_rect_xy_damping_ratio through a resource provider. | Separate axes can share defaults. This does not establish OEM resource names or overlay permission. |
| Size | Lines 247–268 use swipe_up_rect_scale_damping_ratio and choose swipe_up_rect_scale_higher_stiffness for landscape or tablet profiles, otherwise swipe_up_rect_scale_stiffness. Scale progress has a maximum of 1 and an initial velocity derived from Y and starting height. | A profile branch can be about geometry. It would be a mistake to label this branch a budget-device check. A cap can hide overshoot in one channel. |
| Moving endpoint | onTargetPositionChanged updates the X and Y destinations relative to current coordinates. | Target movement during a return need not require a full animation restart. This code alone cannot guarantee velocity continuity. |

**Hypothesis** · In a future read-only comparison, track center X, center Y, width and height separately, normalize by display dimensions and use timestamps. Compare portrait and landscape with similar release speeds. An overshooting width with a monotone center path suggests different channels. A fixed easing curve can also simulate bounce. A single video cannot identify a solver, unique stiffness or damping. A compressed button and a returning task should be analyzed separately.

**Unknown** · For RMX3943_17.0.0.110(EX01), neither the resource provider, overlay policy, exact motion solver nor a link from anim_level to these parameters has been verified. Confirm the consumer and resource resolution first.

## Interpolation and retargeting

**Verified** · Android [TimeInterpolator, 2026-12-17](https://developer.android.com/reference/android/animation/TimeInterpolator.html) maps elapsed fraction to interpolated fraction. AndroidX [SpringAnimation.animateToFinalPosition, 2026-12-08](https://developer.android.com/reference/androidx/dynamicanimation/animation/SpringAnimation) explicitly handles a moving endpoint between frames when a spring is already running. Both are generic APIs. To distinguish behaviors, compare normalized trajectories for different initial velocities and then introduce a second input mid-flight. The application can reset a timer, change duration, blend curves or use a spring, so this observation alone is insufficient to name the underlying API.

## A published comparison with numerical parameters

**Verified for third-party defaults only** · [Costben/coui17, n.d.](https://github.com/Costben/coui17) is a Compose Multiplatform fork. Its [navigation guide, n.d.](https://costben.github.io/coui17/guide/coui-nav) documents gesture commit and cancel with a damping ratio of 1 and stiffness 146. Commit takes release velocity with overshoot limiting. A programmatic step instead defaults to a 500 ms tween. Its [highlighted button, n.d.](https://costben.github.io/coui17/components/highlightediconbutton) uses a different parameterization, response 0.3 and damping 1.0. Comparing a response value directly to a stiffness constant would be meaningless without the conversion and time units.

The [Chinese GridSpringChain guide, n.d.](https://costben.github.io/coui17/zh_CN/components/gridspringchain) splits unconsumed drag into a damped distance and row-dependent displacement, then uses a settling engine on release. A useful future discriminator is to plot row offsets at the same instant. A rigid panel translation leaves row spacing unchanged. A chain can change it. These are reproducible reference ideas for app components, with no evidence that Launcher or Control Center on RMX3943 embeds this library.
