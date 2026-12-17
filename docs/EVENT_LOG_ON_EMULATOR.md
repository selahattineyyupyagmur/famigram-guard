# Event log, end to end on the Firebase emulator (17 December 2026)

**What runs:** test account -> REST write -> security rule -> trigger -> `buildEvent()` -> `event_log` -> CSV -> the feature code and
the sequence model that are also used for simulated events. It is a small **demo project** (`telemetry/emulator`), not the app. All
people and texts are invented.

**How to repeat:** `npm install` in `telemetry/emulator/functions`, then `node telemetry/emulator/run.mjs` (Java and the Firebase CLI
are needed; about one minute). Results: `results/telemetry_emulator/`.

| Check | Result |
|---|---|
| One action gives exactly one record with the right type, target class and actor | passed, 24 kinds of action and 5 sign-ins |
| Event types seen | 26 of 31 |
| Text, names, e-mail addresses, file paths or raw ids in the log | none |
| Signed-in client reads, writes or deletes the log | rejected (403) |
| Client writes in the name of somebody else | rejected (403) |
| Burst of 150 comments in under one second | 150 of 150 recorded, none twice |
| Delay from write to record in the burst | median about 0.5 s, 95% under 1 s (laptop, not the cloud) |

## What the emulator cannot show

1. **Reads** (`profile_view`, `wall_view`, `family_view`, `search_query`) need audit logs (`schema/read_telemetry_decision_v1.md`).
2. **`signin_region_change`** and a **second phone** on an existing account: the emulator gives every sign-in the same user agent
   and no region.
3. **Who made a write.** In the cloud the trigger receives the signed-in account. The emulator reports "unknown" and a placeholder.
   The demo therefore takes the actor from a field that a security rule forces to be the signed-in account. A deletion of somebody
   else's content by an admin (S7) can only be tested in the cloud.
4. **Cost and speed of the cloud.** The delay above says nothing about production.
