"""
Evaluation Script — ETA Regressor
====================================
SOTE AI V1 — SYNTHETIC_DEMO_DATA only.
NOTE: All metrics measured on SYNTHETIC_DEMO_DATA. Not validated on real EMS data.
"""
import sys
import json
import numpy as np
from pathlib import Path
import datetime
import joblib

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from training.sote_ml_engine import (
    mean_absolute_error, root_mean_squared_error, mean_absolute_percentage_error_safe
)

DATA_DIR = Path("c:/sote AI/sote-ai/data/processed")
MODEL_DIR = Path("c:/sote AI/sote-ai/models/eta")
EVAL_DIR = Path("c:/sote AI/sote-ai/evaluation/results")
VERSION = "eta-v1.0.0"


def evaluate_eta_model(
    data_dir: str = str(DATA_DIR),
    model_dir: str = str(MODEL_DIR),
    eval_dir: str = str(EVAL_DIR),
    version: str = VERSION,
) -> dict:
    """Evaluate ETA regressor on held-out test set."""

    print("\n[SOTE AI] Evaluating ETA Regressor...")
    print("  NOTE: All metrics measured on SYNTHETIC_DEMO_DATA.")

    model_path = Path(model_dir) / f"{version}.joblib"
    if not model_path.exists():
        print(f"  Model not found: {model_path}. Run train.py first.")
        return {}

    model = joblib.load(model_path)
    test = np.load(Path(data_dir) / "eta_test.npz", allow_pickle=True)
    X_test, y_test = test["X"], test["y"].astype(np.float64)

    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    rmse = root_mean_squared_error(y_test, y_pred)
    mape = mean_absolute_percentage_error_safe(y_test, y_pred, min_actual=0.5)

    print(f"  Test MAE:   {mae:.3f} min")
    print(f"  Test RMSE:  {rmse:.3f} min")
    if not np.isnan(mape):
        print(f"  Test MAPE:  {mape:.2f}% (computed on samples with actual ETA > 0.5 min)")
    else:
        print("  Test MAPE:  not_evaluated (no samples with actual ETA > 0.5 min)")

    results = {
        "model_version": version,
        "evaluation_timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "data_source": "SYNTHETIC_DEMO_DATA",
        "disclaimer": "Metrics measured on synthetic data only. Not validated on real EMS data.",
        "n_test_samples": int(len(y_test)),
        "mae_minutes": round(mae, 3),
        "rmse_minutes": round(rmse, 3),
        "mape_percent": round(float(mape), 2) if not np.isnan(mape) else "not_evaluated",
        "mape_note": "MAPE computed only on samples with actual ETA > 0.5 min",
        "unavailable_metrics": {
            "real_world_eta_accuracy": "NOT_EVALUATED — requires real EMS trip data",
            "operational_validation": "NOT_EVALUATED",
        }
    }

    # Update metadata
    meta_path = Path(model_dir) / f"{version}_metadata.json"
    if meta_path.exists():
        with open(meta_path) as f:
            meta = json.load(f)
        meta["test_metrics"] = results
        with open(meta_path, "w") as f:
            json.dump(meta, f, indent=2)

    # Save results
    Path(eval_dir).mkdir(parents=True, exist_ok=True)
    out_path = Path(eval_dir) / "eta_evaluation.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"  Results → {out_path}")
    return results


if __name__ == "__main__":
    evaluate_eta_model()
