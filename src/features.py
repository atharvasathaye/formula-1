"""Race-level table and pre-race features for the winner model.

Every feature uses only information known before the race starts:
starting grid slot and the driver's and team's points in earlier races.
"""
from __future__ import annotations

import glob
import os

import numpy as np
import pandas as pd

# Log of the grid slot: the gap between P1 and P3 matters far more than P15 vs P17.
# TeamForm is kept in the table but left out of the model: on 2025-26 it made held-out
# predictions worse (mean log loss 1.18 vs 1.16 with grid and driver form alone).
FEATURES = ["LogGrid", "DriverForm"]
FORM_WINDOW = 5  # races


def load_results(results_dir: str = "data/results") -> pd.DataFrame:
    files = sorted(glob.glob(os.path.join(results_dir, "*.csv")))
    if not files:
        return pd.DataFrame()
    return pd.concat((pd.read_csv(f) for f in files), ignore_index=True)


def build_race_table(results: pd.DataFrame) -> pd.DataFrame:
    """One row per driver per race, with pre-race features and the Winner target."""
    df = results.copy()
    df["Driver"] = df["Abbreviation"]
    df["Team"] = df["TeamName"]
    df["Points"] = df["Points"].fillna(0.0)
    df["Winner"] = (df["Position"] == 1).astype(int)
    # Grid 0 means a pit-lane start: treat it as starting behind the whole field.
    grid = df["GridPosition"].fillna(0)
    field = df.groupby(["Year", "Round"])["Driver"].transform("size")
    df["GridPosition"] = np.where(grid <= 0, field + 1, grid)
    df["LogGrid"] = np.log(df["GridPosition"])

    df = df.sort_values(["Year", "Round", "GridPosition"]).reset_index(drop=True)
    df["RaceKey"] = df["Year"] * 100 + df["Round"]

    # Points per race over the previous FORM_WINDOW races, carried across seasons.
    df["DriverForm"] = (
        df.groupby("Driver")["Points"]
        .transform(lambda s: s.shift(1).rolling(FORM_WINDOW, min_periods=1).mean())
        .fillna(0.0)
    )
    team_race = (
        df.groupby(["Team", "RaceKey"], as_index=False)["Points"].mean()
        .sort_values("RaceKey")
    )
    team_race["TeamForm"] = (
        team_race.groupby("Team")["Points"]
        .transform(lambda s: s.shift(1).rolling(FORM_WINDOW, min_periods=1).mean())
        .fillna(0.0)
    )
    df = df.merge(team_race[["Team", "RaceKey", "TeamForm"]], on=["Team", "RaceKey"], how="left")
    return df


def races(table: pd.DataFrame) -> list[int]:
    return sorted(table["RaceKey"].unique())
