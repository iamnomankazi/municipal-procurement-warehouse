CREATE TABLE dim_supplier (
    supplier_id TEXT PRIMARY KEY,
    supplier_name TEXT,
    business_id TEXT,
    supplier_group_id TEXT,
    supplier_group_name TEXT
);

CREATE TABLE dim_account (
    ledger_account_id TEXT PRIMARY KEY,
    ledger_account_name TEXT,
    account_group_8 TEXT,
    account_group_8_name TEXT,
    account_group_9 TEXT,
    account_group_9_name TEXT
);

CREATE TABLE dim_department (
    department TEXT PRIMARY KEY
);

CREATE TABLE dim_date (
    date DATE PRIMARY KEY,
    year INT,
    month INT
);

CREATE TABLE fact_procurement (
    id SERIAL PRIMARY KEY,
    date DATE REFERENCES dim_date(date),
    supplier_id TEXT REFERENCES dim_supplier(supplier_id),
    ledger_account_id TEXT REFERENCES dim_account(ledger_account_id),
    department TEXT REFERENCES dim_department(department),
    amount NUMERIC
);