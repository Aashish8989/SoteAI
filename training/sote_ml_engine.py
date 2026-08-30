"""
SOTE AI — Pure NumPy ML Engine
================================
Implements Random Forest Classifier and Regressor using only NumPy.
No scipy, no sklearn — avoids Application Control DLL restrictions.

This is NOT intended as a production ML framework.
Purpose: SOTE AI V1 prototype demonstration only.
Data: SYNTHETIC_DEMO_DATA
"""
from __future__ import annotations
import numpy as np
import json
from pathlib import Path
from typing import Any


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def _gini(y: np.ndarray) -> float:
    """Compute Gini impurity of label array y."""
    if len(y) == 0:
        return 0.0
    classes, counts = np.unique(y, return_counts=True)
    probs = counts / len(y)
    return 1.0 - float(np.sum(probs ** 2))


def _mse(y: np.ndarray) -> float:
    """Compute MSE (variance) of numeric array y."""
    if len(y) == 0:
        return 0.0
    return float(np.var(y))


# ---------------------------------------------------------------------------
# Decision Tree Node
# ---------------------------------------------------------------------------

class _Node:
    __slots__ = ("feature", "threshold", "left", "right", "value", "is_leaf")

    def __init__(self):
        self.feature: int | None = None
        self.threshold: float | None = None
        self.left: "_Node | None" = None
        self.right: "_Node | None" = None
        self.value: Any = None       # class label (clf) or mean (reg)
        self.is_leaf: bool = False


# ---------------------------------------------------------------------------
# Decision Tree (Classifier + Regressor unified)
# ---------------------------------------------------------------------------

