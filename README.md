# Municipal Procurement Data Warehouse

I built this project to explore how the City of Helsinki spends public money and to practice building a production-style data warehouse from messy open data.

The dataset covers municipal procurement transactions from 2017 to 2025. It contains over 1.1 million records and spans billions of euros in public spending.

The goal was simple: take raw CSV files and turn them into something structured, queryable, and useful for analysis.

---

## Dataset

Source: [City of Helsinki open procurement data](https://avoindata.suomi.fi/data/en_GB/dataset/helsingin-kaupungin-ostot)  
Period: 2017–2025  
Records: ~1.1M rows  

The raw files were semicolon-separated CSVs with Finnish column names, decimal commas, and period fields in `YYYYMM` format.

---

## Data Processing

All preprocessing was done in Python using pandas.

Key steps:

- Standardized Finnish column names to English
- Converted decimal commas to dots for numeric parsing
- Parsed `YYYYMM` into a proper `date`, `year`, and `month`
- Cleaned missing and malformed values
- Prepared dimension-ready dataframes

The goal was to treat this like a real ingestion pipeline rather than a quick notebook cleanup.

---

## Data Warehouse Design

I implemented a classic star schema in PostgreSQL.

### Fact Table

- `fact_procurement`

### Dimension Tables

- `dim_supplier`
- `dim_account`
- `dim_department`
- `dim_date`

Design choices:

- Foreign key constraints enforced
- Indexes on `date`, `supplier_id`, `ledger_account_id`, and `department`

Fact data was inserted in chunks of 50k rows to avoid memory spikes and locking issues.

---

## Project Structure

```
municipal-procurement-warehouse/
│
├── data/
│   └── raw/
│
├── etl/
│   ├── load.py
│   └── run.py
│
├── reports/
│   ├── plots.py
│   └── images/
│       ├── yearly_spend.png
│       ├── top_suppliers.png
│       └── department_spend.png
│
├── sql/
│   └── schema.sql
│
├── .env
└── README.md
```

Transformation logic, schema creation, and loading scripts are separated to keep responsibilities clear and make the pipeline reproducible.

---

## Findings

After loading and indexing the warehouse, I ran analytical queries and generated a few simple visualizations.

**Total spending (2017–2025):**  
≈ €37.3B

**Yearly trend:**

- Spending increases steadily from 2017 to 2024
- 2025 appears lower due to partial-year data

<div align="center">
  <img src="reports/images/yearly_spend.png" width="600" alt="Yearly Procurement Spending (2017–2025)"/>
</div>


**Top suppliers include:**

- HUS-yhtymä (healthcare)
- Kaupunkiympäristö/Talpa laskutus (urban environment)
- Stara liikelaitos/Talpa laskutus (city construction)
- Helsingin seudun liikenne (public transport)
- HUS YHTYMÄHALLINTO/KONSERNIHALLINATO (healthcare administration)

These are largely infrastructure, healthcare, and public utility actors, which aligns with municipal spending priorities.

<div align="center">
  <img src="reports/images/top_suppliers.png" width="600" alt="Top 10 Suppliers by Total Spend"/>
</div>

**Spend by department:**

Spending is concentrated in a few major departments, especially social, health, and urban environment related divisions. The top two departments account for 70%+ of total spend across the dataset.

Department names in this chart are shown in English for readability, using official English titles where available from the City of Helsinki.

<div align="center">
  <img src="reports/images/department_spend.png" width="600" alt="Helsinki Municipal Spending by Department"/>
</div>

The warehouse makes it easy to answer questions like:

- Which suppliers receive the most funding?
- How does spending vary by department?
- How does spending evolve year-over-year?
- Which ledger accounts dominate expenditure?

---

## Challenges

1. **Data formatting issues**  
   Decimal commas and semicolon delimiters required explicit cleaning. A direct load into PostgreSQL would have failed.

2. **Period parsing**  
   `YYYYMM` needed conversion into proper date dimensions to enable time-based analysis.

3. **Deduplication**  
   Suppliers and accounts required careful distinct extraction before inserting into dimensions.

4. **Encoding Problems**  
   Finnish characters (ä, ö, å) required proper encoding handling to avoid corrupted text during export and visualization.
   Some supplier and department names remain inconsistent due to source formatting.

