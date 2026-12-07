# Why: pandas reads cleaned_Employee.csv as the expected source baseline for reconciliation
import pandas as pd

# Why: Reuse existing SQL Server Express connection helper and cleaned CSV path
from tests.load_employee_ssms import CLEANED_DATA_PATH, get_connection

TARGET_TABLE = "dbo.CleanedEmployee"


def test_ssms_row_count_matches_cleaned_csv():
    expected_rows = len(pd.read_csv(CLEANED_DATA_PATH))

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(f"SELECT COUNT(*) FROM {TARGET_TABLE};")
        actual_rows = cursor.fetchone()[0]

    assert actual_rows == expected_rows, (
        f"Row count mismatch in {TARGET_TABLE}: expected {expected_rows}, got {actual_rows}"
    )


def test_ssms_no_duplicate_rows():
    duplicate_sql = f"""
        SELECT COUNT(*)
        FROM (
            SELECT
                Education, JoiningYear, City, PaymentTier, Age,
                Gender, EverBenched, ExperienceInCurrentDomain, LeaveOrNot,
                COUNT(*) AS cnt
            FROM {TARGET_TABLE}
            GROUP BY
                Education, JoiningYear, City, PaymentTier, Age,
                Gender, EverBenched, ExperienceInCurrentDomain, LeaveOrNot
            HAVING COUNT(*) > 1
        ) AS dupes;
    """

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(duplicate_sql)
        duplicate_groups = cursor.fetchone()[0]

    assert duplicate_groups == 0, f"Found {duplicate_groups} duplicate row groups in {TARGET_TABLE}"


def test_ssms_no_null_values():
    null_check_sql = f"""
        SELECT COUNT(*)
        FROM {TARGET_TABLE}
        WHERE Education IS NULL
           OR JoiningYear IS NULL
           OR City IS NULL
           OR PaymentTier IS NULL
           OR Age IS NULL
           OR Gender IS NULL
           OR EverBenched IS NULL
           OR ExperienceInCurrentDomain IS NULL
           OR LeaveOrNot IS NULL;
    """

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(null_check_sql)
        null_rows = cursor.fetchone()[0]

    assert null_rows == 0, f"Found {null_rows} rows with NULL values in {TARGET_TABLE}"


def test_ssms_valid_domain_values():
    invalid_sql = f"""
        SELECT COUNT(*)
        FROM {TARGET_TABLE}
        WHERE LeaveOrNot NOT IN (0, 1)
           OR PaymentTier <= 0
           OR Age <= 0
           OR ExperienceInCurrentDomain < 0;
    """

    with get_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(invalid_sql)
        invalid_rows = cursor.fetchone()[0]

    assert invalid_rows == 0, f"Found {invalid_rows} rows with out-of-range values in {TARGET_TABLE}"