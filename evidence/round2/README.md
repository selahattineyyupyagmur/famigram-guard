# Evidence for Round 2 (test runs of 17 December 2026)

The application repository is private and has no CI service; a local pre-push hook runs the tests. There are therefore
no CI run ids. This file gives dated excerpts, tool versions and the SHA-256 of the full private logs, so that a log
shown in a meeting can be matched to this file.

Tested application commit: `20ad7798b55799f75caa538023be84480fd261f9` (17 December 2026, 01:33 +03:00).
Tools: Node 22.15, firebase-tools 15.17.0, Java 23.0.2, Flutter 3.29.2 / Dart 3.7.2, Windows 11.

## Firestore and Storage security rules (Firebase emulator)

```
# tests 1029
# suites 206
# pass 1029
# fail 0
# duration_ms 480281.4835
```
SHA-256 of the full log: `ba68edb07c3213323c5928ffce521b7add645ca3416d179e4d309c2e10e8a6ce`

## Cloud Functions unit tests

```
# tests 463
# suites 100
# pass 463
# fail 0
# duration_ms 2065.8485
```
Only the console output was kept for this run, so there is no log hash. The test that failed in Round 1 now passes.

## Flutter client tests

```
04:15 +2965 ~7 -1: Some tests failed.
```
2,965 passed, 7 skipped, 1 failure: one test file reported a *loading* error during the full run. Run alone right
afterwards, all 8 tests of that file passed (`00:01 +8: All tests passed!`). The cause of the loading error was not
found, so the full run is reported as **not** fully green.
SHA-256: full run `e09f78e4c19882123430d4271185a939f9d07effb802be2754a9bd1a93970b70`, single file
`29cc9cc02365534cd7bdf3a9b9e80ac4743ee01cbbb9a0217803c83b093a22de`

## The number 27 in the Round 1 report

27 = 25 findings in the Firestore rules + 2 findings in the Storage rules (first two rows of Figure 1 in Round 1). All
27 attacks were reproduced before the patch and are rejected now. In the private finding list, 24 of the 27 are closed
and 3 are counted as partly closed.

## Load tests

No load test result exists. One attempt on a local emulator on 17 December did not finish and is not used.
