import glob
import os

import altair as alt
import pandas as pd
import streamlit as st

from src.features import build_race_table, load_results
from src.train_model import MIN_TRAIN_RACES, predict_race, summary, walk_forward

st.set_page_config(page_title="F1 Race Explorer & Winner Predictor", layout="wide")
st.title("🏁 F1 Race Data Explorer & Winner Predictor")
st.markdown("See pre-race win probabilities for each driver, and explore lap data.")
st.markdown("---")


@st.cache_data
def race_table():
    results = load_results()
    return build_race_table(results) if not results.empty else pd.DataFrame()


@st.cache_data
def scores(table):
    return walk_forward(table)


table = race_table()
lap_files = sorted(glob.glob("data/laps/*.csv")) + sorted(glob.glob("data/*_fastf1.csv"))
if table.empty and not lap_files:
    st.warning("No race data found. Run `python main.py` to fetch it.")
    st.stop()

st.markdown("### 🤖 Pre-race win probabilities")
if table.empty:
    st.info("No race results saved yet. Run `python main.py` to fetch them.")
else:
    race_list = (table[["RaceKey", "Year", "Round", "EventName"]].drop_duplicates()
                 .sort_values("RaceKey", ascending=False))
    names = {r.RaceKey: f"{r.Year} R{r.Round:02d} {r.EventName}" for r in race_list.itertuples()}
    key = st.selectbox("🏁 Choose a race:", list(names), format_func=names.get)
    scored = predict_race(table, key)
    if scored is None:
        st.info(f"The model needs at least {MIN_TRAIN_RACES} earlier races with results, "
                "so it can't score this one.")
    else:
        st.caption("Trained only on races before this one, using the starting grid and each "
                   "driver's and team's points in their last five races.")
        view = scored[["Driver", "Team", "GridPosition", "WinProbability", "Position"]].rename(
            columns={"GridPosition": "Grid", "WinProbability": "Win probability",
                     "Position": "Finished"})
        st.dataframe(view.reset_index(drop=True).style.format(
            {"Win probability": "{:.0%}", "Grid": "{:.0f}", "Finished": "{:.0f}"}))

        s = summary(scores(table))
        c1, c2, c3 = st.columns(3)
        c1.metric("Races scored", s["races"])
        c2.metric("Model's favourite won", f"{s['model_pick_won']:.0%}")
        c3.metric("Pole sitter won", f"{s['pole_won']:.0%}")

st.markdown("---")
st.markdown("### 📊 Lap data")
if not lap_files:
    st.info("No lap timing saved. Lap data needs an F1 account; see the README.")
    st.stop()

labels = {f: os.path.basename(f)[:-4].replace("_fastf1", "").replace("_", " ").title()
          for f in lap_files}
selected = st.selectbox("📂 Choose a race file:", lap_files[::-1], format_func=labels.get)
laps = pd.read_csv(selected)
st.dataframe(laps.head())

numeric_cols = [c for c in laps.select_dtypes(include="number").columns if c != "DriverNumber"]
if "Driver" in laps.columns and numeric_cols:
    metric = st.selectbox("Select a metric to visualize:", numeric_cols)
    summary_df = laps.groupby("Driver")[numeric_cols].mean().reset_index()
    chart = alt.Chart(summary_df).mark_bar().encode(
        x=alt.X("Driver:N", sort="-y"),
        y=alt.Y(f"{metric}:Q", title=metric),
        tooltip=["Driver", metric],
    ).properties(height=400)
    st.altair_chart(chart, width="stretch")
