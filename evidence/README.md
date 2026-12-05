# Evidence summary for the Round 1 progress report (5 December 2026)

Aggregate figures only. The application repository, the detailed audit findings, the threat register and the full
test logs are kept private for the security of the platform's users; they can be shown in a meeting.

## Automated test runs (5 December 2026)

| Suite | Result |
|---|---|
| Firestore + Storage security rules (Firebase emulator) | 1001 / 1001 passed (198 suites) |
| Cloud Functions unit tests | 439 / 440 passed (the failure is a non-security configuration-sync test) |
| Flutter client tests | 2758 passed, 7 skipped, 0 failed |

## Security audit, 15–17 November 2026

| Findings | Critical | High | Medium | Low | Closed and tested |
|---|---|---|---|---|---|
| 67 | 9 | 21 | 24 | 13 | 56 |

Every access-control finding was first reproduced as a working attack on the emulator, then fixed; the same test now
asserts that the attack is rejected and remains in the suite as a regression test.

## Deployment

25 Cloud Functions in production (5 December 2026), including the server-side quota, token and session controls of WP3.
