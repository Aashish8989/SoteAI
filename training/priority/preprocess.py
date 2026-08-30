"""
Preprocessing Pipeline — Emergency Priority Classification
==========================================================
SOTE AI V1 — SYNTHETIC_DEMO_DATA only.
Splits data, fits preprocessor on TRAIN only (no leakage),
saves preprocessor artifact and processed splits.
"""
import sys
import json
import numpy as np
import pandas as pd
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import joblib
from training.sote_ml_engine import SotePreprocessor

RANDOM_SEED = 42
DATA_DIR = Path("c:/sote AI/sote-ai/data")
MODEL_DIR = Path("c:/sote AI/sote-ai/models/priority")
VERSION = "priority-v1.0.0"

CATEGORICAL_COLS = ["emergency_type", "severity", "consciousness_status"]
NUMERIC_COLS = ["patient_age"]
PASSTHROUGH_COLS = ["is_bleeding", "is_accident", "breathing_difficulty", "chest_pain"]
TARGET_COL = "priority_class"


def preprocess_priority_data(
    data_dir: str = str(DATA_DIR),
    model_dir: str = str(MODEL_DIR),
    version: str = VERSION,
    seed: int = RANDOM_SEED
) -> None:
    """
    Load raw synthetic data, split, fit preprocessor on train only,
    save artifacts.
    """
    data_path = Path(data_dir) / "synthetic" / "emergency_priority_synthetic.csv"
    if not data_path.exists():
        print(f"[SOTE AI] Data file not found: {data_path}. Run generate_data.py first.")
        return

    df = pd.read_csv(data_path)
    df = df.drop(columns=["data_source"], errors="ignore")

    # ── Stratified train/val/test split 70/15/15 ─────────────────────────
    rng = np.random.default_rng(seed)
    classes = df[TARGET_COL].unique()
    train_idx, val_idx, test_idx = [], [], []

    for cls in classes:
        cls_idx = df[df[TARGET_COL] == cls].index.tolist()
        rng.shuffle(cls_idx)
        n = len(cls_idx)
        n_train = int(n * 0.70)
        n_val = int(n * 0.15)
        train_idx.extend(cls_idx[:n_train])
        val_idx.extend(cls_idx[n_train:n_train + n_val])
        test_idx.extend(cls_idx[n_train + n_val:])

    df_train = df.loc[train_idx].reset_index(drop=True)
    df_val = df.loc[val_idx].reset_index(drop=True)
    df_test = df.loc[test_idx].reset_index(drop=True)

    # ── Fit preprocessor on TRAIN only ────────────────────────────────────
    preprocessor = SotePreprocessor(
        categorical_cols=CATEGORICAL_COLS,
        numeric_cols=NUMERIC_COLS,
        passthrough_cols=PASSTHROUGH_COLS,
    )

    X_train = preprocessor.fit_transform(df_train.drop(columns=[TARGET_COL]))
    X_val = preprocessor.transform(df_val.drop(columns=[TARGET_COL]))
    X_test = preprocessor.transform(df_test.drop(columns=[TARGET_COL]))

    y_train = df_train[TARGET_COL].values
    y_val = df_val[TARGET_COL].values
    y_test = df_test[TARGET_COL].values

    # ── Save splits ───────────────────────────────────────────────────────
    proc_dir = Path(data_dir) / "processed"
    proc_dir.mkdir(parents=True, exist_ok=True)
    np.savez(proc_dir / "priority_train.npz", X=X_train, y=y_train)
    np.savez(proc_dir / "priority_val.npz", X=X_val, y=y_val)
    np.savez(proc_dir / "priority_test.npz", X=X_test, y=y_test)

    feature_names = preprocessor.feature_names_
    with open(proc_dir / "priority_feature_names.json", "w") as f:
        json.dump(feature_names, f, indent=2)

    # ── Save preprocessor ─────────────────────────────────────────────────
    Path(model_dir).mkdir(parents=True, exist_ok=True)
    prep_path = Path(model_dir) / f"{version}_preprocessor.joblib"
    joblib.dump(preprocessor, prep_path)

    print(f"[SOTE AI] Priority preprocessing complete.")
    print(f"  Train: {X_train.shape}, Val: {X_val.shape}, Test: {X_test.shape}")
    print(f"  Features: {len(feature_names)}")
    print(f"  Preprocessor → {prep_path}")


if __name__ == "__main__":
    preprocess_priority_data()
