# Why: Path builds the CSV file path cleanly on Windows
from pathlib import Path

# Why: pandas reads the CSV into a table (DataFrame) so we can check rows and duplicates
import pandas as pd

# Point to Employee.csv inside the project's data folder
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "Employee.csv"

# Check 1 (Completeness): makes sure Employee.csv is not empty
def test_target_not_empty() -> None:
    # Load the CSV file
    df = pd.read_csv(DATA_PATH)
    # Fail if there are 0 rows
    assert len(df) > 0, "Employee.csv is empty. Please verify the ETL load."

    # Why: Duplicate check — detects non-idempotent loads or repeated rows in the target dataset
def test_no_duplicate_rows() -> None:
    # Load Employee.csv into a DataFrame
    df = pd.read_csv(DATA_PATH)
    # Count exact duplicate rows across all columns
    dup_count = int(df.duplicated().sum())
    # Fail with the exact duplicate count if duplicate rows exist
    assert dup_count == 0, f"Duplicate rows found ({dup_count}). Please verify target load."

    # Test GitHub webhook trigger for Jenkins
    # Test automatic build via GitHub webhook