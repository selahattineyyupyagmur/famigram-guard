# Famigram Guard — research repository

Graduation project (Fall 2026), Selahattin Eyyüp Yağmur.
*Famigram Guard: A Privacy-Preserving Trust and Safety Framework for Private Family Social Networks, with
Family-Context Anomaly Detection of Misuse and Overuse.*

This repository holds the **research artefacts** of the project. The Famigram application itself (Flutter client,
Cloud Functions, security rules) lives in a separate private repository; it is a product under development and is
not published. Everything needed to check the research claims (frozen scenarios, schema, test
summary, and later the simulator, baselines and FCAD code) is kept here.

| Folder | Content | Status |
|---|---|---|
| `scenarios/` | Attack-scenario specifications S1–S8 on a fixed template; held-out S4 and S7; brief for external authors | **Frozen (checkpoint C0)** |
| `schema/` | Telemetry event schema v0 — the only input scenario authors may use | Frozen with the scenarios |
| `evidence/` | Aggregate figures used in the Round 1 report (details are kept private) | 5 Dec 2026 |
| `FREEZE.md` | SHA-256 of every frozen file | C0 |
| `sim/`, `baselines/`, `fcad/` | Simulator, baselines B1–B4, FCAD | Planned (C1–C2) |

## Freeze rule

Files listed in `FREEZE.md` are not edited after the freeze commit. A needed change is made as a *new* file
(e.g. `S3_spam_burst.v2.yaml`) with a written reason, and both versions are reported. Anyone can check integrity:

```bash
git log --follow scenarios/                 # first commit = freeze commit
sha256sum -c FREEZE.sha256                  # every line must say OK
```
