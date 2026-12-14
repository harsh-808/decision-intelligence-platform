import json
import pandas as pd
import plotly.express as px


def generate_visualizations(df: pd.DataFrame) -> dict:
    """
    Generate interactive visualizations for a dataset.
    Returns chart configurations that can be rendered by a frontend.
    """

    charts = []

    numerical_columns = df.select_dtypes(include="number").columns.tolist()
    categorical_columns = df.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    # 1. Numerical distribution charts
    for column in numerical_columns:
        if df[column].dropna().nunique() > 1:
            fig = px.histogram(
                df,
                x=column,
                title=f"Distribution of {column}",
                template="plotly_white"
            )

            charts.append({
                "chart_type": "histogram",
                "title": f"Distribution of {column}",
                "column": column,
                "figure": json.loads(fig.to_json())
            })

    # 2. Categorical comparison charts
    for column in categorical_columns:
        value_counts = (
            df[column]
            .fillna("Missing")
            .astype(str)
            .value_counts()
            .head(15)
            .reset_index()
        )

        value_counts.columns = [column, "count"]

        if not value_counts.empty:
            fig = px.bar(
                value_counts,
                x=column,
                y="count",
                title=f"Count by {column}",
                template="plotly_white"
            )

            charts.append({
                "chart_type": "bar",
                "title": f"Count by {column}",
                "column": column,
                "figure": json.loads(fig.to_json())
            })

    # 3. Correlation heatmap
    if len(numerical_columns) >= 2:
        correlation_matrix = df[numerical_columns].corr()

        fig = px.imshow(
            correlation_matrix,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title="Numerical Correlation Heatmap",
            template="plotly_white"
        )

        charts.append({
            "chart_type": "heatmap",
            "title": "Numerical Correlation Heatmap",
            "figure": json.loads(fig.to_json())
        })

    return {
        "status": "completed",
        "total_charts": len(charts),
        "charts": charts
    }
