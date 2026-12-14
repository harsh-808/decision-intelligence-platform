
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.ensemble import IsolationForest
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def detect_anomalies(
    df,
    contamination=0.05,
    random_state=42,
):
    if not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("Dataset is empty or invalid.")

    if len(df) < 10:
        raise ValueError(
            "At least 10 observations are required for anomaly detection."
        )

    if not isinstance(contamination, (int, float)):
        raise ValueError("Contamination must be a numerical value.")

    if not 0.01 <= contamination <= 0.20:
        raise ValueError(
            "Contamination must be between 0.01 and 0.20."
        )

    data = df.copy().reset_index(drop=True)

    # Exclude columns that are likely to be identifiers.
    identifier_columns = [
        column for column in data.columns
        if (
            column.lower() in {"id", "index", "uuid"}
            or column.lower().endswith("_id")
        )
    ]

    data = data.drop(columns=identifier_columns, errors="ignore")

    # Separate numerical and categorical columns.
    numerical_columns = data.select_dtypes(
        include=["number"]
    ).columns.tolist()

    categorical_columns = data.select_dtypes(
        include=["object", "category", "bool"]
    ).columns.tolist()

    # Remove constant columns.
    numerical_columns = [
        column for column in numerical_columns
        if data[column].nunique(dropna=True) > 1
    ]

    categorical_columns = [
        column for column in categorical_columns
        if data[column].nunique(dropna=True) > 1
    ]

    if not numerical_columns and not categorical_columns:
        raise ValueError(
            "No useful numerical or categorical features were found."
        )

    # Build preprocessing pipelines.
    transformers = []

    if numerical_columns:
        numerical_pipeline = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]
        )

        transformers.append(
            ("numerical", numerical_pipeline, numerical_columns)
        )

    if categorical_columns:
        categorical_pipeline = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                (
                    "encoder",
                    OneHotEncoder(
                        handle_unknown="ignore",
                        sparse_output=False,
                    ),
                ),
            ]
        )

        transformers.append(
            ("categorical", categorical_pipeline, categorical_columns)
        )

    preprocessor = ColumnTransformer(
        transformers=transformers
    )

    # Prepare the dataset for anomaly detection.
    processed_data = preprocessor.fit_transform(data)

    if processed_data.shape[1] == 0:
        raise ValueError("No usable features remain after preprocessing.")

    # Train the Isolation Forest model.
    model = IsolationForest(
        contamination=contamination,
        random_state=random_state,
        n_estimators=100,
    )

    predictions = model.fit_predict(processed_data)

    # Lower Isolation Forest scores indicate more unusual observations.
    anomaly_scores = -model.score_samples(processed_data)

    results = df.copy().reset_index(drop=True)

    results["anomaly_status"] = [
        "anomaly" if prediction == -1 else "normal"
        for prediction in predictions
    ]

    results["anomaly_score"] = [
        round(float(score), 6)
        for score in anomaly_scores
    ]

    anomalies = results[
        results["anomaly_status"] == "anomaly"
    ]

    normal_count = int((predictions == 1).sum())
    anomaly_count = int((predictions == -1).sum())

    # Convert missing values into JSON-compatible null values.
    result_records = (
        results.astype(object)
        .where(pd.notna(results), None)
        .to_dict(orient="records")
    )

    anomaly_records = (
        anomalies.astype(object)
        .where(pd.notna(anomalies), None)
        .to_dict(orient="records")
    )

    return {
        "status": "completed",
        "algorithm": "isolation_forest",
        "total_observations": len(df),
        "normal_observations": normal_count,
        "anomalies_detected": anomaly_count,
        "contamination": contamination,
        "features_used": numerical_columns + categorical_columns,
        "excluded_identifier_columns": identifier_columns,
        "anomalies": anomaly_records,
        "all_results": result_records,
        "model": model,
    }
