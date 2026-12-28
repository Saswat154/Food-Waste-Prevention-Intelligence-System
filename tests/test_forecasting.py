import pandas as pd
from database.operations import get_demo_inventory
from services.forecasting_service import run_forecasting_pipeline


def test_forecasting_pipeline_runs():
    inv_df = pd.DataFrame(get_demo_inventory())
    result = run_forecasting_pipeline(inv_df, horizon_days=7)
    assert result["train_status"] == "trained"
    assert "mae" in result["metrics"]
    assert "rmse" in result["metrics"]
    assert not result["forecasts_df"].empty
