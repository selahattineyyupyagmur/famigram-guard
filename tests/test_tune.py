import numpy as np
from sklearn.metrics import average_precision_score

from experiments import tune
from experiments.tune_select import fast_ap


def test_budget_is_equal_and_fixed():
    for m in tune.SPACE:
        c = tune.configurations(m)
        size = np.prod([len(v) for v in tune.SPACE[m].values()])
        assert len(c) == min(tune.BUDGET, size) and len({tuple(x.values()) for x in c}) == len(c)
        assert c == tune.configurations(m)
        assert set(tune.DEFAULT[m]) == set(tune.SPACE[m])


def test_reserved_seeds_are_not_searched():
    assert max(tune.SEEDS) < 100


def test_fast_ap_equals_sklearn():
    rng = np.random.default_rng(0)
    for digits in (1, 8):                                # 1 digit gives many ties
        for _ in range(50):
            n, p = rng.normal(0, 1, 500).round(digits), rng.normal(1, 1, rng.integers(1, 20)).round(digits)
            y = np.r_[np.ones(len(p)), np.zeros(len(n))]
            assert np.isclose(fast_ap(p, np.sort(n)), average_precision_score(y, np.r_[p, n]))
