"""
Evaluation Script — Priority Classifier
========================================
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
    accuracy_score, precision_recall_f1, confusion_matrix
)

DATA_DIR = Path("c:/sote AI/sote-ai/data/processed")
MODEL_DIR = Path("c:/sote AI/sote-ai/models/priority")
EVAL_DIR = Path("c:/sote AI/sote-ai/evaluation/results")
VERSION = "priority-v1.0.0"


def evaluate_priority_model(
    data_dir: str = str(DATA_DIR),
    model_dir: str = str(MODEL_DIR),
    eval_dir: str = str(EVAL_DIR),
    version: str = VERSION,
) -> dict:
    """Evaluate priority model on held-out test set."""

    print("\n[SOTE AI] Evaluating Priority Classifier...")
    print("  NOTE: All metrics measured on SYNTHETIC_DEMO_DATA.")
    print("  Not validated on real EMS data.")

    model_path = Path(model_dir) / f"{version}.joblib"
    if not model_path.exists():
        print(f"  Model not found: {model_path}. Run train.py first.")
        return {}

    model = joblib.load(model_path)
    test = np.load(Path(data_dir) / "priority_test.npz", allow_pickle=True)
    X_test, y_test = test["X"], test["y"]

    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    prec_macro, rec_macro, f1_macro = precision_recall_f1(y_test, y_pred, "macro")
    prec_w, rec_w, f1_w = precision_recall_f1(y_test, y_pred, "weighted")
    classes = sorted(np.unique(np.concatenate([y_test, y_pred])).tolist())
    cm = confusion_matrix(y_test, y_pred, labels=classes)

    print(f"  Test Accuracy:       {acc:.4f}")
    print(f"  Test Precision (M):  {prec_macro:.4f}")
    print(f"  Test Recall (M):     {rec_macro:.4f}")
    print(f"  Test F1 (macro):     {f1_macro:.4f}")
    print(f"  Test F1 (weighted):  {f1_w:.4f}")
    print(f"  Classes: {classes}")
    print(f"  Confusion Matrix:\n{cm}")

    # Class distribution in test set
    class_dist = {c: int(np.sum(y_test == c)) for c in classes}
    print(f"  Test class distribution: {class_dist}")

    results = {
        "model_version": version,
        "evaluation_timestamp": datetime.datetime.utcnow().isoformat() + "Z",
        "data_source": "SYNTHETIC_DEMO_DATA",
        "disclaimer": "Metrics measured on synthetic data only. Not validated on real EMS data.",
        "n_test_samples": int(len(y_test)),
        "class_distribution": class_dist,
        "accuracy": round(acc, 4),
        "precision_macro": round(prec_macro, 4),
        "recall_macro": round(rec_macro, 4),
        "f1_macro": round(f1_macro, 4),
        "f1_weighted": round(f1_w, 4),
        "confusion_matrix": {
            "labels": classes,
            "matrix": cm.tolist(),
        },
        "unavailable_metrics": {
            "real_world_performance": "NOT_EVALUATED — requires real EMS data",
            "clinical_validation": "NOT_EVALUATED",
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

    # Save evaluation results
    Path(eval_dir).mkdir(parents=True, exist_ok=True)
    out_path = Path(eval_dir) / "priority_evaluation.json"
    with open(out_path, "w") as f:
        json.dump(results, f, indent=2)
    print(f"  Results → {out_path}")
    return results


if __name__ == "__main__":
    evaluate_priority_model()
