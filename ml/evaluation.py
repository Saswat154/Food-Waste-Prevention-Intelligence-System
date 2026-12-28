"""
Model evaluation metrics (MAE and RMSE) for demand forecasting.
"""

from typing import Dict
import numpy as np
from sklearn.metrics import mean_absolute_error, root_mean_squared_error


def evaluate_predictions(y_true, y_pred) -> Dict[str, float]:
    """Compute MAE and RMSE."""
    y_true_arr = np.asarray(y_true, dtype=float)
    y_pred_arr = np.asarray(y_pred, dtype=float)
    if len(y_true_arr) == 0:
        return {"mae": 0.0, "rmse": 0.0}
    mae = float(mean_absolute_error(y_true_arr, y_pred_arr))
    rmse = float(root_mean_squared_error(y_true_arr, y_pred_arr))
    return {"mae": round(mae, 4), "rmse": round(rmse, 4)}