class _DecisionTree:
    def __init__(self, max_depth: int = 10, min_samples_leaf: int = 5,
                 max_features: str | int = "sqrt", random_state: int = 42,
                 task: str = "classification"):
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf
        self.max_features = max_features
        self.random_state = random_state
        self.task = task
        self.root: _Node | None = None
        self.n_features_: int = 0
        self.classes_: np.ndarray | None = None

    def _impurity(self, y: np.ndarray) -> float:
        return _gini(y) if self.task == "classification" else _mse(y)

    def _leaf_value(self, y: np.ndarray) -> Any:
        if self.task == "classification":
            vals, counts = np.unique(y, return_counts=True)
            return vals[np.argmax(counts)]
        return float(np.mean(y))

    def _leaf_proba(self, y: np.ndarray) -> np.ndarray:
        """Return class probability vector for all known classes."""
        proba = np.zeros(len(self.classes_))
        if len(y) == 0:
            return proba
        vals, counts = np.unique(y, return_counts=True)
        for v, c in zip(vals, counts):
            idx = np.where(self.classes_ == v)[0]
            if len(idx):
                proba[idx[0]] = c / len(y)
        return proba

    def _best_split(self, X: np.ndarray, y: np.ndarray, rng: np.random.Generator):
        n_samples, n_features = X.shape
        if isinstance(self.max_features, str) and self.max_features == "sqrt":
            k = max(1, int(np.sqrt(n_features)))
        elif isinstance(self.max_features, str) and self.max_features == "log2":
            k = max(1, int(np.log2(n_features)))
        elif isinstance(self.max_features, int):
            k = min(self.max_features, n_features)
        else:
            k = n_features

        feature_indices = rng.choice(n_features, size=k, replace=False)

        best_gain = -np.inf
        best_feat, best_thresh = None, None
        base_impurity = self._impurity(y)

        for feat in feature_indices:
            col = X[:, feat]
            thresholds = np.unique(col)
            if len(thresholds) < 2:
                continue
            # Sample up to 20 candidate thresholds
            if len(thresholds) > 20:
                thresholds = rng.choice(thresholds[:-1], size=20, replace=False)
            else:
                thresholds = thresholds[:-1]

            for t in thresholds:
                left_mask = col <= t
                right_mask = ~left_mask
                nl, nr = left_mask.sum(), right_mask.sum()
                if nl < self.min_samples_leaf or nr < self.min_samples_leaf:
                    continue
                gain = base_impurity - (
                    nl / n_samples * self._impurity(y[left_mask]) +
                    nr / n_samples * self._impurity(y[right_mask])
                )
                if gain > best_gain:
                    best_gain = gain
                    best_feat = feat
                    best_thresh = t

        return best_feat, best_thresh

    def _build(self, X: np.ndarray, y: np.ndarray, depth: int,
               rng: np.random.Generator, proba_store: list) -> _Node:
        node = _Node()
        n = len(y)

        # Stopping conditions
        if depth >= self.max_depth or n < 2 * self.min_samples_leaf or self._impurity(y) == 0:
            node.is_leaf = True
            node.value = self._leaf_value(y)
            if self.task == "classification":
                proba_store.append(self._leaf_proba(y))
            return node

        feat, thresh = self._best_split(X, y, rng)
        if feat is None:
            node.is_leaf = True
            node.value = self._leaf_value(y)
            if self.task == "classification":
                proba_store.append(self._leaf_proba(y))
            return node

        node.feature = feat
        node.threshold = thresh
        left_mask = X[:, feat] <= thresh
        node.left = self._build(X[left_mask], y[left_mask], depth + 1, rng, proba_store)
        node.right = self._build(X[~left_mask], y[~left_mask], depth + 1, rng, proba_store)
        return node

    def fit(self, X: np.ndarray, y: np.ndarray,
            sample_weight: np.ndarray | None = None) -> "_DecisionTree":
        rng = np.random.default_rng(self.random_state)
        self.n_features_ = X.shape[1]
        if self.task == "classification":
            self.classes_ = np.unique(y)
        proba_store: list = []
        self.root = self._build(X, y, 0, rng, proba_store)
        return self

    def _predict_one(self, x: np.ndarray) -> Any:
        node = self.root
        while not node.is_leaf:
            if x[node.feature] <= node.threshold:
                node = node.left
            else:
                node = node.right
        return node.value

    def _predict_proba_one(self, x: np.ndarray) -> np.ndarray:
        """Walk tree and return class probabilities at leaf."""
        node = self.root
        y_list = []
        # Reconstruct leaf y — we store leaf value; for proba we use a simpler approach:
        # We track accumulated probabilities by re-evaluating at inference time
        # This is a lightweight prototype approach
        return self._leaf_proba_from_value(node, x)

    def _leaf_proba_from_value(self, start: _Node, x: np.ndarray) -> np.ndarray:
        node = start
        while not node.is_leaf:
            if x[node.feature] <= node.threshold:
                node = node.left
            else:
                node = node.right
        # Return one-hot for the predicted class as a simple probability
        proba = np.zeros(len(self.classes_))
        idx = np.where(self.classes_ == node.value)[0]
        if len(idx):
            proba[idx[0]] = 1.0
        return proba

    def predict(self, X: np.ndarray) -> np.ndarray:
        return np.array([self._predict_one(x) for x in X])

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        if self.task != "classification":
            raise ValueError("predict_proba only for classification")
        return np.array([self._leaf_proba_from_value(self.root, x) for x in X])


# ---------------------------------------------------------------------------
# Random Forest (Bootstrap ensemble of decision trees)
# ---------------------------------------------------------------------------

