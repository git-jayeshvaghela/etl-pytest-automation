# Why: Path builds file paths cleanly on Windows across local and Jenkins runs
from pathlib import Path

# Why: pandas reads raw and cleaned CSV files so we can assert post-cleaning state and counts
import pandas as pd

# Why: Point to raw Employee.csv and cleaned_Employee.csv inside data/
RAW_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "Employee.csv"
CLEANED_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "cleaned_Employee.csv"


# Why: Post-cleaning completeness check — verifies cleaned_Employee.csv exists, is non-empty, and has rows
def test_cleaned_file_exists_and_not_empty() -> None:
    assert CLEANED_DATA_PATH.exists(), f"Cleaned file not found at {CLEANED_DATA_PATH}."
    assert CLEANED_DATA_PATH.is_file() and CLEANED_DATA_PATH.stat().st_size > 0, (
        f"Cleaned file is empty (0 bytes) at {CLEANED_DATA_PATH}."
    )
    cleaned_df = pd.read_csv(CLEANED_DATA_PATH)
    assert len(cleaned_df) > 0, "Cleaned Employee dataset has 0 rows."


# Why: Post-cleaning duplicate check — verifies exact duplicate rows were removed during cleaning
def test_cleaned_no_duplicate_rows() -> None:
    cleaned_df = pd.read_csv(CLEANED_DATA_PATH)
    dup_count = int(cleaned_df.duplicated().sum())
    assert dup_count == 0, f"Expected 0 duplicate rows in cleaned_Employee.csv, found {dup_count}."


# Why: Post-cleaning reconciliation check — confirms cleaned row count equals raw rows minus removed duplicates
def test_cleaned_row_count_reconciled() -> None:
    raw_df = pd.read_csv(RAW_DATA_PATH)
    cleaned_df = pd.read_csv(CLEANED_DATA_PATH)
    removed_count = int(raw_df.duplicated().sum())
    expected_rows = len(raw_df) - removed_count
    assert len(cleaned_df) == expected_rows, (
        f"Row count mismatch: cleaned has {len(cleaned_df)} rows, expected {expected_rows} "
        f"(raw={len(raw_df)}, removed={removed_count})."
    )


# Why: Post-cleaning format check — ensures string columns have no leading or trailing spaces
def test_cleaned_no_leading_or_trailing_whitespace() -> None:
    cleaned_df = pd.read_csv(CLEANED_DATA_PATH)
    text_cols = cleaned_df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        dirty_count = int(
            cleaned_df[col]
            .dropna()
            .apply(lambda val: isinstance(val, str) and val != val.strip())
            .sum()
        )
        assert dirty_count == 0, (
            f"Found {dirty_count} rows with leading/trailing whitespace in cleaned column '{col}'."
        )