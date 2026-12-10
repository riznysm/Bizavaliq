from io import BytesIO

import numpy as np
import pandas as pd

from sklearn.ensemble import IsolationForest
from sklearn.linear_model import LinearRegression


REQUIRED = [
    "date",
    "name",
    "revenue",
    "expenses",
]

MAX_BYTES = 2 * 1024 * 1024


def read_csv(raw: bytes) -> pd.DataFrame:

    if not raw or len(raw) > MAX_BYTES:
        raise ValueError(
            "Choose a CSV file up to 2 MiB."
        )

    try:
        return pd.read_csv(
            BytesIO(raw),
            dtype=str,
            encoding="utf-8-sig",
            nrows=50001,
        )

    except (ValueError, UnicodeError) as exc:
        raise ValueError(
            "Unable to read the CSV file."
        ) from exc


def validate(data: pd.DataFrame) -> pd.DataFrame:

    data = data.copy()

    data.columns = (
        data.columns.str.strip().str.lower()
    )

    if (
        data.columns.duplicated().any()
        or not set(REQUIRED).issubset(data.columns)
    ):
        raise ValueError(
            "Required columns: date, name, "
            "revenue, expenses."
        )

    data = data[REQUIRED].copy()

    if (
        data.empty
        or len(data) > 50000
        or data.isna().any().any()
    ):
        raise ValueError(
            "Use 1–50,000 complete records "
            "without missing values."
        )

    dates = data["date"].astype(str)

    if not dates.str.fullmatch(
        r"\d{4}-\d{2}-01"
    ).all():
        raise ValueError(
            "Use monthly dates such as 2024-01-01."
        )

    data["date"] = pd.to_datetime(
        dates,
        format="%Y-%m-%d",
        errors="raise",
    )

    data["name"] = (
        data["name"].astype(str).str.strip()
    )

    if not data["name"].str.len().between(
        1, 150
    ).all():
        raise ValueError(
            "Product names must contain "
            "1–150 characters."
        )

    for column in ["revenue", "expenses"]:

        values = pd.to_numeric(
            data[column],
            errors="raise",
        ).astype(float)

        if (
            not np.isfinite(values).all()
            or not values.between(0, 1e12).all()
        ):
            raise ValueError(
                f"{column} must contain valid "
                "non-negative amounts."
            )

        data[column] = values

    if data.duplicated(
        ["date", "name"]
    ).any():
        raise ValueError(
            "Use one record per product per month."
        )

    dates = pd.DatetimeIndex(
        data["date"].unique()
    ).sort_values()

    if not 24 <= len(dates) <= 120:
        raise ValueError(
            "Provide 24–120 consecutive months "
            "of business data."
        )

    expected = pd.date_range(
        dates[0],
        dates[-1],
        freq="MS",
    )

    if not dates.equals(expected):
        raise ValueError(
            "Historical data contains missing months."
        )

    return data.sort_values("date")


# FEATURE ENGINEERING

def features(dates, start):

    dates = pd.DatetimeIndex(dates)

    t = (
        (dates.year - start.year) * 12
        + dates.month
        - start.month
    )

    angle = (
        2 * np.pi * (dates.month - 1) / 12
    )

    return np.column_stack([
        t,
        np.sin(angle),
        np.cos(angle),
    ])


# REVENUE FORECASTING

def forecast(monthly, months):

    dates = pd.DatetimeIndex(monthly.index)

    y = monthly["revenue"].to_numpy()

    X = features(
        dates,
        dates[0],
    )

    split = len(y) - 6

    model = LinearRegression().fit(
        X[:split],
        y[:split],
    )

    predicted = np.maximum(
        model.predict(X[split:]),
        0,
    )

    baseline = y[
        split - 12:len(y) - 12
    ]

    actual = y[split:]

    model_mae = float(
        np.mean(np.abs(actual - predicted))
    )

    baseline_mae = float(
        np.mean(np.abs(actual - baseline))
    )

    use_model = model_mae < baseline_mae

    future_dates = pd.date_range(
        dates[-1] + pd.offsets.MonthBegin(1),
        periods=months,
        freq="MS",
    )

    if use_model:

        model.fit(X, y)

        future = np.maximum(
            model.predict(
                features(
                    future_dates,
                    dates[0],
                )
            ),
            0,
        )

        errors = actual - predicted

    else:

        future = y[-12:][:months]

        errors = actual - baseline

    return {
        "method": (
            "Trend and seasonal patterns"
            if use_model
            else "Same months last year"
        ),

        "average_error": round(
            float(np.mean(np.abs(errors))),
            2,
        ),

        "rmse": round(
            float(np.sqrt(np.mean(errors ** 2))),
            2,
        ),

        "model_mae": round(model_mae, 2),

        "baseline_mae": round(baseline_mae, 2),

        "predictions": [
            {
                "date": date.strftime("%Y-%m-%d"),
                "revenue": round(float(value), 2),
            }
            for date, value in zip(
                future_dates,
                future,
            )
        ],
    }


