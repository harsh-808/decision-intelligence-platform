
import math

import numpy as np
import pandas as pd


def to_json_safe(value):
    """Convert Pandas and NumPy values into JSON-compatible values."""

    if value is None or value is pd.NA or value is pd.NaT:
        return None

    if isinstance(value, dict):
        return {
            str(key): to_json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [to_json_safe(item) for item in value]

    if isinstance(value, np.generic):
        value = value.item()

    if isinstance(value, float):
        return value if math.isfinite(value) else None

    if isinstance(value, (pd.Timestamp, pd.Timedelta)):
        return value.isoformat()

    if isinstance(value, (str, int, bool)):
        return value

    if isinstance(value, np.ndarray):
        return to_json_safe(value.tolist())

    return str(value)


def handle_missing_values(
    df: pd.DataFrame,
    strategy: str = "median"
) -> pd.DataFrame:
    """
    Handle missing values using a selected strategy.
    """

    if strategy not in {"median", "mean"}:
        raise ValueError(
            "Strategy must be either 'median' or 'mean'."
        )

    cleaned_df = df.copy()

    for column in cleaned_df.columns:

        if cleaned_df[column].isnull().sum() > 0:

            if pd.api.types.is_numeric_dtype(cleaned_df[column]):

                if strategy == "median":
                    fill_value = cleaned_df[column].median()

                else:
                    fill_value = cleaned_df[column].mean()

            else:
                modes = cleaned_df[column].mode()

                if modes.empty:
                    continue

                fill_value = modes.iloc[0]

            cleaned_df[column] = cleaned_df[column].fillna(fill_value)

    return cleaned_df


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove duplicate rows from a dataset.
    """

    cleaned_df = df.copy()

    cleaned_df = cleaned_df.drop_duplicates()

    return cleaned_df


def clean_dataset(
    df: pd.DataFrame,
    strategy: str = "median"
) -> tuple:
    """
    Clean a dataset and generate a detailed cleaning report.
    """

    original_rows = len(df)

    # Standardize column names.
    cleaned_df = standardize_column_names(df)

    # Count missing values before cleaning.
    missing_before = int(cleaned_df.isnull().sum().sum())

    # Handle missing values.
    cleaned_df = handle_missing_values(cleaned_df, strategy)

    # Count missing values after cleaning.
    missing_after = int(cleaned_df.isnull().sum().sum())

    # Count duplicate rows before removing them.
    duplicates_removed = int(cleaned_df.duplicated().sum())

    # Remove duplicates.
    cleaned_df = remove_duplicates(cleaned_df)

    # Detect potential outliers.
    outlier_report = detect_outliers(cleaned_df)

    cleaned_rows = len(cleaned_df)

    report = {
        "original_rows": original_rows,
        "cleaned_rows": cleaned_rows,
        "rows_removed": original_rows - cleaned_rows,
        "missing_values_before": missing_before,
        "missing_values_after": missing_after,
        "missing_values_handled": missing_before - missing_after,
        "duplicates_removed": duplicates_removed,
        "outlier_report": outlier_report
    }

    return cleaned_df, to_json_safe(report)


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize column names.
    """

    cleaned_df = df.copy()

    cleaned_df.columns = (
        cleaned_df.columns
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    return cleaned_df


def detect_outliers(df: pd.DataFrame) -> dict:
    """
    Detect potential outliers in meaningful numerical columns using IQR.
    """

    outlier_report = {}

    numerical_columns = df.select_dtypes(include="number").columns

    for column in numerical_columns:

        # Skip identifier and target/label columns.
        column_name = column.lower()

        if (
            column_name in {"id", "target", "target_column", "label", "class"}
            or column_name.endswith(("_id", "_target", "_label"))
        ):
            continue

        # Skip binary numerical columns such as 0 and 1.
        if df[column].nunique(dropna=True) <= 2:
            continue

        q1 = df[column].quantile(0.25)
        q3 = df[column].quantile(0.75)

        iqr = q3 - q1

        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)

        outliers = df[
            (df[column] < lower_bound) |
            (df[column] > upper_bound)
        ][column]

        outlier_report[column] = {
            "outlier_count": int(len(outliers)),
            "outlier_values": outliers.tolist(),
            "lower_bound": float(lower_bound),
            "upper_bound": float(upper_bound)
        }

    return to_json_safe(outlier_report)
