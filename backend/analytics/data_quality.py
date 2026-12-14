
import pandas as pd


def assess_missing_values(df: pd.DataFrame) -> dict:
    """Measure missing values across the dataset."""

    total_cells = df.size
    missing_values = int(df.isnull().sum().sum())

    missing_percentage = (
        (missing_values / total_cells) * 100
        if total_cells > 0 else 0
    )

    column_report = {}

    for index, column in enumerate(df.columns):
        missing_count = int(df.iloc[:, index].isnull().sum())

        column_report[str(column)] = {
            "missing_count": missing_count,
            "missing_percentage": round(
                (missing_count / len(df)) * 100, 2
            ) if len(df) > 0 else 0
        }

    return {
        "total_missing_values": missing_values,
        "missing_value_percentage": round(missing_percentage, 2),
        "columns": column_report
    }


def assess_duplicates(df: pd.DataFrame) -> dict:
    """Identify completely duplicated rows."""

    duplicate_count = int(df.duplicated().sum())

    duplicate_percentage = (
        (duplicate_count / len(df)) * 100
        if len(df) > 0 else 0
    )

    return {
        "duplicate_rows": duplicate_count,
        "duplicate_percentage": round(duplicate_percentage, 2)
    }


def assess_column_names(df: pd.DataFrame) -> dict:
    """Check column names for actual naming problems."""

    columns = [str(column) for column in df.columns]

    normalized_names = [
        name.strip().casefold() for name in columns
    ]

    duplicate_names = {
        name for name in normalized_names
        if normalized_names.count(name) > 1
    }

    issues = []

    for index, name in enumerate(columns):
        problems = []

        if not name.strip():
            problems.append("Empty column name")

        if name != name.strip():
            problems.append("Leading or trailing whitespace")

        if normalized_names[index] in duplicate_names:
            problems.append("Duplicate or conflicting column name")

        if problems:
            issues.append({
                "column": name,
                "position": index,
                "problems": problems
            })

    return {
        "total_columns": len(columns),
        "columns_with_issues": len(issues),
        "issues": issues
    }


def assess_data_types(df: pd.DataFrame) -> dict:
    """Identify columns containing mixed Python data types."""

    column_report = []
    inconsistent_columns = 0

    for index, column in enumerate(df.columns):
        series = df.iloc[:, index]

        detected_types = sorted({
            type(value).__name__
            for value in series.dropna()
        })

        has_mixed_types = (
            series.dtype == "object"
            and len(detected_types) > 1
        )

        if has_mixed_types:
            inconsistent_columns += 1

        column_report.append({
            "column": str(column),
            "data_type": str(series.dtype),
            "detected_types": detected_types,
            "has_mixed_types": has_mixed_types
        })

    return {
        "inconsistent_columns": inconsistent_columns,
        "columns": column_report
    }


def calculate_quality_score(
    missing_report: dict,
    duplicate_report: dict,
    column_report: dict,
    datatype_report: dict
) -> dict:
    """Calculate a general, explainable data quality score."""

    missing_score = max(
        0, 100 - missing_report["missing_value_percentage"]
    )

    duplicate_score = max(
        0, 100 - duplicate_report["duplicate_percentage"]
    )

    total_columns = column_report["total_columns"]

    column_score = (
        100 * (
            1 - column_report["columns_with_issues"] / total_columns
        )
        if total_columns > 0 else 0
    )

    datatype_score = (
        100 * (
            1 - datatype_report["inconsistent_columns"] / total_columns
        )
        if total_columns > 0 else 0
    )

    overall_score = (
        missing_score
        + duplicate_score
        + column_score
        + datatype_score
    ) / 4

    return {
        "overall_score": round(overall_score, 2),
        "category_scores": {
            "missing_values": round(missing_score, 2),
            "duplicates": round(duplicate_score, 2),
            "column_names": round(column_score, 2),
            "data_types": round(datatype_score, 2)
        }
    }


def assess_data_quality(df: pd.DataFrame) -> dict:
    """Run all data quality assessments."""

    if df.empty or len(df.columns) == 0:
        return {
            "status": "unable_to_assess",
            "message": "Dataset has no rows or columns."
        }

    missing_report = assess_missing_values(df)
    duplicate_report = assess_duplicates(df)
    column_report = assess_column_names(df)
    datatype_report = assess_data_types(df)

    quality_score = calculate_quality_score(
        missing_report,
        duplicate_report,
        column_report,
        datatype_report
    )

    return {
        "status": "completed",
        "quality_score": quality_score,
        "missing_values": missing_report,
        "duplicates": duplicate_report,
        "column_names": column_report,
        "data_types": datatype_report
    }
