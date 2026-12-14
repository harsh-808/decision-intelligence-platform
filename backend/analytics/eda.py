
import pandas as pd
import numpy as np


def analyze_numerical_columns(df: pd.DataFrame) -> dict:
    """Generate statistical summaries for numerical columns."""

    numerical_df = df.select_dtypes(include="number")

    report = {}

    for column in numerical_df.columns:
        series = numerical_df[column].dropna()

        if series.empty:
            continue

        report[column] = {
            "count": int(series.count()),
            "mean": round(float(series.mean()), 2),
            "median": round(float(series.median()), 2),
            "standard_deviation": round(float(series.std()), 2)
            if len(series) > 1 else 0,
            "minimum": float(series.min()),
            "maximum": float(series.max()),
            "q1": float(series.quantile(0.25)),
            "q3": float(series.quantile(0.75))
        }

    return report


def analyze_categorical_columns(df: pd.DataFrame) -> dict:
    """Generate frequency summaries for categorical columns."""

    categorical_df = df.select_dtypes(
        include=["object", "category", "string"]
    )

    report = {}

    for column in categorical_df.columns:
        series = categorical_df[column].dropna()

        report[column] = {
            "unique_values": int(series.nunique()),
            "most_frequent_value": (
                str(series.mode().iloc[0])
                if not series.mode().empty else None
            ),
            "value_counts": {
                str(key): int(value)
                for key, value in series.value_counts().head(10).items()
            }
        }

    return report


def analyze_correlations(df: pd.DataFrame) -> dict:
    """Calculate correlations between numerical columns."""

    numerical_df = df.select_dtypes(include="number")

    if numerical_df.shape[1] < 2:
        return {
            "message": "At least two numerical columns are required.",
            "correlations": {}
        }

    correlation_matrix = numerical_df.corr(method="pearson")

    correlation_report = {}

    for column in correlation_matrix.columns:
        correlation_report[column] = {
            str(other_column): (
                None if pd.isna(value) else round(float(value), 3)
            )
            for other_column, value in correlation_matrix[column].items()
        }

    return {
        "method": "Pearson",
        "correlations": correlation_report
    }


def analyze_distributions(df: pd.DataFrame) -> dict:
    """Describe the shape of numerical data distributions."""

    numerical_df = df.select_dtypes(include="number")

    report = {}

    for column in numerical_df.columns:
        series = numerical_df[column].dropna()

        if series.empty:
            continue

        report[column] = {
            "skewness": round(float(series.skew()), 3)
            if len(series) > 2 else None,
            "kurtosis": round(float(series.kurtosis()), 3)
            if len(series) > 3 else None
        }

    return report


def analyze_outliers(df: pd.DataFrame) -> dict:
    """Identify potential outliers using the IQR method."""

    numerical_df = df.select_dtypes(include="number")

    report = {}

    for column in numerical_df.columns:
        series = numerical_df[column].dropna()

        if series.empty:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1

        lower_bound = q1 - (1.5 * iqr)
        upper_bound = q3 + (1.5 * iqr)

        outliers = series[
            (series < lower_bound) |
            (series > upper_bound)
        ]

        report[column] = {
            "outlier_count": int(len(outliers)),
            "outlier_values": outliers.tolist(),
            "lower_bound": round(float(lower_bound), 2),
            "upper_bound": round(float(upper_bound), 2)
        }

    return report


def generate_eda_report(df: pd.DataFrame) -> dict:
    """Run all EDA analyses and generate a combined report."""

    if df.empty or len(df.columns) == 0:
        return {
            "status": "unable_to_analyze",
            "message": "Dataset has no rows or columns."
        }

    return {
        "status": "completed",
        "dataset_overview": {
            "total_rows": int(len(df)),
            "total_columns": int(len(df.columns)),
            "numerical_columns": int(
                len(df.select_dtypes(include="number").columns)
            ),
            "categorical_columns": int(
                len(df.select_dtypes(
                    include=["object", "category", "string"]
                ).columns)
            )
        },
        "numerical_analysis": analyze_numerical_columns(df),
        "categorical_analysis": analyze_categorical_columns(df),
        "correlation_analysis": analyze_correlations(df),
        "distribution_analysis": analyze_distributions(df),
        "outlier_analysis": analyze_outliers(df)
    }
