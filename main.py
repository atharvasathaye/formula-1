"""Fetch every completed race of the given seasons (default: 2025 and 2026).

    python main.py              # 2025 and 2026
    python main.py 2026         # one season
    python main.py 2026 --force # refetch rounds already saved
"""
import sys

from src.fetch_fastf1 import fetch_season

DEFAULT_SEASONS = [2025, 2026]

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    seasons = [int(a) for a in args] or DEFAULT_SEASONS
    total = 0
    for year in seasons:
        n = fetch_season(year, force=force)
        print(f"{year}: {n} races saved")
        total += n
    if total == 0:
        sys.exit("No race data fetched")
