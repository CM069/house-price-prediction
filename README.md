# HouseValue Insight

A Python Flask application for California Housing data exploration, regression model comparison, and educational home value estimates. It provides registration and sign-in with Werkzeug password hashing, a local SQLite user store, EDA tables, model evaluation, and a responsive dashboard.

## Requirements
- Python 3.10 or newer.
- Internet access on first run for scikit-learn to download the public California Housing dataset. The app caches a CSV locally afterwards.

## Setup (Windows PowerShell)
1. Create a virtual environment: `py -m venv .venv`.
2. Install packages: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set a unique `SECRET_KEY` for non-local use.
4. Start the app: `.\.venv\Scripts\python.exe app.py`.
5. Open http://127.0.0.1:5000, create an account, then sign in.

Leave `FLASK_DEBUG` disabled except during local development.

## Workflow
- Overview: dataset size, feature count, mean target and missing values.
- Data explorer: descriptive statistics and numeric correlation table.
- Model lab: Random Forest and Histogram Gradient Boosting; 80/20 split with seed 42; R², MAE, MSE and RMSE. The best R² model is saved for predictions.
- Price estimate: enter the eight California Housing feature values. Predictions convert the target from $100,000 units to dollars.

## Project structure
- `app.py`: Flask routes and authentication.
- `src/ml.py`: dataset loading, preprocessing, training and inference.
- `templates/`: Jinja pages.
- `static/style.css`: responsive visual design.
- `data/`: local dataset cache and SQLite account database.
- `models/`: trained model artifact.
- `reports/`: evaluation metrics.

The ZIP includes the 20,640-row California Housing dataset and a trained model, so the dashboard is ready to explore without a first-run download. The source target is capped; estimates are educational, not individual property appraisals. Re-run Model lab to train and compare fresh models.

The prior project preview also mentioned React/Vite. This package uses Flask-rendered templates to keep the requested application Python-based and simple to run; it does not include a separate React client.

## Optional Jupyter notebook

`HouseValue_Insight_ML_Walkthrough.ipynb` provides an interactive EDA, model comparison and sample prediction walkthrough. The Flask app does not require Jupyter. To use the notebook, install optional packages with `.\.venv\Scripts\python.exe -m pip install -r requirements-notebook.txt`, then run `.\.venv\Scripts\jupyter.exe notebook` from the project folder and open the notebook.

