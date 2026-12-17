"""Download race results and lap timing with FastF1.

Each completed race of a season is saved as CSV files:

- data/results/{year}_{round:02d}_{slug}.csv  final classification
- data/laps/{year}_{round:02d}_{slug}.csv     one row per lap

Results come from the public Ergast-compatible API, a few requests per season. Lap timing
comes from Formula 1's live timing service, which now needs an F1 account: set F1_USERNAME
and F1_PASSWORD to fetch laps for races that don't have them yet. Without them only results
are saved.
"""
from __future__ import annotations

import os
import re
import unicodedata

import fastf1
import pandas as pd

DATA_DIR = "data"
CACHE_DIR = "cache"

RESULT_COLUMNS = [
    "DriverNumber", "Abbreviation", "FullName", "TeamName", "Position",
    "ClassifiedPosition", "GridPosition", "Status", "Points", "Laps",
]


def _slug(name: str) -> str:
    ascii_name = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "_", ascii_name.lower()).strip("_")


def race_paths(year: int, round_number: int, event_name: str) -> tuple[str, str]:
    stem = f"{year}_{round_number:02d}_{_slug(event_name)}.csv"
    return (os.path.join(DATA_DIR, "laps", stem), os.path.join(DATA_DIR, "results", stem))


def fetch_laps(year: int, round_number: int, event_name: str) -> bool:
    """Save lap timing for one race. Needs F1_USERNAME and F1_PASSWORD."""
    laps_path, _ = race_paths(year, round_number, event_name)
    try:
        session = fastf1.get_session(year, round_number, "R")
        session.load(laps=True, telemetry=False, weather=False, messages=True)
        laps = session.laps
    except Exception as exc:  # login refused, data not published, rate limit
        print(f"Skipped {year} R{round_number:02d} {event_name}: no lap timing ({exc})")
        return False
    if laps is None or laps.empty:
        print(f"Skipped {year} R{round_number:02d} {event_name}: no lap timing")
        return False
    os.makedirs(os.path.dirname(laps_path), exist_ok=True)
    laps.reset_index(drop=True).to_csv(laps_path, index=False)
    print(f"Loaded {year} R{round_number:02d} {event_name}: {len(laps)} laps")
    return True


def season_results(year: int) -> pd.DataFrame:
    """Every race result of a season from the Ergast-compatible API, one row per driver."""
    from fastf1.ergast import Ergast

    ergast = Ergast(result_type="pandas", auto_cast=True)
    frames, offset, total = [], 0, None
    while total is None or offset < total:
        resp = ergast.get_race_results(season=year, limit=100, offset=offset)
        total = resp.total_results
        for (_, race), content in zip(resp.description.iterrows(), resp.content):
            frames.append(content.assign(Round=int(race["round"]), EventName=race["raceName"]))
        offset += 100
    if not frames:
        return pd.DataFrame(columns=["Year", "Round", "EventName", *RESULT_COLUMNS])
    df = pd.concat(frames, ignore_index=True)
    out = pd.DataFrame({
        "Year": year,
        "Round": df["Round"],
        "EventName": df["EventName"],
        "DriverNumber": df["driverNumber"],
        "Abbreviation": df["driverCode"],
        "FullName": df["givenName"] + " " + df["familyName"],
        "TeamName": df["constructorName"],
        "Position": df["position"],
        "ClassifiedPosition": df["positionText"],
        "GridPosition": df["grid"],
        "Status": df["status"],
        "Points": df["points"],
        "Laps": df["laps"],
    })
    return out.sort_values(["Round", "Position"]).reset_index(drop=True)


def fetch_season(year: int, force: bool = False) -> int:
    """Save results for every race of ``year`` that has them; laps too when F1 login is set."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    fastf1.Cache.enable_cache(CACHE_DIR)
    results = season_results(year)
    for (rnd, name), race in results.groupby(["Round", "EventName"], sort=True):
        _, results_path = race_paths(year, int(rnd), name)
        os.makedirs(os.path.dirname(results_path), exist_ok=True)
        race.to_csv(results_path, index=False)
    n_races = results["Round"].nunique()
    print(f"Loaded {year}: results for {n_races} races")

    if os.environ.get("F1_USERNAME"):
        for (rnd, name), _ in results.groupby(["Round", "EventName"], sort=True):
            laps_path, _ = race_paths(year, int(rnd), name)
            if force or not os.path.exists(laps_path):
                fetch_laps(year, int(rnd), name)
    return n_races


def fetch_fastf1_race(year, race_name):
    """Old single-race entry point, kept for existing notebooks and scripts."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    fastf1.Cache.enable_cache(CACHE_DIR)
    event = fastf1.get_event(year, race_name)
    ok = fetch_laps(year, int(event["RoundNumber"]), event["EventName"])
    return race_paths(year, int(event["RoundNumber"]), event["EventName"])[0] if ok else None
