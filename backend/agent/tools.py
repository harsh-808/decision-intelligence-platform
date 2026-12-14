
from typing import Any

import numpy as np
import pandas as pd

from backend.analytics.data_processor import profile_dataset
from backend.analytics.data_cleaner import clean_dataset
from backend.analytics.data_quality import assess_data_quality
from backend.analytics.eda import generate_eda_report
from backend.analytics.visualizations import generate_visualizations
from backend.analytics.sql_engine import execute_sql_query

from backend.ai.analyst import (
    generate_sql_query,
    generate_result_explanation,
)

from backend.ml.regression import train_regression_model
from backend.ml.classification import train_classification_model
from backend.ml.clustering import train_clustering_model
from backend.ml.forecasting import train_forecasting_model
from backend.ml.anomaly_detection import detect_anomalies

from backend.optimization.optimizer import optimize_production
from backend.optimization.what_if import run_what_if_analysis
from backend.optimization.recommendations import generate_recommendations


# --------------------------------------------------
# Tool Catalogue
# --------------------------------------------------

TOOL_CATALOG = [
    {
        "name": "profile",
        "description": "Inspect dataset dimensions, columns, missing values, duplicates and data types.",
        "required_parameters": [],
    },
    {
        "name": "clean",
        "description": "Clean missing values and duplicates and standardize dataset columns.",
        "required_parameters": [],
    },
    {
        "name": "data_quality",
        "description": "Evaluate dataset quality and generate a quality score.",
        "required_parameters": [],
    },
    {
        "name": "eda",
        "description": "Perform exploratory data analysis including statistics, correlations, distributions and outliers.",
        "required_parameters": [],
    },
    {
        "name": "visualizations",
        "description": "Generate charts and visual summaries of the dataset.",
        "required_parameters": [],
    },
    {
        "name": "sql_analyst",
        "description": "Answer a natural-language question about the dataset using generated read-only SQL.",
        "required_parameters": ["question"],
    },
    {
        "name": "regression",
        "description": "Train a regression model to predict a numerical target column.",
        "required_parameters": ["target_column"],
    },
    {
        "name": "classification",
        "description": "Train a classification model to predict a categorical target column.",
        "required_parameters": ["target_column"],
    },
    {
        "name": "clustering",
        "description": "Group similar dataset observations using K-Means clustering.",
        "required_parameters": [],
    },
    {
        "name": "forecasting",
        "description": "Forecast future values using historical date and numerical target columns.",
        "required_parameters": ["date_column", "target_column"],
    },
    {
        "name": "anomaly_detection",
        "description": "Identify unusual observations using Isolation Forest.",
        "required_parameters": [],
    },
    {
        "name": "optimization",
        "description": "Find the most profitable production plan using supplied profits and resource constraints.",
        "required_parameters": ["profits", "resource_constraints"],
    },
    {
        "name": "what_if",
        "description": "Compare production optimization results after changing resource limits.",
        "required_parameters": [
            "profits",
            "resource_constraints",
            "resource_changes",
        ],
    },
    {
        "name": "recommendations",
        "description": "Generate business recommendations from optimization and optional what-if results.",
        "required_parameters": ["optimization_result"],
    },
]


# --------------------------------------------------
# JSON-Safe Result Conversion
# --------------------------------------------------

def make_json_safe(value: Any) -> Any:
    """
    Convert Python, NumPy and Pandas values into JSON-compatible data.

    Model objects are deliberately excluded.
    Large lists are limited to avoid overwhelming the AI.
    """

    if isinstance(value, dict):
        return {
            str(key): make_json_safe(item)
            for key, item in value.items()
            if key != "model"
        }

    if isinstance(value, (list, tuple)):
        return [
            make_json_safe(item)
            for item in value[:30]
        ]

    if isinstance(value, np.ndarray):
        return make_json_safe(value.tolist())

    if isinstance(value, (np.integer,)):
        return int(value)

    if isinstance(value, (np.floating,)):
        return float(value) if np.isfinite(value) else None

    if isinstance(value, (np.bool_,)):
        return bool(value)

    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()

    if value is None or isinstance(value, (str, int, float, bool)):
        if isinstance(value, float) and not np.isfinite(value):
            return None
        return value

    try:
        if pd.isna(value):
            return None
    except (TypeError, ValueError):
        pass

    return str(value)


# --------------------------------------------------
# Tool Execution
# --------------------------------------------------

