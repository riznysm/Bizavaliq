import numpy as np
import pandas as pd

from sklearn.linear_model import LinearRegression
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
)

from .prepare_sales_data import (
    DATA_PATH,
    validate_dataset,
)


def build_forecast(months: int = 6) -> dict:

    if not 1 <= months <= 12:
        raise ValueError("Forecast must be 1–12 months.")

    # 1. Load and validate data
    data = validate_dataset(pd.read_csv(DATA_PATH))

    # 2. Calculate monthly revenue
    monthly = (
        data.groupby("date", as_index=False)["revenue"]
        .sum()
        .sort_values("date")
        .reset_index(drop=True)
    )

    if len(monthly) < 24:
        raise ValueError(
            "At least 24 months of data is required."
        )

    start_date = monthly["date"].iloc[0]

    # 3. Feature engineering
    def create_features(dates):
        dates = pd.DatetimeIndex(dates)

        return pd.DataFrame({
            "month_index": (
                (dates.year - start_date.year) * 12
                + dates.month
                - start_date.month
            ),
            "year_end": dates.month.isin(
                [11, 12]
            ).astype(int),
        })

    X = create_features(monthly["date"])
    y = monthly["revenue"]

    # 4. Chronological train/test split
    split = len(monthly) - 6

    X_train = X.iloc[:split]
    X_test = X.iloc[split:]

    y_train = y.iloc[:split]
    y_test = y.iloc[split:]

    # 5. Model training
    model = LinearRegression()
    model.fit(X_train, y_train)

    # 6. Model evaluation
    test_predictions = model.predict(X_test)

    mae = mean_absolute_error(
        y_test, test_predictions
    )

    rmse = np.sqrt(
        mean_squared_error(
            y_test, test_predictions
        )
    )

    # Compare with a simple baseline
    baseline = np.repeat(
        y_train.iloc[-1],
        len(y_test),
    )

    baseline_mae = mean_absolute_error(
        y_test, baseline
    )

    # 7. Retrain using all historical data
    model.fit(X, y)

    future_dates = pd.date_range(
        start=(
            monthly["date"].iloc[-1]
            + pd.offsets.MonthBegin(1)
        ),
        periods=months,
        freq="MS",
    )

    future_features = create_features(future_dates)

    predictions = model.predict(future_features)

    # 8. Prepare API response
    history = [
        {
            "date": date.strftime("%Y-%m-%d"),
            "revenue": round(float(revenue), 2),
        }
        for date, revenue in zip(
            monthly["date"],
            monthly["revenue"],
        )
    ]

    forecast = [
        {
            "date": date.strftime("%Y-%m-%d"),
            "revenue": round(float(revenue), 2),
        }
        for date, revenue in zip(
            future_dates,
            predictions,
        )
    ]

    return {
        "model": "Linear Regression",
        "data_source": "Synthetic demonstration data",
        "training_months": len(X_train),
        "testing_months": len(X_test),
        "metrics": {
            "mae": round(float(mae), 2),
            "rmse": round(float(rmse), 2),
            "baseline_mae": round(
                float(baseline_mae), 2
            ),
        },
        "history": history,
        "forecast": forecast,
    }


if __name__ == "__main__":
    import json

    result = build_forecast()

    print(json.dumps(result, indent=2))