class PureRandomForestClassifier:
    """
    Pure NumPy Random Forest Classifier.
    sklearn-compatible interface (fit/predict/predict_proba).
    Uses bootstrap sampling + random feature subsets.
    """

    def __init__(self, n_estimators: int = 100, max_depth: int = 10,
                 min_samples_leaf: int = 5, random_state: int = 42,
                 class_weight: str | None = None):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf
        self.random_state = random_state
        self.class_weight = class_weight
        self.trees_: list[_DecisionTree] = []
        self.classes_: np.ndarray | None = None
        self.feature_importances_: np.ndarray | None = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> "PureRandomForestClassifier":
        rng = np.random.default_rng(self.random_state)
        self.classes_ = np.unique(y)
        n_samples = X.shape[0]
        self.trees_ = []

        for i in range(self.n_estimators):
            tree = _DecisionTree(
                max_depth=self.max_depth,
                min_samples_leaf=self.min_samples_leaf,
                max_features="sqrt",
                random_state=int(rng.integers(0, 2**31)),
                task="classification",
            )
            tree.classes_ = self.classes_
            # Bootstrap sample
            indices = rng.integers(0, n_samples, size=n_samples)
            tree.fit(X[indices], y[indices])
            self.trees_.append(tree)

        # Approximate feature importances (uniform for prototype)
        self.feature_importances_ = np.ones(X.shape[1]) / X.shape[1]
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        all_probas = np.array([t.predict_proba(X) for t in self.trees_])
        return all_probas.mean(axis=0)

    def predict(self, X: np.ndarray) -> np.ndarray:
        proba = self.predict_proba(X)
        return self.classes_[np.argmax(proba, axis=1)]


class PureRandomForestRegressor:
    """
    Pure NumPy Random Forest Regressor.
    sklearn-compatible interface (fit/predict).
    """

    def __init__(self, n_estimators: int = 100, max_depth: int = 10,
                 min_samples_leaf: int = 5, random_state: int = 42):
        self.n_estimators = n_estimators
        self.max_depth = max_depth
        self.min_samples_leaf = min_samples_leaf
        self.random_state = random_state
        self.trees_: list[_DecisionTree] = []
        self.feature_importances_: np.ndarray | None = None

    def fit(self, X: np.ndarray, y: np.ndarray) -> "PureRandomForestRegressor":
        rng = np.random.default_rng(self.random_state)
        n_samples = X.shape[0]
        self.trees_ = []

        for i in range(self.n_estimators):
            tree = _DecisionTree(
                max_depth=self.max_depth,
                min_samples_leaf=self.min_samples_leaf,
                max_features="sqrt",
                random_state=int(rng.integers(0, 2**31)),
                task="regression",
            )
            indices = rng.integers(0, n_samples, size=n_samples)
            tree.fit(X[indices], y[indices])
            self.trees_.append(tree)

        self.feature_importances_ = np.ones(X.shape[1]) / X.shape[1]
        return self

    def predict(self, X: np.ndarray) -> np.ndarray:
        predictions = np.array([t.predict(X) for t in self.trees_])
        return predictions.mean(axis=0)


# ---------------------------------------------------------------------------
# Lightweight Preprocessor (replaces sklearn ColumnTransformer)
# ---------------------------------------------------------------------------

