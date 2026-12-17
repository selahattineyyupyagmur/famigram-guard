# A giveaway in the simulator: missing heartbeats (17 December 2026)

**Suspicion (Round 2 draft, Section 9):** forged scores (S5) come without presence signals, while normal sessions have them.

**Check, simulator version 1, seeds 0-2.** Share of score events without an `active_ping` in the 30 minutes before:
normal 0.0%, forged 98.7-100%. One simple rule would separate them perfectly. The problem is wider than S5. Share of 1-hour windows without any ping
(seeds 0 and 1): normal 12%; S1 75-93%, S2 100%, S3 79%, S5 92-100%, S6 91-96%. The scenarios are written correctly (a script does not send
heartbeats). The mistake is on the normal side: a phone can also fail to report.

**Change (simulator version 2).** 5% of the users never report, and for 10% of the user-days the report is lost (both assumed). All
other events stay identical, because the loss has its own random stream. Now 14-15% of the normal scores have no recent ping.
A new setting `no_heartbeats` removes the signal for everybody, attackers included.

**Effect on the results** (mean PR-AUC, 3 development seeds, 24-hour windows):

| | version 1, base | version 2, base | version 2, no heartbeats |
|---|---|---|---|
| FCAD | 0.468 | 0.469 | 0.451 |
| FCAD without family frame | 0.468 | 0.469 | 0.451 |
| best baseline | 0.298 (B1, B4) | 0.298 (B1) | 0.337 (LOF) |

1. The lead of FCAD did not come from the giveaway.
2. S5 stays undetected by FCAD (0.001-0.002). LOF finds a part of it when there are no heartbeats at all (0.194, 24 h). This was not followed up.
3. The family frame still does not help: zero or negative in all 14 combinations of setting and window length.
4. **DeepLog is unstable on S3.** Its PR-AUC is either about 0.4-0.6 or about 0, depending on seed and setting, in both versions. The base
   value fell from 0.38 to 0.00 (1 h) for this reason, not because of the giveaway. Its score counts events outside the nine most likely ones, so a small change of the
   model moves a whole burst over or under the limit. Three seeds are too few for a statement about B3 on S3.

`results/fcad_dev` holds version 1 (the numbers of the Round 2 draft), `results/fcad_dev_v2` holds version 2. All later runs use version 2.
