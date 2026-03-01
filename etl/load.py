import pandas as pd
from sqlalchemy import create_engine
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
engine = create_engine(DATABASE_URL)


def load_dim_supplier(df):
    dim_supplier = df[[
        "supplier_id",
        "supplier_name",
        "business_id",
        "supplier_group_id",
        "supplier_group_name"
    ]].drop_duplicates()

    dim_supplier.to_sql("dim_supplier", engine, if_exists="append", index=False)


def load_dim_account(df):
    dim_account = df[[
        "ledger_account_id",
        "ledger_account_name",
        "account_group_8",
        "account_group_8_name",
        "account_group_9",
        "account_group_9_name"
    ]].drop_duplicates()

    dim_account.to_sql("dim_account", engine, if_exists="append", index=False)


def load_dim_department(df):
    dim_department = df[["department"]].drop_duplicates()
    dim_department.to_sql("dim_department", engine, if_exists="append", index=False)


def load_dim_date(df):
    dim_date = df[["date", "year", "month"]].drop_duplicates()
    dim_date["date"] = pd.to_datetime(dim_date["date"]).dt.date
    dim_date.to_sql("dim_date", engine, if_exists="append", index=False)

    
def load_fact_procurement(df):
    fact = df[[
        "date",
        "supplier_id",
        "ledger_account_id",
        "department",
        "amount"
    ]].copy()

    # Ensure date is date type (no timestamp)
    fact["date"] = pd.to_datetime(fact["date"]).dt.date

    fact.to_sql(
        "fact_procurement",
        engine,
        if_exists="append",
        index=False,
        chunksize=50000
    )