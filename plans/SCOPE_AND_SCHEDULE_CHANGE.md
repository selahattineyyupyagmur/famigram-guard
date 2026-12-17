# Change of scope and schedule (17 December 2026, before any detector exists)

This file replaces the dates and the pilot parts of the earlier plan files. Those files stay unchanged as a record.

## The pilot with real families is dropped

- Only two families use the app regularly; the proposal asks for at least three.
- Recording real people needs consent and possibly ethics approval, and would move the end of the project to spring.
- No behavioural data of real people is or will be collected for this project. The consent text in `docs/pilot/` is not used.

**RQ4 changes.** Before: false alarms on real, consenting families and whether the explanations name the right behaviours.
Now: false alarms on *simulated* normal families under the six simulator settings, and whether the explanations name the
behaviour that was injected. **The project therefore makes no claim about false alarms in real use.** This is its main
limitation.

**Consequences.** S1 is judged in the simulator only, with and without read events. The audit-log decision stays as the design for
a later live system; its feasibility test is no longer part of the project. The event log runs on the Firebase emulator only.

## New dates

| Checkpoint | Old date | New date | Done when |
|---|---|---|---|
| C1 | 31 Dec 2026 | 27 Dec 2026 | Event log on the emulator; S5 ping artefact checked; open numbers of X1-X8 fixed |
| C2 | 31 Jan 2027 | 3 Jan 2027 | FCAD, B3 and B4 run on the simulator |
| C3 | 28 Feb 2027 | 7 Jan 2027 | Configuration frozen, 10 final seeds, ablations, held-out and external scenarios run once |
| C4 | 31 Mar 2027 | 11 Jan 2027 | CERT r4.2; minimal graded response on the emulator |
| C5 | 30 Apr 2027 | 15 Jan 2027 | Final report and presentation |

If time runs short, items are dropped in this order: LOF in the final run, the 24 h / 1 h comparison for B3 and B4, the graded
response. Never dropped: FCAD, the four baselines, the 10 seeds, the single held-out run, CERT r4.2.
