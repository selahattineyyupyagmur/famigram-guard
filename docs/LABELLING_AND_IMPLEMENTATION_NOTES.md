# Notes on implementing the frozen scenarios (frozen files unchanged)

| Scenario | Point that the frozen text leaves open | Choice |
|---|---|---|
| all | "windows that overlap the episode" when an episode lasts several days | An episode is the list of its active intervals (for S8: each night session). A window is positive if it overlaps an active interval and contains at least one event of the actor |
| S1 | A family has at most 30 members, high intensity needs 3,600 profiles | Family members first, then users of other families reached by search |
| S2 | Which hours are "normally inactive" | The three hours in a row with the fewest events of the victim in weeks 1-4 |
| S3 | Server quotas would stop the high intensity | Quotas are **not** simulated, so the burst runs in full; this makes high intensity easier to detect than in the real system |
| S5 | "each plausible-looking" | The schema has no score value, so plausibility cannot be seen by any detector |
| S6 | Requests or invites | Episodes alternate between the two variants |
| S8 | Gradual drift | Equal extra time every night, as given in the intensity lines |
