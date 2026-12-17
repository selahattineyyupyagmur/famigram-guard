# Schema note v1: how read events are collected (decision, 17 December 2026)

Addition to `event_schema_v0.md`, Section 5. The frozen file is not changed. The decision was due on 15 December 2026
and is recorded two days late.

## Problem

`profile_view`, `wall_view`, `family_view` and `search_query` carry the main signal of S1 and part of S2 and S4.
Firestore triggers see writes only.

## Options

| Option | Trusted? | Change to the app | Main problem |
|---|---|---|---|
| (a) Firestore **Data Access audit logs** (`DATA_READ`), exported to the event log | Yes, written by the platform; a modified client cannot switch them off | none | Volume; raw entries name documents, so they must be pseudonymised at once |
| (b) Reads through a callable function | Yes, if direct reads are forbidden | large | Slower profile screens, loses the offline cache, extra cost, new failure point |
| (c) Client reports | **No** | small | The attacker of S1 uses a modified client and simply does not report |

## Decision

**Option (a).** Option (c) is never used as a detector input.

How it will work: a log sink forwards only the read methods of the needed collections to a function. The function maps
the entry to one schema event, replaces user, target and family ids with HMAC-SHA-256 values and discards the raw
entry. Raw entries get the shortest retention the platform allows. Pseudonymised events expire after 30 days.

## What is not known yet (feasibility test in January, staging project, own test accounts only)

1. Whether the log entry identifies the Firebase user for every read method the mobile SDK uses, including listeners.
2. How many entries one screen creates, so that a screen visit is counted once.
3. Real size per entry and therefore the cost.

## If the feasibility test fails

Read features are removed from the live system and from the pilot, and the report says so. Option (b) is not started
before C3.

## How S1 is judged

| Where | What is measured for S1 |
|---|---|
| Famigram-Sim | Detection (PR-AUC, recall), **with and without read events**, so the dependence on this decision is visible |
| Staging project | One scripted S1 run per intensity on my own test accounts: is the trusted read signal complete? |
| Famigram-Pilot | **False alarms only.** No attack is run on real families, so no S1 detection rate is claimed from the pilot |

If reads were only available as client reports, S1 would be marked "not evaluable in the pilot", not "detected" or
"missed".
