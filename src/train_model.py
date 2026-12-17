"""Train the winner model and score it race by race on races it has not seen."""
from __future__ import annotations

import pickle

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from src.features import FEATURES, races

MIN_TRAIN_RACES = 5


def make_model():
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=1000))


def win_probabilities(model, race_rows: pd.DataFrame) -> np.ndarray:
    """Model probabilities rescaled so the field sums to 1 (exactly one winner)."""
    p = model.predict_proba(race_rows[FEATURES])[:, 1]
    return p / p.sum() if p.sum() > 0 else np.full(len(p), 1 / len(p))


def fit(table: pd.DataFrame):
    model = make_model()
    model.fit(table[FEATURES], table["Winner"])
    return model


def predict_race(table: pd.DataFrame, race_key: int) -> pd.DataFrame | None:
    """Fit on races before ``race_key`` only, then score that race."""
    train = table[table["RaceKey"] < race_key]
    if train["RaceKey"].nunique() < MIN_TRAIN_RACES or train["Winner"].nunique() < 2:
        return None
    rows = table[table["RaceKey"] == race_key].copy()
    rows["WinProbability"] = win_probabilities(fit(train), rows)
    return rows.sort_values("WinProbability", ascending=False)


def walk_forward(table: pd.DataFrame) -> pd.DataFrame:
    """One row per scored race: the model's pick, the pole sitter and the winner."""
    out = []
    for key in races(table):
        scored = predict_race(table, key)
        if scored is None or scored["Winner"].sum() != 1:
            continue
        winner = scored[scored["Winner"] == 1].iloc[0]
        pick = scored.iloc[0]
        pole = scored.sort_values("GridPosition").iloc[0]
        out.append({
            "Year": int(winner["Year"]), "Round": int(winner["Round"]),
            "EventName": winner["EventName"], "Winner": winner["Driver"],
            "ModelPick": pick["Driver"], "PoleSitter": pole["Driver"],
            "WinnerProbability": float(winner["WinProbability"]),
        })
    return pd.DataFrame(out)


def summary(scores: pd.DataFrame) -> dict:
    return {
        "races": len(scores),
        "model_pick_won": float((scores["ModelPick"] == scores["Winner"]).mean()),
        "pole_won": float((scores["PoleSitter"] == scores["Winner"]).mean()),
        "log_loss": float(-np.log(scores["WinnerProbability"].clip(1e-9)).mean()),
    }


def train_model(table: pd.DataFrame, save_path: str = "model.pkl"):
    model = fit(table)
    with open(save_path, "wb") as f:
        pickle.dump({"model": model, "features": FEATURES}, f)
    return model
