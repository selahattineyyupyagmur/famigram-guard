# How the held-out and external results will be reported (written 17 December 2026, before any detector exists)

RQ1 rests on the two held-out internal scenarios (S4, S7) and the external scenarios (X1, X2, ...).

## Fixed now

1. **One row per scenario.** For every held-out and external scenario: PR-AUC of each method as mean over the 10 final
   seeds with a 95% t-interval, and the **paired difference** to FCAD with its own 95% interval (pairs = seeds).
   The same table is repeated per intensity (low, medium, high).
2. **No pooled number without the rows.** The unweighted mean over scenarios may be shown below the rows, never alone.
3. **The main comparison** is FCAD against FCAD without the family frame. The main hypothesis is kept only if the 95%
   interval of the paired difference of the scenario mean excludes zero. If the rows disagree in sign, the text says
   so first.
4. **Tests.** Paired two-sided Wilcoxon on the 10 seeds with Holm correction over the four baselines, as in the
   proposal. A p-value here describes variation between *simulated populations*, not between *kinds of attack*.
5. **Limit of the evidence.** The report will contain this sentence, with the final count: "The evaluation uses N
   scenarios that were not used for tuning. N is two to four. This is limited evidence for the general claim that the
   family frame helps on unseen attacks; it shows the effect on these scenarios only."
6. **Run once.** S4, S7 and X1.. are run one time after the configuration freeze. A repeat is allowed only for a
   programming error, and then both results are reported.
7. **Independence.** The table states who wrote each scenario: student, classmate, other volunteer, or advisor
   (fallback, less independent).
