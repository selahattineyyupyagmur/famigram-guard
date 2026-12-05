# Checkpoint C0 — scenario freeze

- **Frozen on:** 5 December 2026 (planned: 30 November 2026; 5 days late — reported in the Round 1 progress report).
- **Frozen files:** the 8 internal scenarios S1–S8, the template, the external-author brief and the event schema v0.
  SHA-256 of each file: `FREEZE.sha256`. The freeze commit is the commit that first adds these files.
- **No FCAD code existed at the time of the freeze.** The simulator, the baselines and FCAD are added in later commits,
  so the order is visible in the history.
- **Roles:** tuning scenarios S1, S2, S3, S5, S6, S8 · held-out S4 (DM harassment) and S7 (mass deletion), never used
  for tuning or model selection, evaluated once after the configuration freeze (C3) · external scenarios X1, X2, …
  (due 15 December 2026) are frozen on receipt and evaluated once.
- **Change rule:** a frozen file is never edited; a correction is a new versioned file with a written reason.
