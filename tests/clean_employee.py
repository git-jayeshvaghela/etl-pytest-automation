# Why: Path builds file paths cleanly on Windows across local and Jenkins runs
from pathlib import Path

# Why: pandas loads, cleans, deduplicates, and writes Employee.csv
import pandas as pd

# Why: Point to the raw input CSV and the separate cleaned output CSV inside data/
RAW_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "Employee.csv"
CLEANED_DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "cleaned_Employee.csv"

# Why: Trims whitespace from text columns, standardizes empty/null markers, and drops exact duplicates
def clean_employee_df(df: pd.DataFrame) -> pd.DataFrame:
    # Work on a copy so caller DataFrames are not mutated unexpectedly
    cleaned = df.copy()

    # Trim leading/trailing spaces on text columns and normalize blank/null strings
    text_cols = cleaned.select_dtypes(include=["object", "string"]).columns
    for col in text_cols:
        cleaned[col] = cleaned[col].apply(
            lambda val: val.strip() if isinstance(val, str) else val
        )
        cleaned[col] = cleaned[col].replace(
            {"": pd.NA, "NA": pd.NA, "N/A": pd.NA, "null": pd.NA, "None": pd.NA}
        )

    # Remove exact duplicate rows while keeping the first occurrence
    cleaned = cleaned.drop_duplicates().reset_index(drop=True)
    return cleaned

# Why: Reads raw Employee.csv, cleans it, and saves the cleaned output without touching the raw file
def clean_employee_file(
    input_path: Path = RAW_DATA_PATH,
    output_path: Path = CLEANED_DATA_PATH,
) -> dict[str, int]:
    raw_df = pd.read_csv(input_path)
    cleaned_df = clean_employee_df(raw_df)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cleaned_df.to_csv(output_path, index=False)

    return {
        "raw_rows": len(raw_df),
        "cleaned_rows": len(cleaned_df),
        "removed_rows": len(raw_df) - len(cleaned_df),
    }


if __name__ == "__main__":
    summary = clean_employee_file()
    print("Cleaning summary:", summary)