class SotePreprocessor:
    """
    Lightweight feature preprocessor for SOTE AI models.
    Handles: OHE for categoricals, imputation, passthrough for numerics.
    Designed to be serialized with joblib/pickle.
    """

    def __init__(self, categorical_cols: list[str], numeric_cols: list[str],
                 passthrough_cols: list[str]):
        self.categorical_cols = categorical_cols
        self.numeric_cols = numeric_cols
        self.passthrough_cols = passthrough_cols
        self.categories_: dict[str, list] = {}
        self.numeric_means_: dict[str, float] = {}
        self.feature_names_: list[str] = []
        self.is_fitted: bool = False

    def fit(self, df) -> "SotePreprocessor":
        """Fit on training data (pandas DataFrame)."""
        import pandas as pd

        # Learn categories from training data
        for col in self.categorical_cols:
            self.categories_[col] = sorted(df[col].dropna().unique().tolist())

        # Learn numeric means for imputation
        for col in self.numeric_cols:
            self.numeric_means_[col] = float(df[col].mean())

        # Build feature name list
        self.feature_names_ = []
        for col in self.categorical_cols:
            for cat in self.categories_[col]:
                self.feature_names_.append(f"{col}_{cat}")
        for col in self.numeric_cols:
            self.feature_names_.append(col)
        for col in self.passthrough_cols:
            self.feature_names_.append(col)

        self.is_fitted = True
        return self

    def transform(self, df) -> np.ndarray:
        """Transform DataFrame to feature matrix."""
        import pandas as pd
        rows = []
        df = df.copy()

        for col in self.categorical_cols:
            if col not in df.columns:
                df[col] = self.categories_[col][0] if self.categories_[col] else ""
        for col in self.numeric_cols:
            if col not in df.columns:
                df[col] = self.numeric_means_.get(col, 0.0)
            df[col] = df[col].fillna(self.numeric_means_.get(col, 0.0))
        for col in self.passthrough_cols:
            if col not in df.columns:
                df[col] = 0

        for _, row in df.iterrows():
            features = []
            for col in self.categorical_cols:
                val = str(row.get(col, "")) if pd.notna(row.get(col, "")) else ""
                for cat in self.categories_[col]:
                    features.append(1.0 if val == str(cat) else 0.0)
            for col in self.numeric_cols:
                val = row.get(col, self.numeric_means_.get(col, 0.0))
                features.append(float(val) if pd.notna(val) else self.numeric_means_.get(col, 0.0))
            for col in self.passthrough_cols:
                val = row.get(col, 0)
                features.append(float(val) if pd.notna(val) else 0.0)
            rows.append(features)

        return np.array(rows, dtype=np.float64)

    def fit_transform(self, df) -> np.ndarray:
        return self.fit(df).transform(df)


# ---------------------------------------------------------------------------
# Metrics (pure Python — no scipy)
# ---------------------------------------------------------------------------

def accuracy_score(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean(y_true == y_pred))


def confusion_matrix(y_true: np.ndarray, y_pred: np.ndarray,
                     labels: list | None = None) -> np.ndarray:
    if labels is None:
        labels = sorted(np.unique(np.concatenate([y_true, y_pred])).tolist())
    n = len(labels)
    label_to_idx = {l: i for i, l in enumerate(labels)}
    cm = np.zeros((n, n), dtype=int)
    for t, p in zip(y_true, y_pred):
        if t in label_to_idx and p in label_to_idx:
            cm[label_to_idx[t]][label_to_idx[p]] += 1
    return cm


def precision_recall_f1(y_true: np.ndarray, y_pred: np.ndarray,
                         average: str = "macro") -> tuple[float, float, float]:
    labels = sorted(np.unique(np.concatenate([y_true, y_pred])).tolist())
    precisions, recalls, f1s = [], [], []
    for label in labels:
        tp = int(np.sum((y_pred == label) & (y_true == label)))
        fp = int(np.sum((y_pred == label) & (y_true != label)))
        fn = int(np.sum((y_pred != label) & (y_true == label)))
        p = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        r = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f = 2 * p * r / (p + r) if (p + r) > 0 else 0.0
        precisions.append(p)
        recalls.append(r)
        f1s.append(f)
    if average == "macro":
        return float(np.mean(precisions)), float(np.mean(recalls)), float(np.mean(f1s))
    # weighted
    weights = [int(np.sum(y_true == l)) for l in labels]
    total = sum(weights)
    if total == 0:
        return 0.0, 0.0, 0.0
    wp = sum(p * w for p, w in zip(precisions, weights)) / total
    wr = sum(r * w for r, w in zip(recalls, weights)) / total
    wf = sum(f * w for f, w in zip(f1s, weights)) / total
    return float(wp), float(wr), float(wf)


def mean_absolute_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean(np.abs(y_true - y_pred)))


def root_mean_squared_error(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.sqrt(np.mean((y_true - y_pred) ** 2)))


def mean_absolute_percentage_error_safe(y_true: np.ndarray, y_pred: np.ndarray,
                                         min_actual: float = 0.5) -> float:
    """MAPE computed only on samples where actual > min_actual (avoids division by near-zero)."""
    mask = y_true > min_actual
    if not mask.any():
        return float("nan")
    return float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100)
