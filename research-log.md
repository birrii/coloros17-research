# Research log · 30 December 2026

All passes used publicly accessible material or publicly indexed excerpts. No account-gated access, phone connection, local firmware extraction or execution of downloaded software was used. This is a point-in-time review, not a continuously running monitor.

| Pass | Work and queries | Result and adjustment |
|---|---|---|
| 1 · identity | Exact build string, RMX3943 with 17.0.0.110, EU declarations, realme security list, realme 14x ColorOS rollout, Oxygen Updater, 4PDA and Telegram | Established model identity and an Indian rollout reference. No exact EU build match. Kept owner context separate. |
| 2 · platform | AOSP TransitionController, Shell Transitions, OverviewProxyService, Launcher3 RectFSpringAnim, RRO, window blurs, RenderEngine, Perfetto | Kept revisions separate. Flagged Android 17 QPR2 and app target SDK boundaries. |
| 3 · release names | Parallel Animation, Seamless Animation, Living Flow, Laminar, Flux, OxygenOS 17, realme UI 8, EX01 | Compared OPPO launch pages against OnePlus EU/IN and realme India announcements. Used ColorOS 17 where the actual release does. |
| 4 · multilingual discovery | Chinese 满血动画, 侧滑跟手动画, 质感视效, 桌面, 弹簧, 模糊, 动画等级. Russian прошивка, размытие, анимации. Vietnamese hiệu ứng mờ, hoạt ảnh, mô đun. English tier, glass, startup and overlay queries. | Bilibili descriptions and Telegram posts used as leads. Coolapk yielded mainly landing pages. CSDN searches lacked a matched implementation. No useful exact-build XDA result. Vietnamese app research provided a historical framework dependency. |
| 5 · reference following | GitHub trees, release history, issues, GitLab listing, module authors, Chinese port credits, Reddit replies, 4PDA reports | Followed source references instead of counting forks as replications. Recorded installer/README conflicts and version floors. See [ecosystem search notes](ecosystem/tools.md). |
| 6 · contradiction check | Exact animation key with values 1–4, system material and stroke terms, Costben component pages, Chinese grid chain, live versus startup readers | Found a value-4 writer and a material reader claim. Neither supplies an EU enum. Compared original COUI fork documentation with AOSP and kept their constants separate. |
| 7 · synthesis | Check claims against build, model, app revision, scope and source role. Group by effect. | Created [compatibility decisions](roadmap/compatibility-matrix.md), [open questions](roadmap/unresolved-questions.md) and a read-only proposal. |

## Access limits

OnePlus and realme community pages sometimes returned a shell during direct access. Their publicly indexed text supports the quoted build labels, dates and claims only. Some GitHub results, Reddit threads, 4PDA, GitLab paths, Telegram and Bilibili material were available as snippets or metadata only. No unviewed video frames, private posts or unavailable attachments were treated as evidence. A URL in the source register can be a discovery lead, not a verified finding. Availability and mutable branch heads can change.

For subsequent updates retain the previous finding, add the exact revision and date, and identify which competing explanation the new source excludes. Count independent observations by origin, not URL count.
