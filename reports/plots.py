import os
import pandas as pd
import psycopg2
import matplotlib.pyplot as plt


# ---------- Config ----------
IMAGES_DIR = os.path.join("images")
os.makedirs(IMAGES_DIR, exist_ok=True)

DB_CONFIG = {
    "dbname": os.getenv("PGDATABASE", "municipal_warehouse"),
    "user": os.getenv("PGUSER", "postgres"),
    "password": os.getenv("PGPASSWORD", "1234"),
    "host": os.getenv("PGHOST", "localhost"),
    "port": os.getenv("PGPORT", "5432"),
}


# ---------- Query ----------
YEARLY_QUERY = """
SELECT dd.year,
       SUM(f.amount) AS total_spend
FROM fact_procurement f
JOIN dim_date dd
  ON f.date = dd.date
GROUP BY dd.year
ORDER BY dd.year;
"""

TOP_SUPPLIERS_QUERY = """
SELECT s.supplier_name,
       SUM(f.amount) AS total_spend
FROM fact_procurement f
JOIN dim_supplier s
  ON f.supplier_id = s.supplier_id
GROUP BY s.supplier_name
ORDER BY total_spend DESC
LIMIT 10;
""" 


DEPARTMENT_QUERY = """
SELECT f.department,
       SUM(f.amount) AS total_spend
FROM fact_procurement f
WHERE f.department <> '0'
GROUP BY f.department
ORDER BY total_spend DESC
LIMIT 10;
"""


def get_connection():
    return psycopg2.connect(**DB_CONFIG,  options="-c client_encoding=UTF8")

# Yearly procurement spending plot
def plot_yearly(conn):
    df = pd.read_sql(YEARLY_QUERY, conn)
    
    # Convert to billions
    df["spend_b"] = df["total_spend"] / 1_000_000_000

    # Plot
    plt.figure(figsize=(10, 6))
    plt.plot(df["year"], df["spend_b"], marker="o")

    value_2025 = df[df["year"] == 2025]["spend_b"].values[0]
    plt.annotate(
    "Partial Year",
    (2025, value_2025),
    textcoords="offset points",
    xytext=(5, -10),
    fontsize=8,
    alpha=0.5)
    
    plt.title("Helsinki Municipal Procurement Spending (2017–2025)", fontsize=13, pad=15)
    plt.xlabel("Year")
    plt.ylabel("Total Spend (€ Billions)")

    plt.xticks(df["year"])
    plt.grid(alpha=0.2)
    plt.tight_layout()

    output_path = os.path.join(IMAGES_DIR, "yearly_spend.png")
    plt.savefig(output_path, dpi=300)
    plt.close()


# Top suppliers plot
def plot_top_suppliers(conn):
    df = pd.read_sql(TOP_SUPPLIERS_QUERY, conn)

    df = df.sort_values("total_spend")
    df["spend_b"] = df["total_spend"] / 1_000_000_000

    plt.figure(figsize=(10, 6))
    plt.barh(df["supplier_name"], df["spend_b"])

    plt.title("Top 10 Suppliers by Spend (2017–2025)", fontsize=13, loc="left")
    plt.xlabel("Total Spend (€ Billions)")
    plt.grid(alpha=0.2)
    plt.tight_layout()

    output_path = os.path.join(IMAGES_DIR, "top_suppliers.png")
    plt.savefig(output_path, dpi=300)
    plt.close()


# Top Departments plot
def plot_departments(conn):
    df = pd.read_sql(DEPARTMENT_QUERY, conn)

    # Remove numeric prefix (e.g., "3900 ")
    df["department"] = df["department"].str.replace(r"^\d+\s+", "", regex=True)

    # Official English mapping
    department_map = {
        "Sosiaali,- terveys- ja pelastustoimi":
            "Social Services, Health Care and Rescue Services Division",
        "Kaupunkiympäristö":
            "Urban Environment Division",
        "Kasvatus ja koulutus":
            "Education Division",
        "Yleishallinto":
            "General Administration",
        "Stara -liikelaitos":
            "Stara – Helsinki City Construction Services",
        "Kulttuuri ja vapaa-aika":
            "Culture and Leisure Division",
        "Kaupunginkanslia":
            "City Executive Office",
        "Palvelukeskus -liikelaitos":
            "Service Centre Helsinki",
        "Helsinki yhteinen":
            "Helsinki Joint Services",
        "Pelastustuslaitos":
            "Rescue Department",
    }

    df["department"] = df["department"].replace(department_map)

    df = df.sort_values("total_spend")
    df["spend_b"] = df["total_spend"] / 1_000_000_000

    plt.figure(figsize=(10, 6))
    plt.barh(df["department"], df["spend_b"])

    plt.title("Helsinki Municipal Spending by Department (2017–2025)", fontsize=13, loc="left")
    plt.xlabel("Total Spend (€ Billions)")
    plt.grid(axis="x", alpha=0.2)
    plt.tight_layout()

    output_path = os.path.join(IMAGES_DIR, "department_spend.png")
    plt.savefig(output_path, dpi=300)
    plt.close()


def main():
    conn = get_connection()

    plot_yearly(conn)
    plot_top_suppliers(conn)
    plot_departments(conn)

    conn.close()
    print("Plots generated successfully.")


if __name__ == "__main__":
    main()