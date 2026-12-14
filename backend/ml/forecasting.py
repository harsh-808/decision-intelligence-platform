
import math

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing


def train_forecasting_model(
    df,
    date_column,
    target_column,
    periods=5,
):
    if not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("Dataset is empty or invalid.")

    if date_column not in df.columns:
        raise ValueError(f"Date column '{date_column}' was not found.")

    if target_column not in df.columns:
        raise ValueError(f"Target column '{target_column}' was not found.")

    if date_column == target_column:
        raise ValueError("Date and target columns must be different.")

    if not isinstance(periods, int) or periods < 1 or periods > 365:
        raise ValueError("Forecast periods must be between 1 and 365.")

    # Keep only the date and target columns.
    data = df[[date_column, target_column]].copy()

    # Convert values to their appropriate data types.
    data[date_column] = pd.to_datetime(
        data[date_column],
        errors="coerce"
    )

    data[target_column] = pd.to_numeric(
        data[target_column],
        errors="coerce"
    )

    # Remove invalid observations.
    data = data.dropna()

    if data.empty:
        raise ValueError("No valid date and numerical observations found.")

    # Combine observations that share the same date.
    data = (
        data.groupby(date_column)[target_column]
        .mean()
        .sort_index()
    )

    if len(data) < 8:
        raise ValueError(
            "At least 8 valid observations are required for forecasting."
        )

    # Forecasting requires consistently spaced observations.
    frequency = pd.infer_freq(data.index)

    if frequency is None:
        raise ValueError(
            "Dates must have a consistent time interval, "
            "such as daily, weekly, or monthly."
        )

    data.index = pd.DatetimeIndex(data.index, freq=frequency)

    # Split the data chronologically.
    test_size = max(1, math.ceil(len(data) * 0.2))

    train_data = data.iloc[:-test_size]
    test_data = data.iloc[-test_size:]

    if len(train_data) < 5:
        raise ValueError(
            "Not enough historical observations for model training."
        )

    # Train a model on historical training data.
    evaluation_model = ExponentialSmoothing(
        train_data,
        trend="add",
        initialization_method="estimated",
    )

    evaluation_fit = evaluation_model.fit()

    # Predict the held-out observations.
    predictions = evaluation_fit.forecast(len(test_data))

    actual_values = test_data.to_numpy()
    predicted_values = predictions.to_numpy()

    # Calculate evaluation metrics.
    mae = float(
        np.mean(np.abs(actual_values - predicted_values))
    )

    rmse = float(
        np.sqrt(np.mean((actual_values - predicted_values) ** 2))
    )

    # Train a final model using the complete historical dataset.
    final_model = ExponentialSmoothing(
        data,
        trend="add",
        initialization_method="estimated",
    )

    final_fit = final_model.fit()

    # Forecast future values.
    future_predictions = final_fit.forecast(periods)

    forecast_results = [
        {
            "date": date.strftime("%Y-%m-%d"),
            "predicted_value": round(float(value), 4),
        }
        for date, value in future_predictions.items()
    ]

    return {
        "status": "completed",
        "algorithm": "holt_exponential_smoothing",
        "date_column": date_column,
        "target_column": target_column,
        "historical_observations": len(data),
        "training_observations": len(train_data),
        "testing_observations": len(test_data),
        "forecast_periods": periods,
        "frequency": frequency,
        "evaluation": {
            "mae": round(mae, 4),
            "rmse": round(rmse, 4),
        },
        "forecast": forecast_results,
    }
