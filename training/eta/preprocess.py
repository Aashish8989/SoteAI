"""
Preprocessing Pipeline — ETA Regression
=========================================
SOTE AI V1 — SYNTHETIC_DEMO_DATA only.
Fits preprocessor on TRAIN split only (no data leakage).
"""
import sys
import json
import numpy as np
import pandas as pd
from pathlib import Path
import joblib

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from training.sote_ml_engine import SotePreprocessor

RANDOM_SEED = 42
DATA_DIR = Path("c:/sote AI/sote-ai/data")
MODEL_DIR = Path("c:/sote AI/sote-ai/models/eta")
VERSION = "eta-v1.0.0"

CATEGORICAL_COLS = ["traffic_level", "weather", "road_condition"]
NUMERIC_COLS = ["time_of_day_hour", "day_of_week", "ambulance_speed_kmh"]
PASSTHROUGH_COLS = ["distance_km"]
TARGET_COL = "actual_eta_minutes"


def preprocess_eta_data(
    data_dir: str = str(DATA_DIR),
    model_dir: str = str(MODEL_DIR),
    version: str = VERSION,
    seed: int = RANDOM_SEED
) -> None:
    """Load raw ETA data, split, fit preprocessor, save artifacts."""

    data_path = Path(data_dir) / "synthetic" / "eta_trips_synthetic.csv"
    if not data_path.exists():
        print(f"[SOTE AI] Data file not found: {data_path}. Run generate_data.py first.")
        return

    df = pd.read_csv(data_path)
    df = df.drop(columns=["data_source"], errors="ignore")

    # Fill missing optional fields with defaults BEFORE splitting
    df["traffic_level"] = df["traffic_level"].fillna("MEDIUM")
    df["weather"] = df["weather"].fillna("CLEAR")
    df["road_condition"] = df["road_condition"].fillna("GOOD")
    df["time_of_day_hour"] = df["time_of_day_hour"].fillna(12.0)
    df["day_of_week"] = df["day_of_week"].fillna(2.0)
    df["ambulance_speed_kmh"] = df["ambulance_speed_kmh"].fillna(60.0)

    # ── Random train/val/test split 70/15/15 ─────────────────────────────
    rng = np.random.default_rng(seed)
    indices = np.arange(len(df))
    rng.shuffle(indices)
    n = len(indices)
    n_train = int(n * 0.70)
    n_val = int(n * 0.15)

    train_idx = indices[:n_train]
    val_idx = indices[n_train:n_train + n_val]
    test_idx = indices[n_train + n_val:]

    df_train = df.iloc[train_idx].reset_index(drop=True)
    df_val = df.iloc[val_idx].reset_index(drop=True)
    df_test = df.iloc[test_idx].reset_index(drop=True)

    # ── Fit preprocessor on TRAIN only ────────────────────────────────────
    preprocessor = SotePreprocessor(
        categorical_cols=CATEGORICAL_COLS,
        numeric_cols=NUMERIC_COLS,
        passthrough_cols=PASSTHROUGH_COLS,
    )

    X_train = preprocessor.fit_transform(df_train.drop(columns=[TARGET_COL]))
    X_val = preprocessor.transform(df_val.drop(columns=[TARGET_COL]))
    X_test = preprocessor.transform(df_test.drop(columns=[TARGET_COL]))

    y_train = df_train[TARGET_COL].values.astype(np.float64)
    y_val = df_val[TARGET_COL].values.astype(np.float64)
    y_test = df_test[TARGET_COL].values.astype(np.float64)

    # ── Save splits ───────────────────────────────────────────────────────
    proc_dir = Path(data_dir) / "processed"
    proc_dir.mkdir(parents=True, exist_ok=True)
    np.savez(proc_dir / "eta_train.npz", X=X_train, y=y_train)
    np.savez(proc_dir / "eta_val.npz", X=X_val, y=y_val)
    np.savez(proc_dir / "eta_test.npz", X=X_test, y=y_test)

    feature_names = preprocessor.feature_names_
    with open(proc_dir / "eta_feature_names.json", "w") as f:
        json.dump(feature_names, f, indent=2)

    # ── Save preprocessor ─────────────────────────────────────────────────
    Path(model_dir).mkdir(parents=True, exist_ok=True)
    prep_path = Path(model_dir) / f"{version}_preprocessor.joblib"
    joblib.dump(preprocessor, prep_path)

    print(f"[SOTE AI] ETA preprocessing complete.")
    print(f"  Train: {X_train.shape}, Val: {X_val.shape}, Test: {X_test.shape}")
    print(f"  ETA mean (train): {y_train.mean():.2f} min")
    print(f"  Preprocessor → {prep_path}")


if __name__ == "__main__":
    preprocess_eta_data()
