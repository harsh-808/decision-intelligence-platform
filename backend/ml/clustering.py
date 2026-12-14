
import pandas as pd

from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics import silhouette_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def train_clustering_model(
    df: pd.DataFrame,
    n_clusters: int = 3,
    random_state: int = 42
) -> dict:

    # 1. Validate the dataset.
    if not isinstance(df, pd.DataFrame):
        raise ValueError("Invalid dataset.")

    if df.empty:
        raise ValueError("The dataset is empty.")

    if n_clusters < 2:
        raise ValueError("At least 2 clusters are required.")

    if len(df) <= n_clusters:
        raise ValueError(
            "The number of rows must be greater than the number of clusters."
        )

    # 2. Select supported numerical and categorical columns.
    X = df.copy()

    numerical_columns = X.select_dtypes(
        include=["number"]
    ).columns.tolist()

    categorical_columns = X.select_dtypes(
        include=["object", "category", "bool", "string"]
    ).columns.tolist()

    supported_columns = numerical_columns + categorical_columns
    X = X[supported_columns]

    if X.shape[1] == 0:
        raise ValueError("No supported feature columns were found.")

    # 3. Remove constant columns.
    constant_columns = [
        column for column in X.columns
        if X[column].nunique(dropna=False) <= 1
    ]

    X = X.drop(columns=constant_columns)

    numerical_columns = [
        column for column in numerical_columns
        if column in X.columns
    ]

    categorical_columns = [
        column for column in categorical_columns
        if column in X.columns
    ]

    if X.shape[1] == 0:
        raise ValueError("All feature columns are constant.")

    # 4. Build preprocessing pipelines.
    numerical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler())
    ])

    categorical_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OneHotEncoder(handle_unknown="ignore"))
    ])

    transformers = []

    if numerical_columns:
        transformers.append(
            ("numerical", numerical_pipeline, numerical_columns)
        )

    if categorical_columns:
        transformers.append(
            ("categorical", categorical_pipeline, categorical_columns)
        )

    preprocessor = ColumnTransformer(
        transformers=transformers
    )

    # 5. Transform the dataset.
    try:
        processed_data = preprocessor.fit_transform(X)

    except ValueError as exc:
        raise ValueError(
            "Could not preprocess the dataset for clustering."
        ) from exc

    if processed_data.shape[1] == 0:
        raise ValueError("No usable features remain after preprocessing.")

    if n_clusters >= len(X):
        raise ValueError("Clusters must be fewer than dataset rows.")

    # 6. Train the K-Means clustering model.
    model = KMeans(
        n_clusters=n_clusters,
        random_state=random_state,
        n_init=10
    )

    cluster_labels = model.fit_predict(processed_data)

    # 7. Calculate clustering evaluation.
    unique_clusters = set(cluster_labels.tolist())

    if len(unique_clusters) < 2:
        score = None
    else:
        score = silhouette_score(
            processed_data,
            cluster_labels
        )

    # 8. Add cluster assignments to the original dataset.
    clustered_data = df.copy()
    clustered_data["cluster"] = cluster_labels.tolist()

    # 9. Generate cluster summaries.
    cluster_summary = []

    for cluster_id in sorted(unique_clusters):
        cluster_df = clustered_data[
            clustered_data["cluster"] == cluster_id
        ]

        summary = {
            "cluster": int(cluster_id),
            "total_records": int(len(cluster_df)),
            "percentage": round(
                float(len(cluster_df) / len(df) * 100),
                2
            )
        }

        # Add numerical averages for each cluster.
        for column in numerical_columns:
            summary[f"average_{column}"] = round(
                float(cluster_df[column].mean()),
                2
            ) if cluster_df[column].notna().any() else None

        cluster_summary.append(summary)

    # 10. Return clustering results.
    return {
        "status": "completed",
        "algorithm": "kmeans",
        "total_rows": int(len(df)),
        "total_features": int(X.shape[1]),
        "features_used": X.columns.tolist(),
        "excluded_constant_columns": constant_columns,
        "number_of_clusters": int(n_clusters),
        "silhouette_score": (
            round(float(score), 4)
            if score is not None else None
        ),
        "cluster_summary": cluster_summary,
        "cluster_assignments": [
            int(label) for label in cluster_labels
        ],
        "clustered_data": (
            clustered_data.astype(object)
            .where(pd.notna(clustered_data), None)
            .to_dict(orient="records")
        ),
        "model": model
    }
