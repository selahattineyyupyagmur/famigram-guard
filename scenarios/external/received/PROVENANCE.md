# External scenarios X1-X8: where they come from (17 December 2026)

- **Request:** posted on 17 December 2026 in a WhatsApp group of friends who test the app.
- **Ideas:** written by these friends. They stay anonymous, as the brief allows. The student did not write the ideas.
- **Editing:** a generative AI assistant turned the ideas into the template. Wording, structure and some numbers may therefore come
  from the assistant and not from the friends. This is why the eight files look alike.
- **Files:** stored exactly as received (`EXTERNAL.sha256`). Their own ids (S1-S8) clash with the internal scenarios, so
  they are called X1-X8 here. Text inside the files was not changed.
- **`role` field:** some files say "tuning". This is ignored. By the rule of the brief **all external scenarios are held
  out**: never used for tuning, run once after checkpoint C3.

## Limits of their independence

1. The authors are friends of the student and know the app as users.
2. The student and the AI assistant that writes the research code have read the scenarios *before* FCAD exists. No detector
   choice may be justified with X1-X8, but an indirect influence cannot be excluded.
3. Five of the eight resemble a scenario that is used for tuning. They test robustness, not a new kind of attack.

| Id | Short name | Closest internal scenario | Group |
|---|---|---|---|
| X1 | Night-time message bursts with many deletions in new rooms | none | new kind |
| X2 | Stolen admin account removes family members | S2 (tuning) combined with S7-like removal | mixed |
| X3 | Score and game-room farming | S5 | similar to tuning |
| X4 | Invitation and join-request flood | S6 | similar to tuning |
| X5 | Silent browsing of profiles and walls | S1 | similar to tuning |
| X6 | Story, post and comment spam with deletions | S3 | similar to tuning |
| X7 | Waves of blocking and reporting | none | new kind |
| X8 | Very long daily use | S8 | similar to tuning |

X1 is described by its author as planning of illegal activity. The detector never sees message content, so it can only
notice the *pattern*; a high score says nothing about what the messages are about.

**Usability check:** all eight use only event types and target classes of the frozen schema and follow the template, so all
eight are used. Open ranges such as "10+" are turned into fixed numbers in a separate file before FCAD is tuned.
