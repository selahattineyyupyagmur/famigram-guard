# Brief for external scenario authors (deadline: 15 December 2026)

Thank you for helping. Your scenarios reduce the bias of one person writing both the simulator and the attacks.

**What you get:** only `schema/event_schema_v0.md` (what the detector can observe) and `scenarios/TEMPLATE.yaml`.
Please do **not** look at the internal scenarios S1–S8 or at the detector's features before writing.

**What to write:** at least one misuse, compromise or overuse scenario on a family social network, on the template:
actor, preconditions, event-level behaviour using only the schema's event types and target classes, three
intensities (low / medium / high), duration, harm, and the feature families you expect to change.
Anything realistic is welcome; it does not need to be detectable.

**What happens next:** I implement your scenario exactly as written. If something is unclear I ask you, and every
question and answer is logged in `scenarios/external/CLARIFICATIONS.md`. Your scenario is frozen (committed with a
hash) on receipt, is never used for tuning, and is evaluated once, after the configuration freeze (checkpoint C3).
You will be credited by name (or anonymously if you prefer) in the final report.
