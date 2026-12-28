"""
Model training with chronological train-test split (no data leakage).
"""

from typing import Any, Dict, Tuple
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from ml.evaluation import evaluate_predictions
from ml.feature_engineering import engineer_features
from ml.preprocessing import preprocess_sales_data

FEATURE_COLS = [
    "category",
    "selling_price",
    "discount_pct",
    "day_of_week",
    "month",
    "season",
    "previous_demand",
    "stock_quantity",
]
TARGET_COL = "quantity_sold"


def train_demand_model(raw_sales_df: pd.DataFrame) -> Dict[str, Any]:
    """
    Train a GradientBoostingRegressor on chronological sales data.
    If fewer than 14 rows exist, returns a clearly labelled baseline mode.
    """
    df = preprocess_sales_data(raw_sales_df)
    df = engineer_features(df)

    if len(df) < 14:
        return {
            "status": "baseline",
            "model": None,
            "metrics": {"mae": None, "rmse": None},
            "message": "Insufficient historical data (< 14 records). Using clearly labelled baseline forecast.",
        }

    # Chronological 80/20 split
    split_idx = max(1, int(len(df) * 0.8))
    train_df = df.iloc[:split_idx]
    test_df = df.iloc[split_idx:]

    X_train = train_df[FEATURE_COLS]
    y_train = train_df[TARGET_COL]
    X_test = test_df[FEATURE_COLS]
    y_test = test_df[TARGET_COL]

    preprocessor = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["category", "season"]),
            (
                "num",
                "passthrough",
                ["selling_price", "discount_pct", "day_of_week", "month", "previous_demand", "stock_quantity"],
            ),
        ]
    )

    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("regressor", GradientBoostingRegressor(n_estimators=100, random_state=42)),
        ]
    )

    pipeline.fit(X_train, y_train)
    preds = pipeline.predict(X_test).clip(min=0)
    metrics = evaluate_predictions(y_test, preds)

    return {
        "status": "trained",
        "model": pipeline,
        "metrics": metrics,
        "train_size": len(train_df),
        "test_size": len(test_df),
        "message": f"Trained GradientBoostingRegressor on {len(train_df)} records; evaluated on {len(test_df)} chronological test records.",
    }
