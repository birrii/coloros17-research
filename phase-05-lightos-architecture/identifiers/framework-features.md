# OPlus Framework Features (`oplus-feature.xml`)

**Target firmware:** realme 14x 5G (`RMX3943` / `RE6092`), `RMX3943_17.0.0.110(EX01)`, ColorOS 17 / Android 17 (API 37), profile `GDPR_realme-Light`.  
**Resolver API:** `OplusFeatureConfigManager.hasFeature(String)` (served from `/my_product/etc/extension/com.oplus.oplus-feature.xml` and `/my_stock/etc/extension/com.oplus.oplus-feature.xml`).  
**Exact OEM spellings preserved:** `oplus.software.windowanimaiton.light`, `HIGN_END`.

---

## 1. Framework Feature Inventory

| # | Identifier (Exact Spelling) | Declaration / Partition | RMX3943 State | Comparison Builds | Consumer (`research.db`) | Default | Caching | Effect & Precedence | Evidence |
|---|---|---|---|---|---|---|---|---|---|
| 1 | `oplus.software.windowanimaiton.light` | `my_product/etc/extension/com.oplus.oplus-feature.xml` | `enabled` (`true`) | `OPLUS_OSSI_C15_LIGHT`: `enabled` | `oplus-services.jar` → `com.android.server.wm.OplusWindowAnimationManager.isLightOS` (`getWindowCornerRadius`) | `false` | static | Forces `cornerRadius = 0.0f` and disables rounded corners for XML window & rotation animations; **immune to `persist.sys.oplus.anim_level`** | `VERIFIED` (`F-3.3-08`) |
| 2 | `oplus.software.adaptive_smooth_animation` | `my_product` + `my_stock` (`com.oplus.oplus-feature.xml`) | `enabled` (`true`) | `PMX110_C17_CN`, `CPH2767_OOS16_IN`, `OPLUS_OSSI_C15_LIGHT`: all `enabled` | `oplus-services.jar` → `com.android.server.wm.AdaptiveSmoothAnimUtils.<clinit>` (and `GlobalUniRenderRUSHelper.matchesAnimAndDevice`) | `false` | static | Both partitions agree (`true`), no conflict. Required by UniRender matcher alongside `S_ANIMATION_LEVEL` (`F-3.3-14`) | `VERIFIED` (`F-3.3-04`, `F-3.3-14`) |
| 3 | `oplus.software.support_quick_launchapp` | `my_product` | `enabled` (`true`) | `OPLUS_OSSI_C15_LIGHT`: `enabled` | `OplusLauncher.apk` → `jj.gdd.gdc` | `false` | static | Combined via `jj.gdd.gdc() && ui.gdg.gdg()` (`F-3.2-03`) to pick light spring table `ta.gdc` (tiers 3/4) vs flagship `ta.gdx` (tiers 1/2) | `VERIFIED` (`F-3.2-03`) |
| 4 | `oplus.software.windowanimaiton.low.end.config` | **UNDECLARED** on RMX3943 | absent → `false` | — | `oplus-framework.jar` → `com.oplus.util.OplusAnimationUtils.getPlatformAnimation` | `false` | static | Preserves OEM typo `windowanimaiton`; undeclared on RMX3943 | `VERIFIED` (`feature-gate-precedence.md`) |
| 5 | `oplus.software.display.eyeprotect_paper_texture_support` | `coloros17.db` (`oplus-feature`) | `display_refresh` category | — | No animation/material consumer | `UNKNOWN` | `UNKNOWN` | Paper-texture eye-protection display feature; **unrelated** to `COUIMaterialStateManager` texture effects | `VERIFIED` (decl.) |

---

## 2. Notes on OEM Spelling & Typo Preservation

- **`oplus.software.windowanimaiton.light`** and **`oplus.software.windowanimaiton.low.end.config`** both spell `animation` as `animaiton`. This spelling is baked into both the XML feature declarations and `OplusFeatureConfigManager.hasFeature(...)` string literals inside `oplus-services.jar` / `oplus-framework.jar`.
- Do **not** normalize this spelling in queries, databases, or future capability checks.

## 3. Precedence & Independence

- `oplus.software.*` features checked via `OplusFeatureConfigManager.hasFeature()` are **out-of-band** from `persist.sys.oplus.anim_level`.
- Consequently, `oplus.software.windowanimaiton.light = true` keeps window animation corner radius pinned at `0.0f` even when `persist.sys.oplus.anim_level = 1` enables `RoundCornerUtil.isSmoothRoundRectOn() = true` (`F-3.1-09`) and `OplusSmoothRoundedManager.SMOOTH_ON = true` (`F-3.3-06`). This creates a **verified cross-subsystem geometry conflict** (see [precedence.md](../lifecycle/precedence.md)).
