# Why: Path builds the CSV file path cleanly on Windows
from pathlib import Path

# Why: pandas reads the CSV into a table (DataFrame) so we can check rows and duplicates
import pandas as pd

# Point to Employee.csv inside the project's data folder
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "Employee.csv"

# Why: File existence and non-zero size check — catches missing or truncated 0-byte files before reading rows
def test_raw_file_exists_and_not_empty() -> None:
    # Check that Employee.csv exists on disk
    assert DATA_PATH.exists(), f"Employee.csv not found at {DATA_PATH}. Please verify the source file."
    # Check that the path points to a file and is not empty (0 bytes)
    assert DATA_PATH.is_file() and DATA_PATH.stat().st_size > 0, (
        f"Employee.csv is empty (0 bytes) at {DATA_PATH}. Please verify the source file."
    )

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

    # Why: Defines mandatory columns expected in Employee.csv so missing or renamed headers fail early
REQUIRED_COLUMNS = [
    "Education",
    "JoiningYear",
    "City",
    "PaymentTier",
    "Age",
    "Gender",
    "EverBenched",
    "ExperienceInCurrentDomain",
    "LeaveOrNot",
]


# Why: Schema check — verifies all required columns exist in Employee.csv before downstream validation or cleaning
def test_required_columns_present() -> None:
    # Load Employee.csv into a DataFrame
    df = pd.read_csv(DATA_PATH)
    # Collect any required columns missing from the CSV header
    missing_cols = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    # Fail with exact missing column names if any are absent
    assert not missing_cols, f"Missing required columns in Employee.csv: {missing_cols}"

    # Why: Completeness check — flags any required column that is completely null in the raw file
def test_raw_required_columns_not_all_null() -> None:
    df = pd.read_csv(DATA_PATH)
    for col in REQUIRED_COLUMNS:
        if col in df.columns:
            assert not df[col].isna().all(), f"Column '{col}' is 100% null in Employee.csv."


# Why: Format check — verifies numeric columns load as integer types without unparsed text noise
def test_raw_numeric_columns_format() -> None:
    df = pd.read_csv(DATA_PATH)
    numeric_cols = ["JoiningYear", "PaymentTier", "Age", "ExperienceInCurrentDomain", "LeaveOrNot"]
    for col in numeric_cols:
        if col in df.columns:
            assert pd.api.types.is_integer_dtype(df[col]), (
                f"Format mismatch in '{col}': expected integer dtype, got {df[col].dtype}."
            )


# Why: Format check — detects leading or trailing whitespace in text columns before cleaning
def test_raw_no_leading_or_trailing_whitespace() -> None:
    df = pd.read_csv(DATA_PATH)
    text_cols = df.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        dirty_rows = df[col].dropna().apply(lambda val: isinstance(val, str) and val != val.strip())
        dirty_count = int(dirty_rows.sum())
        assert dirty_count == 0, f"Found {dirty_count} rows with leading/trailing whitespace in '{col}'."

        # Why: Range check — catches impossible age values that pass basic integer dtype validation
def test_valid_age_range() -> None:
    df = pd.read_csv(DATA_PATH)
    if "Age" in df.columns:
        invalid_ages = df[(df["Age"] < 18) | (df["Age"] > 100)]
        assert len(invalid_ages) == 0, (
            f"Found {len(invalid_ages)} rows with out-of-range Age values."
        )