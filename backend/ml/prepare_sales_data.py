from pathlib import Path
import random

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_PATH = (
    PROJECT_ROOT
    / "data"
    / "ml"
    / "historical_sales.csv"
)

PRODUCTS = {
    "Laptop": 150000,
    "Smartphone": 120000,
    "Accessories": 45000,
}


def generate_historical_data() -> pd.DataFrame:
    rng = random.Random(42)

    dates = pd.date_range(
        start="2023-01-01",
        periods=36,
        freq="MS",
    )

    records = []

    for month_index, date in enumerate(dates):

        growth = 1 + (month_index * 0.015)

        seasonality = (
            1.15 if date.month in (11, 12)
            else 1.0
        )

        for name, base_revenue in PRODUCTS.items():

            noise = rng.uniform(0.90, 1.10)

            revenue = round(
                base_revenue
                * growth
                * seasonality
                * noise,
                2,
            )

            expenses = round(
                revenue * rng.uniform(0.60, 0.80),
                2,
            )

            records.append({
                "date": date.strftime("%Y-%m-%d"),
                "name": name,
                "revenue": revenue,
                "expenses": expenses,
            })

    return pd.DataFrame(records)


def validate_dataset(
    dataset: pd.DataFrame,
) -> pd.DataFrame:

    required_columns = [
        "date",
        "name",
        "revenue",
        "expenses",
    ]

    missing_columns = [
        column
        for column in required_columns
        if column not in dataset.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    if dataset.empty:
        raise ValueError("Dataset is empty.")

    dataset = dataset.copy()

    dataset["date"] = pd.to_datetime(
        dataset["date"],
        format="%Y-%m-%d",
        errors="raise",
    )

    if dataset["date"].isna().any():
        raise ValueError("Missing date values found.")

    if dataset["date"].dt.day.ne(1).any():
        raise ValueError(
            "Dates must represent the first day "
            "of each month."
        )

    dataset["name"] = (
        dataset["name"]
        .astype("string")
        .str.strip()
    )

    if (
        dataset["name"].isna().any()
        or dataset["name"].eq("").any()
    ):
        raise ValueError("Missing product names.")

    for column in ["revenue", "expenses"]:

        dataset[column] = pd.to_numeric(
            dataset[column],
            errors="raise",
        )

        if not np.isfinite(dataset[column]).all():
            raise ValueError(
                f"Invalid values in {column}."
            )

        if (dataset[column] < 0).any():
            raise ValueError(
                f"Negative values in {column}."
            )

    if dataset.duplicated(
        subset=["date", "name"]
    ).any():
        raise ValueError(
            "Duplicate monthly product records."
        )

    months = pd.DatetimeIndex(
        dataset["date"].unique()
    ).sort_values()

    expected_months = pd.date_range(
        start=months.min(),
        end=months.max(),
        freq="MS",
    )

    if not months.equals(expected_months):
        raise ValueError(
            "Missing months in historical data."
        )

    return dataset.sort_values(
        ["date", "name"]
    ).reset_index(drop=True)


def main() -> None:

    DATA_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    if DATA_PATH.exists():

        dataset = pd.read_csv(DATA_PATH)
        dataset = validate_dataset(dataset)

        print("Existing dataset validated.")

    else:

        dataset = generate_historical_data()
        dataset = validate_dataset(dataset)

        dataset.to_csv(
            DATA_PATH,
            index=False,
            date_format="%Y-%m-%d",
        )

        print("Historical dataset created.")

    print(f"File: {DATA_PATH}")
    print(f"Records: {len(dataset)}")
    print(f"Months: {dataset['date'].nunique()}")
    print(f"Products: {dataset['name'].nunique()}")
    print(f"Missing values: {dataset.isna().sum().sum()}")

    print("\nFirst five records:")
    print(dataset.head().to_string(index=False))

    print("\nDataset validation successful.")


if __name__ == "__main__":
    main()