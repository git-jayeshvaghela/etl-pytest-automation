# Why: Path resolves data/cleaned_Employee.csv consistently locally and in Jenkins
import os
from pathlib import Path

# Why: pandas reads cleaned_Employee.csv and pyodbc writes to SQL Server Express
import pandas as pd
import pyodbc

CLEANED_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "cleaned_Employee.csv"


def get_connection() -> pyodbc.Connection:
    server = os.getenv("SQLSERVER_SERVER", r".\SQLEXPRESS")
    database = os.getenv("SQLSERVER_DB", "EtlPractice")
    driver = os.getenv("SQLSERVER_DRIVER", "ODBC Driver 18 for SQL Server")
    conn_str = (
        f"DRIVER={{{driver}}};"
        f"SERVER={server};"
        f"DATABASE={database};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )
    return pyodbc.connect(conn_str)


def load_cleaned_employee() -> int:
    df = pd.read_csv(CLEANED_DATA_PATH)
    rows = [
        (
            str(r.Education),
            int(r.JoiningYear),
            str(r.City),
            int(r.PaymentTier),
            int(r.Age),
            str(r.Gender),
            str(r.EverBenched),
            int(r.ExperienceInCurrentDomain),
            int(r.LeaveOrNot),
        )
        for r in df.itertuples(index=False)
    ]

    insert_sql = """
        INSERT INTO dbo.CleanedEmployee (
            Education, JoiningYear, City, PaymentTier, Age,
            Gender, EverBenched, ExperienceInCurrentDomain, LeaveOrNot
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.fast_executemany = True
        # Why: Truncate before load so reruns remain idempotent instead of duplicating rows
        cursor.execute("TRUNCATE TABLE dbo.CleanedEmployee;")
        cursor.executemany(insert_sql, rows)
        conn.commit()

    return len(rows)


if __name__ == "__main__":
    loaded = load_cleaned_employee()
    print(f"Loaded {loaded} rows into EtlPractice.dbo.CleanedEmployee")