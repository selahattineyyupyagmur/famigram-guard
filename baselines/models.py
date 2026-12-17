"""B1 static thresholds, B2 Isolation Forest and LOF. Higher score = more anomalous."""
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.neighbors import LocalOutlierFactor

from sim.features import COUNT_COLS, FEATURES


class StaticRules:
    """B1: one fixed limit N per action type; N is a percentile of normal calibration windows (at least 1).

    Score = largest ratio count / N. An alarm at ratio > 1 is the classic rate limit.
    """
    name = "B1 static rules"

    def __init__(self, percentile=99.5):
        self.percentile = percentile

    def fit(self, train, calib, seed):
        self.limit = np.maximum(np.percentile(calib[COUNT_COLS].to_numpy(), self.percentile, axis=0), 1.0)
        return self

    def score(self, x):
        return (x[COUNT_COLS].to_numpy() / self.limit).max(1)


class _Scaled:
    """log1p of counts, missing timing values -> training median, then z-scores with training statistics."""

    def _prepare(self, x):
        a = x[FEATURES].to_numpy(float).copy()
        logs = [i for i, f in enumerate(FEATURES) if f.startswith(("n_", "g_", "distinct"))]
        a[:, logs] = np.log1p(a[:, logs])
        return a

    def _fit_scale(self, train):
        a = self._prepare(train)
        self.fill = np.nanmedian(a, 0)
        a = np.where(np.isnan(a), self.fill, a)
        self.mu, self.sd = a.mean(0), np.maximum(a.std(0), 1e-6)
        return (a - self.mu) / self.sd

    def _apply(self, x):
        a = self._prepare(x)
        return (np.where(np.isnan(a), self.fill, a) - self.mu) / self.sd


class IForest(_Scaled):
    name = "B2 Isolation Forest"

    def __init__(self, trees=100, rows=256, features=1.0):
        self.trees, self.rows, self.features = trees, rows, features

    def fit(self, train, calib, seed):
        self.m = IsolationForest(n_estimators=self.trees, max_samples=self.rows, max_features=self.features,
                                 random_state=seed, n_jobs=1).fit(self._fit_scale(train))
        return self

    def score(self, x):
        return -self.m.score_samples(self._apply(x))


class Lof(_Scaled):
    name = "B2 LOF"

    def __init__(self, k=20, max_train=20000):
        self.k, self.max_train = k, max_train

    def fit(self, train, calib, seed):
        a = self._fit_scale(train)
        rng = np.random.default_rng([seed, 3])
        if len(a) > self.max_train:
            a = a[rng.choice(len(a), self.max_train, replace=False)]
        a = a + rng.normal(0, 1e-3, a.shape)             # breaks exact duplicates, which make LOF unstable
        self.m = LocalOutlierFactor(n_neighbors=self.k, novelty=True, n_jobs=1).fit(a)
        return self

    def score(self, x):
        return -self.m.score_samples(self._apply(x))
