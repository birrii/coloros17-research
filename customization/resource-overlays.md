# Runtime resource overlays

**Verified · Android platform** · [AOSP RRO specification, updated 16 Dec 2026](https://source.android.com/docs/core/runtime/rros). An RRO supplies alternate values for existing resources. It cannot ship executable code to implement missing animation logic. For Android 11+, an explicit resources map connects target and replacement resources. The package, target overlayable group where present, and policy must agree. No declared group does not imply unrestricted access.

## Resolve a suspected UI difference

1. Identify the owner of the value. A Settings label can describe a SystemUI effect while the drawable lives in a plugin.
2. Separate a resource reference from a constant, generated geometry or shader uniform. Only a resolved resource is a plausible mapping.
3. Check overlayable membership and policy, then mapping and enabled state for the relevant user. A mapping may still lose to a more specific configuration such as night or landscape.
4. Check order. Android 11+ uses `partition/overlay/config/config.xml` when provided. The documented increasing partition order is system, vendor, odm, oem, product, system_ext. Configuration within a partition also matters. This order **cannot** be applied to OPlus feature XML.
5. Distinguish a successfully resolved value from its visual use. A renderer may cache the value or select a different branch.

**Community reported** · [PKR110, 5 Nov 2026](https://github.com/FallmoonXD/Color-Hand-Operation/blob/main/docs/coloros-ui-validation.md) describes reuse of system-owned COUI colors and overlays. [OnePlus 15 .102, n.d.](https://github.com/nathanrodrigues2111/matte) reports notification backgrounds that did not follow custom theme colors. Both can be true because they address different resources.

**Unknown · RMX3943** · no verified overlayable name, mapping or eligible animation resource. A corner dimension or tint is worth tracing only if the target actually resolves it. A mod placing files over a directory via a mount is not, by that fact, an Android RRO.
