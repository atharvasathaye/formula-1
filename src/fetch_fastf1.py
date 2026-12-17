"""Download race laps and results with FastF1.

Each completed race of a season is saved as CSV files:

- data/results/{year}_{round:02d}_{slug}.csv  final classification (``session.results``)
- data/laps/{year}_{round:02d}_{slug}.csv     one row per lap (``session.laps``)

Results come from the public Ergast-compatible API. Lap timing comes from Formula 1's
live timing service, which now needs an F1 account: set F1_USERNAME and
F1_PASSWORD to fetch laps. Without them only results are saved.

Races whose results are already saved are skipped, so a rerun only fetches new rounds.
"""
from __future__ import annotations

import os
import re
from datetime import datetime, timezone

import fastf1
import pandas as pd

DATA_DIR = "data"
CACHE_DIR = "cache"

RESULT_COLUMNS = [
    "DriverNumber", "Abbreviation", "FullName", "TeamName", "Position",
    "ClassifiedPosition", "GridPosition", "Status", "Points", "Laps",
]


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def race_paths(year: int, round_number: int, event_name: str) -> tuple[str, str]:
    stem = f"{year}_{round_number:02d}_{_slug(event_name)}.csv"
    return (os.path.join(DATA_DIR, "laps", stem), os.path.join(DATA_DIR, "results", stem))


def completed_races(year: int, now: datetime | None = None) -> pd.DataFrame:
    """Race weekends of ``year`` whose race date has passed."""
    now = now or datetime.now(timezone.utc)
    schedule = fastf1.get_event_schedule(year, include_testing=False)
    race_dates = pd.to_datetime(schedule["Session5DateUtc"], utc=True)
    done = schedule[(schedule["RoundNumber"] > 0) & (race_dates < now)]
    return done[["RoundNumber", "EventName", "Country", "Location"]]


def fetch_race(year: int, round_number: int, event_name: str, force: bool = False) -> bool:
    laps_path, results_path = race_paths(year, round_number, event_name)
    want_laps = bool(os.environ.get("F1_USERNAME")) and not os.path.exists(laps_path)
    if not force and os.path.exists(results_path) and not want_laps:
        print(f"• {year} R{round_number:02d} {event_name}: already saved")
        return True
    try:
        session = fastf1.get_session(year, round_number, "R")
        session.load(laps=True, telemetry=False, weather=False, messages=True)
    except Exception as exc:  # network errors, data not published yet
        print(f"⚠ {year} R{round_number:02d} {event_name}: {exc}")
        return False

    results = session.results
    if results is None or results.empty or results["Position"].isna().all():
        print(f"⚠ {year} R{round_number:02d} {event_name}: no classification yet")
        return False

    os.makedirs(os.path.dirname(results_path), exist_ok=True)
    try:
        laps = session.laps
    except fastf1.exceptions.DataNotLoadedError:
        laps = None
    if laps is not None and not laps.empty:
        os.makedirs(os.path.dirname(laps_path), exist_ok=True)
        laps.reset_index(drop=True).to_csv(laps_path, index=False)
    res = results[[c for c in RESULT_COLUMNS if c in results.columns]].copy()
    res.insert(0, "EventName", event_name)
    res.insert(0, "Round", round_number)
    res.insert(0, "Year", year)
    res.to_csv(results_path, index=False)
    lap_note = f"{len(laps)} laps" if laps is not None and not laps.empty else "no lap timing"
    print(f"✔ {year} R{round_number:02d} {event_name}: results, {lap_note}")
    return True


def fetch_season(year: int, force: bool = False) -> int:
    os.makedirs(CACHE_DIR, exist_ok=True)
    fastf1.Cache.enable_cache(CACHE_DIR)
    ok = 0
    for _, ev in completed_races(year).iterrows():
        ok += fetch_race(year, int(ev["RoundNumber"]), ev["EventName"], force=force)
    return ok


def fetch_fastf1_race(year, race_name):
    """Old single-race entry point, kept for existing notebooks and scripts."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    fastf1.Cache.enable_cache(CACHE_DIR)
    event = fastf1.get_event(year, race_name)
    ok = fetch_race(year, int(event["RoundNumber"]), event["EventName"])
    return race_paths(year, int(event["RoundNumber"]), event["EventName"])[0] if ok else None
