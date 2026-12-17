"""Train the winner model on all saved races and write a walk-forward evaluation.

    python train_model.py
"""
import os

from src.features import FEATURES, build_race_table, load_results
from src.train_model import summary, train_model, walk_forward

if __name__ == "__main__":
    table = build_race_table(load_results())
    if table.empty:
        raise SystemExit("No results in data/results. Run main.py first.")
    scores = walk_forward(table)
    s = summary(scores)
    train_model(table)
    os.makedirs("reports", exist_ok=True)
    first, last = scores.iloc[0], scores.iloc[-1]
    lines = [
        "# Winner model: walk-forward evaluation",
        "",
        f"Each race is predicted by a model trained only on the races before it "
        f"(features: {', '.join(FEATURES)}).",
        "",
        f"- Races scored: {s['races']} ({first.Year} {first.EventName} to {last.Year} {last.EventName})",
        f"- Model's favourite won: {s['model_pick_won']:.0%}",
        f"- Pole sitter won (baseline): {s['pole_won']:.0%}",
        f"- Mean log loss on the actual winner: {s['log_loss']:.2f}",
        "",
        "| Year | Round | Race | Winner | Model pick | Pole | P(winner) |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in scores.itertuples():
        lines.append(f"| {r.Year} | {r.Round} | {r.EventName} | {r.Winner} | {r.ModelPick} | "
                     f"{r.PoleSitter} | {r.WinnerProbability:.0%} |")
    with open("reports/model_eval.md", "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines[:9]))
