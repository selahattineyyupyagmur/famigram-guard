"""Events recorded on the Firebase emulator go through the same feature code as simulated events."""
import json
from pathlib import Path

import numpy as np

from fcad import sequence
from sim.features import FEATURES, usual_hours, window_features
from sim.recorded import read
from sim.schema import T

DIR = Path(__file__).resolve().parents[1] / "results/telemetry_emulator"


def test_recorded_events_become_features():
    ev, users, _ = read(DIR / "events.csv")
    run = json.loads((DIR / "run.json").read_text())
    assert len(ev) == run["records"] and ev.type.nunique() == run["types_observed"] == 26
    n = len(users)
    tab = window_features(ev, 86400, usual_hours(ev, n))
    assert tab.n_events.sum() == len(ev)
    burst = tab.sort_values("n_comment_create").iloc[-1]
    assert burst.n_comment_create == run["burst_writes"]
    assert np.isfinite(tab[[f for f in FEATURES if not f.startswith("gap")]].to_numpy(float)).all()
    assert (ev.type == T["family_join_request"]).sum() == 1


def test_recorded_events_fit_the_sequence_model():
    ev, users, _ = read(DIR / "events.csv")
    s = sequence.Stream(ev, len(users))
    nll, _ = sequence.surprise(sequence.NextEvent(hidden=8), s)
    assert len(nll) == len(ev) and np.isfinite(nll).all()
