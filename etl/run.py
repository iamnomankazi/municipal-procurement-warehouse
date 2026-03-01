import os
import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from load import load_dim_supplier, load_dim_account, load_dim_department, load_dim_date, load_fact_procurement

load_dotenv()

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

# Load CSV
file_path = "../data/raw/helsinki_procurement_2017_2025.csv"

df = pd.read_csv(file_path, encoding="utf-8")

# Rename columns
df.columns = [
    "year",
    "period",
    "department",
    "company",
    "supplier_group_id",
    "supplier_group_name",
    "business_id",
    "supplier_id",
    "supplier_name",
    "account_group_8",
    "account_group_8_name",
    "account_group_9",
    "account_group_9_name",
    "ledger_account_id",
    "ledger_account_name",
    "amount"
]


# Clean amount column
df["amount"] = (
    df["amount"]
    .astype(str)    # ensure it's string
    .str.replace(",", ".", regex=False)     # replace decimal comma
)

df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

print("\nAmount column type:", df["amount"].dtype)
print("\nAny null amounts:", df["amount"].isnull().sum())


# Convert period (YYYYMM) to proper date
df["period"] = df["period"].astype(str)

df["year"] = df["period"].str[:4].astype(int)
df["month"] = df["period"].str[4:6].astype(int)

df["date"] = pd.to_datetime(
    df["year"].astype(str) + "-" + df["month"].astype(str) + "-01"
)

""" print("\nSample dates:")
print(df[["period", "year", "month", "date"]].head())



print("Shape:", df.shape)
print("\nColumns:\n", df.columns.tolist())
print("\nSample rows:\n", df.head()) """

#uncomment to load dimensions first, then fact table
load_dim_supplier(df)
print("dim_supplier loaded")

load_dim_account(df)
print("dim_account loaded")

load_dim_department(df)
print("dim_department loaded")

load_dim_date(df)
print("dim_date loaded")

load_fact_procurement(df)
print("fact_procurement loaded")