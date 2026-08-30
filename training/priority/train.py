"""
Training Script — Priority Classifier
======================================
SOTE AI V1 — SYNTHETIC_DEMO_DATA only.
Trains a PureRandomForestClassifier (no sklearn/scipy dependency).
"""
import sys
import json
import numpy as np
from pathlib import Path
import datetime
import joblib

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from training.sote_ml_engine import (
    PureRandomForestClassifier,
    accuracy_score, precision_recall_f1
)

DATA_DIR = Path("c:/sote AI/sote-ai/data/processed")
MODEL_DIR = Path("c:/sote AI/sote-ai/models/priority")
VERSION = "priority-v1.0.0"
RANDOM_SEED = 42


def train_priority_model(
    data_dir: str = str(DATA_DIR),
    model_dir: str = str(MODEL_DIR),
    version: str = VERSION,
    seed: int = RANDOM_SEED
) -> None:
    """Train priority Random Forest classifier on preprocessed splits."""

    data_path = Path(data_dir)
    train = np.load(data_path / "priority_train.npz", allow_pickle=True)
    val = np.load(data_path / "priority_val.npz", allow_pickle=True)
    X_train, y_train = train["X"], train["y"]
    X_val, y_val = val["X"], val["y"]

    with open(data_path / "priority_feature_names.json") as f:
        feature_names = json.load(f)

    print(f"[SOTE AI] Training PureRandomForestClassifier on {X_train.shape[0]} samples...")
    model = PureRandomForestClassifier(
        n_estimators=100,   # reduced for speed on prototype
        max_depth=10,
        min_samples_leaf=5,
        random_state=seed,
        class_weight="balanced",
    )
    model.fit(X_train, y_train)

    # Validation metrics
    y_pred = model.predict(X_val)
    acc = accuracy_score(y_val, y_pred)
    prec_macro, rec_macro, f1_macro = precision_recall_f1(y_val, y_pred, average="macro")
    prec_w, rec_w, f1_w = precision_recall_f1(y_val, y_pred, average="weighted")

    print(f"  Val Accuracy:       {acc:.4f}")
    print(f"  Val F1 (macro):     {f1_macro:.4f}")
    print(f"  Val F1 (weighted):  {f1_w:.4f}")
    print("  NOTE: All metrics on SYNTHETIC_DEMO_DATA.")

    # Save model
    Path(model_dir).mkdir(parents=True, exist_ok=True)
    model_path = Path(model_dir) / f"{version}.joblib"
    joblib.dump(model, model_path)
    print(f"  Model → {model_path}")

    # Save metadata
    metadata = {
        "model_name": "priority",
        "model_version": version,
        "model_type": "PureRandomForestClassifier",
        "framework": "sote_ml_engine (pure NumPy)",
        "random_seed": seed,
        "training_timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "dataset_version": "synthetic-v1.0",
        "data_source": "SYNTHETIC_DEMO_DATA",
        "feature_list": feature_names,
        "target": "priority_class",
        "classes": list(model.classes_.tolist()),
        "hyperparameters": {
            "n_estimators": 100,
            "max_depth": 10,
            "min_samples_leaf": 5,
            "class_weight": "balanced",
        },
        "val_metrics": {
            "accuracy": round(acc, 4),
            "precision_macro": round(prec_macro, 4),
            "recall_macro": round(rec_macro, 4),
            "f1_macro": round(f1_macro, 4),
            "f1_weighted": round(f1_w, 4),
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
    train_priority_model()
