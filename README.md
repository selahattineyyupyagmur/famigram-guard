# Famigram Guard — research repository

Graduation project (Fall 2026), Selahattin Eyyüp Yağmur.
*Famigram Guard: A Privacy-Preserving Trust and Safety Framework for Private Family Social Networks, with
Family-Context Anomaly Detection of Misuse and Overuse.*

This repository holds the **research artefacts** of the project. The Famigram application itself (Flutter client,
Cloud Functions, security rules) lives in a separate private repository; it is a product under development and is
not published. Everything needed to check the research claims (frozen scenarios, schema, test summaries, simulator,
baselines and FCAD) is kept here.

| Folder | Content | Status |
|---|---|---|
| `scenarios/` | Attack-scenario specifications S1–S8 on a fixed template; held-out S4 and S7; brief for external authors | **Frozen (checkpoint C0)** |
| `scenarios/external/received/` | Eight external scenarios X1-X8 as received, with `PROVENANCE.md`; all held out | Frozen 17 Dec 2026 |
| `schema/` | Telemetry event schema v0 — the only input scenario authors may use | Frozen with the scenarios |
| `FREEZE.md` | SHA-256 of every frozen file | C0 |
| `plans/` | C1 plan with drop order, plan for reporting held-out results (written before the code); `SCOPE_AND_SCHEDULE_CHANGE.md` has the current dates | 17 Dec 2026 |
| `sim/` | Famigram-Sim: normal behaviour, injection of the six tuning scenarios; all assumptions in `sim/configs/assumptions.yaml` | Running |
| `baselines/` | B1 static rules, B2 Isolation Forest and LOF, B4 Tuor-style LSTM (`deep.py`); B3 DeepLog is in `fcad/sequence.py`, because it shares the sequence code | Running, default settings |
| `experiments/`, `results/` | Development runs on weeks 5-6; **all methods: `results/fcad_dev/SUMMARY.md`**; first baseline run: `results/dev/SUMMARY.md` | Development numbers only |
| `telemetry/` | Pseudonymised event record (HMAC ids, no content, 30-day expiry) with unit tests | Library only, not connected to any app |
| `docs/` | Calibration, labelling rules, unused draft consent text (the pilot was dropped) | Drafts |
| `evidence/` | Dated test summaries for Rounds 1 and 2 | 5 and 17 Dec 2026 |
| `fcad/` | FCAD: `METHOD.md` (written before its first result), reference frames, sequence model | Running, not tuned |

## Reproduce the development runs

```bash
pip install -r requirements.txt
python -m pytest -q                        # freeze hashes, scenario numbers, held-out lock, determinism
python -m experiments.run_dev --seeds 0 1 2 --settings all --reads both --out results/dev
python -m experiments.summarise
# all methods including FCAD (about 15 minutes on a laptop; scores are cached in cache/)
python -m experiments.scores --seeds 0 1 2 --settings base quiet tester_week night_owls unrelated_families busy
python -m experiments.evaluate --settings base quiet tester_week night_owls unrelated_families busy --out results/fcad_dev
python -m experiments.summarise_fcad
node --test telemetry/test/event_log.test.mjs
```

S4, S7 and X1-X8 cannot be injected and the final seeds cannot be run before checkpoint C3; the code refuses both.

## Freeze rule

Files listed in `FREEZE.md` are not edited after the freeze commit. A needed change is made as a *new* file
(e.g. `S3_spam_burst.v2.yaml`) with a written reason, and both versions are reported. Anyone can check integrity:

```bash
git log --follow scenarios/                 # first commit = freeze commit
sha256sum -c FREEZE.sha256 EXTERNAL.sha256  # every line must say OK
```
