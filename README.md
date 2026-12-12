# RetinaScope: Diabetic Retinopathy Detection GUI

A Streamlit dashboard built around the Logistic Regression model from `AI_ProjectLR.ipynb`.
The machine-learning pipeline is unchanged: same cleaning, same stratified 70/15/15 split
(`random_state=42`), same hyper-parameters (Logistic Regression `C=100`, KNN `k=50`,
Decision Tree ID3 `max_depth=4`). Logistic Regression is the final selected model.

## Important: how predictions work

Your notebook's model takes **19 numeric features** extracted from fundus images (it does not read pixels).
So the Detection page predicts from those features, entered in one of three ways:

* **Manual entry** of the 19 values,
* **CSV / Excel upload** (single or batch),
* **Dataset sample**: pick a record from the held-out test set.

A fundus image can also be uploaded for preview and quality checks, but it is a **visual reference only**; it never
influences the prediction.

## Setup

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

1. Copy your dataset to **`data/diabetic_retinopathy.xlsx`** (the file your notebook loads from `/content/`).
   A `data/diabetic_retinopathy.csv` export also works.
2. Train once. This runs your notebook's exact pipeline and writes the model and the real evaluation results:

   ```bash
   python train_model.py
   ```

   It creates `models/best_model.joblib` (same layout as your notebook's file) and `models/metrics.json`
   (test-set metrics, confusion matrices, tuning table, dataset summary). If you already have your own
   `best_model.joblib` from the notebook, you can copy it into `models/` instead, but the Model Performance page still
   needs `metrics.json`, so running the script is recommended.
3. Launch the app:

   ```bash
   streamlit run app.py
   ```

The model and dataset are cached, so nothing is retrained when the app starts or when you switch pages.
If a file is missing, each page shows a clear "setup needed" message instead of crashing.

## Project layout

```
app.py                 entry point: navigation, top bar, theme toggle
train_model.py         one-time training and evaluation (mirrors the notebook)
src/
  config.py            paths, labels, branding, team credits
  data.py              dataset loading and the notebook's split
  model.py             model loading, prediction, feature contributions
  preprocessing.py     image and CSV validation
  history.py           local prediction log (data/prediction_history.csv)
  services.py          cached accessors
  theme.py, ui.py      design tokens, CSS, reusable components
  charts.py            Plotly figures (all theme-aware)
  pages/               dashboard, detection, performance, dataset, about
data/                  put diabetic_retinopathy.xlsx here (optional: sample_images/)
models/                best_model.joblib and metrics.json are generated here
```

## Customising

* Team names and course details: edit `TEAM` and `PROJECT_CREDITS` in `src/config.py`.
* Dataset Explorer image gallery: drop PNG/JPG fundus photos into `data/sample_images/`.
* The dashboard counters come from `data/prediction_history.csv`; use "Clear activity log" on the Dashboard to reset it.

## Disclaimer

Educational AI project. It is not a medical device and does not provide a medical diagnosis.
