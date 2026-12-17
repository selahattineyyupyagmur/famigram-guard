# Calibration of the normal behaviour

**Where the numbers come from.** Famigram-Sim's normal behaviour is assumed, not measured. Every number is in
`sim/configs/assumptions.yaml` with its source.

**The only real numbers used** are server-side *counts* from the closed test, read on 17 December 2026. Only totals
were requested from the database; no document, id, name, time stamp of a person or content was read, and nothing was
stored per user. They are far too small to fit a model: 16 accounts in 3 families, most of them one or two days old.

| Quantity | Count | Per user-day (about 21 user-days) | `base` | `tester_week` |
|---|---|---|---|---|
| Posts | 26 | 1.2 | see `results/` | see `results/` |
| Comments | 18 | 0.9 | | |
| Stories | 4 | 0.2 | | |
| Direct and group messages | 24 (date range not available) | at most 1.1 | | |

User-days are approximated as 5 accounts x 2 days + 11 accounts x 1 day. The first days of a new app are not typical,
some accounts may be my own test accounts, and reads were not measured at all. For this reason the counts define one
*alternative* setting (`tester_week`) and not the base setting.

**Sensitivity.** The comparison of methods is repeated under six settings: `base`, `tester_week`, `quiet`, `busy`,
`night_owls`, `unrelated_families`. The question is whether the *ranking* of the methods changes, not whether the
numbers stay equal.