# ANOMALY DETECTION

def detect_anomalies(monthly):

    amounts = monthly[
        ["revenue", "expenses"]
    ].to_numpy()

    changes = np.diff(
        amounts,
        axis=0,
    )

    scale = np.maximum(
        np.median(np.abs(amounts), axis=0),
        1,
    )

    X = changes / scale

    if np.allclose(X, X[0]):
        return []

    model = IsolationForest(
        n_estimators=100,
        contamination="auto",
        random_state=42,
    ).fit(X)

    labels = model.predict(X)

    scores = model.decision_function(X)

    center = np.median(X, axis=0)

    spread = np.maximum(
        np.median(
            np.abs(X - center),
            axis=0,
        ),
        0.01,
    )

    results = []

    for i in np.flatnonzero(labels == -1):

        j = int(
            np.argmax(
                np.abs(X[i] - center) / spread
            )
        )

        change = float(changes[i, j])

        results.append({
            "date": monthly.index[
                i + 1
            ].strftime("%Y-%m-%d"),

            "metric": [
                "Revenue",
                "Expenses",
            ][j],

            "change": round(change, 2),

            "score": float(scores[i]),
        })

    return sorted(
        results,
        key=lambda item: item["score"],
    )[:12]


# INTELLIGENT BUSINESS RECOMMENDATIONS

def recommendations(data, monthly, anomalies):

    products = data.groupby("name")[
        ["revenue", "expenses"]
    ].sum()

    profits = (
        products["revenue"]
        - products["expenses"]
    )

    output = []

    lowest = profits.idxmin()

    if profits.loc[lowest] < 0:

        output.append(
            f"{lowest} recorded a total loss of "
            f"LKR {abs(profits.loc[lowest]):,.2f}. "
            "Review its costs and pricing."
        )

    best = profits.idxmax()

    if profits.loc[best] > 0:

        output.append(
            f"{best} generated the highest "
            f"recorded profit "
            f"(LKR {profits.loc[best]:,.2f}). "
            "Review demand and margins "
            "before expanding."
        )

    recent = monthly.iloc[-1]

    previous = monthly.iloc[-4:-1].mean()

    if (
        recent["expenses"]
        > previous["expenses"] * 1.2
    ):
        output.append(
            "Latest monthly expenses exceed the "
            "previous three-month average by more "
            "than 20%. Review recent spending."
        )

    if anomalies:

        output.append(
            "Review flagged monthly changes "
            "against invoices, promotions and "
            "seasonal events before taking action."
        )

    if not output:

        output.append(
            "Review revenue and expenses monthly "
            "and check whether margins are improving."
        )

    return output


# COMPLETE ANALYSIS PIPELINE

def analyze(data, months=6):

    if not 1 <= months <= 12:
        raise ValueError(
            "Choose a forecast period of 1–12 months."
        )

    data = validate(data)

    monthly = (
        data.groupby("date")[
            ["revenue", "expenses"]
        ]
        .sum()
        .sort_index()
    )

    anomalies = detect_anomalies(monthly)

    return {
        "history": [
            {
                "date": date.strftime("%Y-%m-%d"),
                "revenue": round(
                    float(row.revenue), 2
                ),
                "expenses": round(
                    float(row.expenses), 2
                ),
            }
            for date, row in monthly.iterrows()
        ],

        "forecast": forecast(
            monthly,
            months,
        ),

        "anomalies": anomalies,

        "recommendations": recommendations(
            data,
            monthly,
            anomalies,
        ),
    }