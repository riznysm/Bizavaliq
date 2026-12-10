
from decimal import Decimal, InvalidOperation
from pathlib import Path
from xml.etree.ElementTree import ParseError
from zipfile import ZipFile

import pandas as pd
from defusedxml.common import DefusedXmlException


MAX_PRODUCT_ROWS = 20_000
MAX_WORKBOOK_EXPANDED_BYTES = 32 * 1024 * 1024


def read_dataset(file_path):

    extension = file_path.suffix.lower()

    if extension == ".csv":
        return pd.read_csv(
            file_path,
            header=None,
            dtype=str,
            keep_default_na=False,
            encoding="utf-8-sig",
            skip_blank_lines=False,
            nrows=MAX_PRODUCT_ROWS + 2
        )

    elif extension == ".xlsx":
        with ZipFile(file_path) as workbook:
            if sum(entry.file_size for entry in workbook.infolist()) > MAX_WORKBOOK_EXPANDED_BYTES:
                raise ValueError("Workbook expands beyond 32 MiB. Split it into smaller files.")
        try:
            return pd.read_excel(
                file_path,
                header=None,
                dtype=str,
                keep_default_na=False,
                engine="openpyxl",
                nrows=MAX_PRODUCT_ROWS + 2,
            )
        except (DefusedXmlException, KeyError, ParseError) as error:
            raise ValueError("Unable to read the workbook.") from error

    else:
        raise ValueError("Only CSV and XLSX files are supported.")


def load_products(file_path=None):

    if file_path is None:
        file_path = (
            Path(__file__).resolve().parent.parent
            / "data"
            / "sales.csv"
        )

    file_path = Path(file_path)

    df = read_dataset(file_path)

    if len(df) > MAX_PRODUCT_ROWS + 1:
        raise ValueError("Split datasets into files of at most 20,000 rows.")

    if df.empty:
        raise ValueError("The dataset is empty.")

    df = df.fillna("")

    expected_columns = ["name", "revenue", "expenses"]

    columns = [
        str(value).strip().lower()
        for value in df.iloc[0]
    ]

    if len(columns) != 3 or set(columns) != set(expected_columns):
        raise ValueError(
            f"Expected columns: {expected_columns}."
        )

    products = []
    seen_names = set()

    for row_number, values in enumerate(
        df.iloc[1:].itertuples(index=False, name=None),
        start=2
    ):

        row = {
            column: str(value).strip()
            for column, value in zip(columns, values)
        }

        if not any(row.values()):
            continue

        try:
            name = row["name"]

            if not name:
                raise ValueError("Product name is required.")

            if not row["revenue"] or not row["expenses"]:
                raise ValueError("Revenue and expenses are required.")

            revenue = Decimal(row["revenue"])
            expenses = Decimal(row["expenses"])

            if not revenue.is_finite() or not expenses.is_finite():
                raise ValueError("Amounts must be finite.")

            if revenue < 0 or expenses < 0:
                raise ValueError("Amounts cannot be negative.")

            if name.casefold() in seen_names:
                raise ValueError("Duplicate product name.")

            seen_names.add(name.casefold())

            products.append({
                "name": name,
                "revenue": revenue,
                "expenses": expenses
            })

        except InvalidOperation as error:
            raise ValueError(
                f"Invalid number at record {row_number}."
            ) from error

        except ValueError as error:
            raise ValueError(
                f"Invalid data at record {row_number}: {error}"
            ) from error

    if not products:
        raise ValueError("No valid product records found.")

    return products
