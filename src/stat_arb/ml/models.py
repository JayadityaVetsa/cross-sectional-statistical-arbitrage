from __future__ import annotations

import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


def train_ridge_model(features: pd.DataFrame, labels: pd.Series, alpha: float = 1.0) -> Pipeline:
    aligned = features.join(labels.rename("label")).dropna()
    model = Pipeline([("scale", StandardScaler()), ("ridge", Ridge(alpha=alpha))])
    model.fit(aligned.drop(columns=["label"]), aligned["label"])
    return model


def predict_panel_returns(model: Pipeline, features: pd.DataFrame) -> pd.Series:
    clean = features.dropna()
    predictions = pd.Series(index=features.index, dtype=float)
    if not clean.empty:
        predictions.loc[clean.index] = model.predict(clean)
    return predictions
