# Formula 1 Winner Model

Can information available before a race starts pick the winner better than simply backing the pole sitter? This repo pulls 2025 and 2026 race data, trains a walk-forward model, and scores it against that baseline.

A prediction is only useful if it beats the obvious rule. In F1 the obvious rule is "the driver on pole wins," so that is the bar.

## Result so far

From [reports/model_eval.md](reports/model_eval.md), 42 races from the 2025 Miami Grand Prix to the 2026 Abu Dhabi Grand Prix, each predicted by a model trained only on earlier races:

- The model's favourite won 64% of the time. The pole sitter also won 64%.
- The model's favourite was the pole sitter in all 42 races, so with these two features it adds no information beyond grid position yet.
- Mean log loss on the actual winner is 1.16.
- Next step: add qualifying gap to pole and recent team pace, which are the obvious candidates for beating the grid-only rule.

## How it fits together

```mermaid
flowchart LR
    ff[("FastF1")] --> main["main.py"] --> res["data/results/*.csv<br/>one file per race"]
    res --> feat["src/features.py<br/>LogGrid, DriverForm"]
    feat --> wf["walk-forward evaluation"] --> rep["reports/model_eval.md"]
    feat --> fit["fit on all races"] --> pkl["model.pkl"]
    feat --> app["app.py<br/>Streamlit, refits per race"]
```

The features, the evaluation and what the result means are written up in [docs/model.md](docs/model.md).


| Step | File | Tools |
|---|---|---|
| Fetch results (and lap timing if F1 credentials are set) | `main.py`, `src/fetch_fastf1.py` | FastF1 |
| Build features: log of grid slot, driver points per race over the last five races | `src/features.py` | pandas, NumPy |
| Train and evaluate walk-forward | `train_model.py`, `src/train_model.py` | scikit-learn |
| Explore predictions | `app.py` | Streamlit, Altair |
| Weekly refresh, tests and retrain every Tuesday | `.github/workflows/refresh-data.yml` | GitHub Actions |

Data lives in `data/results/` (one CSV per race). `model.pkl` is the latest trained model.

## Running it

```bash
git clone https://github.com/atharvasathaye/formula-1.git
cd formula-1
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

python main.py                    # fetch 2025 and 2026 results; pass years to choose others
python train_model.py             # retrain and rewrite reports/model_eval.md
streamlit run app.py

pip install pytest && pytest
```

Lap timing comes from Formula 1's live timing service, which needs an F1 account. Set `F1_USERNAME` and `F1_PASSWORD` to fetch laps; without them only results are saved.

## License

MIT

## Author

Atharva Sathaye