def execute_tool(
    tool_name: str,
    df: pd.DataFrame,
    arguments: dict | None = None,
    previous_results: dict | None = None,
) -> dict:
    """
    Execute one approved platform tool.

    The agent can only call tools listed in TOOL_CATALOG.
    """

    arguments = arguments or {}
    previous_results = previous_results or {}

    if not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("A valid, non-empty dataset is required.")

    # ----------------------------------------------
    # Analytics Tools
    # ----------------------------------------------

    if tool_name == "profile":
        result = profile_dataset(df)

    elif tool_name == "clean":
        strategy = arguments.get("strategy", "median")

        cleaned_df, cleaning_report = clean_dataset(
            df,
            strategy,
        )

        result = {
            "status": "completed",
            "cleaning_report": cleaning_report,
            "cleaned_rows": len(cleaned_df),
            "cleaned_columns": len(cleaned_df.columns),
            "cleaned_data_preview": (
                cleaned_df.head(20)
                .astype(object)
                .where(pd.notna(cleaned_df.head(20)), None)
                .to_dict(orient="records")
            ),
            "note": "The original stored dataset was not modified.",
        }

    elif tool_name == "data_quality":
        result = assess_data_quality(df)

    elif tool_name == "eda":
        result = generate_eda_report(df)

    elif tool_name == "visualizations":
        result = generate_visualizations(df)

    elif tool_name == "sql_analyst":
        question = arguments.get("question")

        if not question:
            raise ValueError("A question is required for SQL analysis.")

        generated_sql = generate_sql_query(question, df)

        sql_result = execute_sql_query(
            df=df,
            query=generated_sql,
        )

        explanation = generate_result_explanation(
            question=question,
            sql_result=sql_result,
        )

        result = {
            "question": question,
            "generated_sql": generated_sql,
            "sql_result": sql_result,
            "explanation": explanation,
        }

    # ----------------------------------------------
    # Machine Learning Tools
    # ----------------------------------------------

    elif tool_name == "regression":
        result = train_regression_model(
            df=df,
            target_column=arguments.get("target_column"),
            algorithm=arguments.get(
                "algorithm",
                "linear_regression",
            ),
            test_size=arguments.get("test_size", 0.2),
        )

    elif tool_name == "classification":
        result = train_classification_model(
            df=df,
            target_column=arguments.get("target_column"),
            algorithm=arguments.get(
                "algorithm",
                "logistic_regression",
            ),
            test_size=arguments.get("test_size", 0.2),
        )

    elif tool_name == "clustering":
        result = train_clustering_model(
            df=df,
            n_clusters=arguments.get("n_clusters", 3),
        )

    elif tool_name == "forecasting":
        result = train_forecasting_model(
            df=df,
            date_column=arguments.get("date_column"),
            target_column=arguments.get("target_column"),
            periods=arguments.get("periods", 5),
        )

    elif tool_name == "anomaly_detection":
        result = detect_anomalies(
            df=df,
            contamination=arguments.get("contamination", 0.05),
        )

    # ----------------------------------------------
    # Decision Intelligence Tools
    # ----------------------------------------------

    elif tool_name == "optimization":
        profits = arguments.get("profits")
        resource_constraints = arguments.get("resource_constraints")

        if not profits or not resource_constraints:
            raise ValueError(
                "Optimization requires explicit profits and resource constraints."
            )

        result = optimize_production(
            profits=profits,
            resource_constraints=resource_constraints,
        )

    elif tool_name == "what_if":
        profits = arguments.get("profits")
        resource_constraints = arguments.get("resource_constraints")
        resource_changes = arguments.get("resource_changes")

        if not profits or not resource_constraints or not resource_changes:
            raise ValueError(
                "What-if analysis requires profits, resource constraints and resource changes."
            )

        result = run_what_if_analysis(
            profits=profits,
            resource_constraints=resource_constraints,
            resource_changes=resource_changes,
        )

    elif tool_name == "recommendations":
        optimization_result = arguments.get("optimization_result")

        if optimization_result is None:
            optimization_result = previous_results.get("optimization")

        if optimization_result is None:
            raise ValueError(
                "An optimization result is required for recommendations."
            )

        what_if_result = arguments.get("what_if_result")

        if what_if_result is None:
            what_if_result = previous_results.get("what_if")

        result = generate_recommendations(
            optimization_result=optimization_result,
            what_if_result=what_if_result,
        )

    else:
        raise ValueError(
            f"Tool '{tool_name}' is not available."
        )

    return make_json_safe(result)

