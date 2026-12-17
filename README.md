# Formula 1 Race Winner Predictor

Machine learning pipeline that ingests real-time and historical Formula 1 data to predict race outcomes. The pipeline integrates the FastF1 and Ergast APIs to extract, clean, and merge driver telemetry and session data.

---

## Features

- Data pipeline for Formula 1 race data ingestion via FastF1
- Modular Python scripts for data extraction, preprocessing, and feature combination
- Pipeline automation via central entry point
- Streamlit web interface for model inference and results display

---

## Repository Structure

```
formula-1/
├── data/               # results/ (one CSV per race) and laps/
├── cache/              # FastF1 cache (git ignored)
├── src/
│   ├── fetch_fastf1.py
│   ├── fetch_ergast.py
│   └── combine_features.py
├── main.py             # Pipeline execution script
├── app.py              # Streamlit dashboard application
├── train_model.py      # Model training and walk-forward evaluation
├── model.pkl           # Serialized model artifact
├── requirements.txt
└── README.md
```

---

## Setup Instructions

1. Clone the repository:
   ```bash
   git clone https://github.com/atharvasathaye/formula-1.git
   cd formula-1
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

4. Fetch race results for the 2025 and 2026 seasons (pass years to choose others):
   ```bash
   python main.py
   ```
   Lap timing comes from Formula 1's live timing service, which now needs an F1 account. Set `F1_USERNAME` and `F1_PASSWORD` to fetch laps too; without them only results are saved.

5. Train the winner model and write its evaluation to `reports/model_eval.md`:
   ```bash
   python train_model.py
   ```

6. Start the dashboard:
   ```bash
   streamlit run app.py
   ```

The model predicts each race from information known before it starts (log of the grid slot, and the driver's points per race over their last five races), trained only on earlier races. Over 42 races of 2025 and 2026 its favourite won 64% of the time, the same as the pole sitter, with a mean log loss of 1.16 on the actual winner.

A GitHub Actions workflow refreshes the data every Tuesday and commits any new races.

---

## License

This project is licensed under the MIT License.

## Author

Atharva Sathaye
