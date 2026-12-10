
import pandas as pd
from pathlib import Path


file_path = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "sales.csv"
)

df = pd.read_csv(file_path)

df.columns = df.columns.str.strip().str.lower()

print("Bizavaliq - Pandas Analytics")
print("=" * 40)

print(df)

print("\nFirst three records:")
print(df.head(3))

print("\nDataset dimensions:")
print(df.shape)

print("\nColumn names:")
print(df.columns.tolist())

print("\nData types:")
print(df.dtypes)

print("\nMissing values:")
print(df.isna().sum())

print("\nDuplicate records:")
print(df.duplicated().sum())


# Create Excel input file

input_excel_path = file_path.parent / "sales_input.xlsx"

df[["name", "revenue", "expenses"]].to_excel(
    input_excel_path,
    index=False,
    engine="openpyxl"
)

print("\nExcel input file created successfully!")
print(input_excel_path)


# Calculate business profit

df["profit"] = df["revenue"] - df["expenses"]

print("\nProduct Profit Analysis:")
print(df)

print("\nTotal Revenue:")
print(df["revenue"].sum())

print("\nTotal Expenses:")
print(df["expenses"].sum())

print("\nTotal Profit:")
print(df["profit"].sum())

print("\nLoss-Making Products:")
print(df[df["profit"] < 0])


# Create Excel report

excel_path = file_path.parent / "sales_report.xlsx"

df.to_excel(
    excel_path,
    index=False,
    engine="openpyxl"
)

print("\nExcel report created successfully!")
print(excel_path)


# Read the generated Excel report

excel_df = pd.read_excel(
    excel_path,
    engine="openpyxl"
)

print("\nData imported from Excel:")
print(excel_df)
