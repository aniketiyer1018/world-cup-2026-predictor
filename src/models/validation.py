"""Reusable model-validation helpers extracted from the notebooks."""

from __future__ import annotations

from typing import Dict, Tuple

import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, brier_score_loss, log_loss


def result_label(row, class_to_int: Dict[str, int] = {"home_win": 2, "draw": 1, "away_win": 0}):
    if row["home_score"] > row["away_score"]:
        return class_to_int["home_win"]
    if row["home_score"] < row["away_score"]:
        return class_to_int["away_win"]
    return class_to_int["draw"]

def get_tournament_matches(df: pd.DataFrame, tournaments: Dict[int, Tuple[str, str]], year: int):
    start, end = tournaments[year]
    start, end = pd.Timestamp(start), pd.Timestamp(end)
    is_wc = df["tournament"].str.contains("World Cup", case=False, na=False)
    is_qual = df["tournament"].str.contains("qual", case=False, na=False)
    m = (df["date"] >= start) & (df["date"] <= end) & is_wc & (~is_qual)
    return df[m]

def get_train_before(df: pd.DataFrame, tournaments: Dict[int, Tuple[str, str]], year: int):
    start = pd.Timestamp(tournaments[year][0])
    return df[df["date"] < start]

def rps(y_true, proba):
    """Mean Ranked Probability Score over ordered classes [away,draw,home]."""
    oh = np.zeros_like(proba)
    oh[np.arange(len(y_true)), np.asarray(y_true)] = 1
    cum_p = np.cumsum(proba, axis=1)
    cum_o = np.cumsum(oh, axis=1)
    return np.mean(np.sum((cum_p - cum_o) ** 2, axis=1) / (proba.shape[1] - 1))

def score_block(y_true, proba):
    """Return the standard validation metrics for a probability block."""
    proba = proba / proba.sum(axis=1, keepdims=True)  # kill float drift
    return {
        "log_loss": log_loss(y_true, proba, labels=[0, 1, 2]),
        "rps": rps(y_true, proba),
        "accuracy": accuracy_score(y_true, proba.argmax(1)),
        "n": len(y_true),
    }

def fit_calibrators(P, y, method):
    cals = []
    for k in range(3):
        target = (y == k).astype(int)
        if method == "isotonic":
            c = IsotonicRegression(out_of_bounds="clip").fit(P[:, k], target)
        else:  # platt / sigmoid
            c = LogisticRegression().fit(P[:, k].reshape(-1, 1), target)
        cals.append(c)
    return cals

def apply_calibrators(P, cals, method):
    cols = []
    for k in range(3):
        if method == "isotonic":
            cols.append(cals[k].predict(P[:, k]))
        else:
            cols.append(cals[k].predict_proba(P[:, k].reshape(-1, 1))[:, 1])
    out = np.vstack(cols).T
    out = np.clip(out, 1e-6, None)
    return out / out.sum(axis=1, keepdims=True)  # renormalize to sum 1

def mean_brier(P, y):
    return np.mean([brier_score_loss((y == k).astype(int), P[:, k]) for k in range(3)])
