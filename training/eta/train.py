"""
Training Script — ETA Regressor
================================
SOTE AI V1 — SYNTHETIC_DEMO_DATA only.
Trains a PureRandomForestRegressor (no sklearn/scipy dependency).
"""
import sys
import json
import numpy as np
from pathlib import Path
import datetime
import joblib

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from training.sote_ml_engine import (
    PureRandomForestRegressor,
    mean_absolute_error, root_mean_squared_error
)

DATA_DIR = Path("c:/sote AI/sote-ai/data/processed")
MODEL_DIR = Path("c:/sote AI/sote-ai/models/eta")
VERSION = "eta-v1.0.0"
RANDOM_SEED = 42


def train_eta_model(
    data_dir: str = str(DATA_DIR),
    model_dir: str = str(MODEL_DIR),
    version: str = VERSION,
    seed: int = RANDOM_SEED
) -> None:
    """Train ETA Random Forest regressor on preprocessed splits."""

    data_path = Path(data_dir)
    train = np.load(data_path / "eta_train.npz", allow_pickle=True)
    val = np.load(data_path / "eta_val.npz", allow_pickle=True)
    X_train, y_train = train["X"], train["y"].astype(np.float64)
    X_val, y_val = val["X"], val["y"].astype(np.float64)

    with open(data_path / "eta_feature_names.json") as f:
        feature_names = json.load(f)

    print(f"[SOTE AI] Training PureRandomForestRegressor on {X_train.shape[0]} samples...")
    model = PureRandomForestRegressor(
        n_estimators=80,    # reduced for prototype speed
        max_depth=10,
        min_samples_leaf=5,
        random_state=seed,
    )
    model.fit(X_train, y_train)

    # Validation metrics
    y_pred = model.predict(X_val)
    mae = mean_absolute_error(y_val, y_pred)
    rmse = root_mean_squared_error(y_val, y_pred)

    print(f"  Val MAE:   {mae:.3f} min")
    print(f"  Val RMSE:  {rmse:.3f} min")
    print("  NOTE: All metrics on SYNTHETIC_DEMO_DATA.")

    # Save model
    Path(model_dir).mkdir(parents=True, exist_ok=True)
    model_path = Path(model_dir) / f"{version}.joblib"
    joblib.dump(model, model_path)
    print(f"  Model → {model_path}")

    # Save metadata
    metadata = {
        "model_name": "eta",
        "model_version": version,
        "model_type": "PureRandomForestRegressor",
        "framework": "sote_ml_engine (pure NumPy)",
        "random_seed": seed,
        "training_timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "dataset_version": "synthetic-v1.0",
        "data_source": "SYNTHETIC_DEMO_DATA",
        "feature_list": feature_names,
        "target": "actual_eta_minutes",
        "hyperparameters": {
            "n_estimators": 80,
            "max_depth": 10,
            "min_samples_leaf": 5,
        },
        "val_metrics": {
            "mae_minutes": round(mae, 3),
            "rmse_minutes": round(rmse, 3),
        },
        "test_metrics": "not_evaluated_at_training_time — run evaluate.py",
        "schema_version": "1.0",
        "disclaimer": "PROTOTYPE ONLY — not validated for real EMS use",
    }

    meta_path = Path(model_dir) / f"{version}_metadata.json"
    with open(meta_path, "w") as f:
        json.dump(metadata, f, indent=2)
    print(f"  Metadata → {meta_path}")


if __name__ == "__main__":
    train_eta_model()
