import numpy as np
import pandas as pd

from src.features import build_race_table
from src.train_model import predict_race, summary, walk_forward


def fake_results(n_races=8, drivers=("AAA", "BBB", "CCC", "DDD")):
    rows = []
    teams = {"AAA": "T1", "BBB": "T1", "CCC": "T2", "DDD": "T2"}
    pts = [25, 18, 15, 12]
    for r in range(1, n_races + 1):
        order = list(drivers) if r % 3 else [drivers[1], drivers[0], *drivers[2:]]
        for pos, d in enumerate(order, start=1):
            rows.append({"Year": 2025, "Round": r, "EventName": f"GP{r}", "Abbreviation": d,
                         "TeamName": teams[d], "Position": pos, "GridPosition": pos,
                         "Points": pts[pos - 1]})
    return pd.DataFrame(rows)


def test_features_use_only_earlier_races():
    t = build_race_table(fake_results())
    first = t[t["Round"] == 1]
    assert (first["DriverForm"] == 0).all() and (first["TeamForm"] == 0).all()
    r2 = t[(t["Round"] == 2) & (t["Driver"] == "AAA")].iloc[0]
    assert r2["DriverForm"] == 25  # only round 1 counted


def test_pit_lane_start_goes_to_back():
    res = fake_results(2)
    res.loc[0, "GridPosition"] = 0
    t = build_race_table(res)
    assert t["GridPosition"].max() == 5


def test_predictions_sum_to_one_and_skip_early_races():
    t = build_race_table(fake_results())
    assert predict_race(t, 2025 * 100 + 3) is None
    scored = predict_race(t, 2025 * 100 + 8)
    assert np.isclose(scored["WinProbability"].sum(), 1.0)


def test_walk_forward_summary():
    s = summary(walk_forward(build_race_table(fake_results())))
    assert s["races"] == 3 and 0 <= s["model_pick_won"] <= 1
