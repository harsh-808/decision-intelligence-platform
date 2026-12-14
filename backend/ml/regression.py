
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import (
    RandomForestRegressor,
    GradientBoostingRegressor
)
from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def train_regression_model(
    df: pd.DataFrame,
    target_column: str,
    algorithm: str = "linear_regression",
    test_size: float = 0.2,
    random_state: int = 42
) -> dict:
    """
    Train a regression model and evaluate its performance.

    The target column must contain numerical values.
    """

    # 1. Validate the dataset.
    if not isinstance(df, pd.DataFrame):
        raise ValueError("Invalid dataset.")

    if df.empty:
        raise ValueError("The dataset is empty.")

    if target_column not in df.columns:
        raise ValueError("Target column not found.")

    if not 0.1 <= test_size <= 0.4:
        raise ValueError("test_size must be between 0.1 and 0.4.")

    # 2. Separate features and target.
    data = df.copy()
    data = data.dropna(subset=[target_column])

    if len(data) < 5:
        raise ValueError("At least 5 valid rows are required.")

    X = data.drop(columns=[target_column])
    y = pd.to_numeric(data[target_column], errors="coerce")

    # Remove rows with invalid target values.
    valid_rows = y.notna()
    X = X.loc[valid_rows]
    y = y.loc[valid_rows]

    if len(X) < 5:
        raise ValueError("Not enough valid target values.")

    if X.shape[1] == 0:
        raise ValueError("The dataset has no feature columns.")

    if y.nunique() < 2:
        raise ValueError("The target must contain at least two different values.")

    # 3. Identify numerical and categorical columns.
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

    # Remove constant columns.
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

    # 4. Select the regression algorithm.
    algorithms = {
        "linear_regression": LinearRegression(),
        "random_forest": RandomForestRegressor(
            n_estimators=100,
            random_state=random_state,
            n_jobs=-1
        ),
        "gradient_boosting": GradientBoostingRegressor(
            random_state=random_state
        )
    }

    if algorithm not in algorithms:
        raise ValueError(
            f"Unsupported algorithm: {algorithm}"
        )

    # 5. Build preprocessing pipelines.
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

    # 6. Split training and testing data.
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state
    )

    # 7. Build and train the complete pipeline.
    model = Pipeline([
        ("preprocessor", preprocessor),
        ("regressor", algorithms[algorithm])
    ])

    model.fit(X_train, y_train)

    # 8. Generate predictions.
    predictions = model.predict(X_test)

    # 9. Evaluate model performance.
    mae = mean_absolute_error(y_test, predictions)
    mse = mean_squared_error(y_test, predictions)
    rmse = mse ** 0.5
    r2 = r2_score(y_test, predictions)

    # 10. Prepare evaluation results.
    metrics = {
        "mae": round(float(mae), 4),
        "mse": round(float(mse), 4),
        "rmse": round(float(rmse), 4),
        "r2_score": round(float(r2), 4)
    }

    return {
        "status": "completed",
        "algorithm": algorithm,
        "target_column": target_column,
        "total_rows": int(len(X)),
        "training_rows": int(len(X_train)),
        "testing_rows": int(len(X_test)),
        "features_used": X.columns.tolist(),
        "excluded_constant_columns": constant_columns,
        "metrics": metrics,
        "actual_values": [
            float(value) for value in y_test.tolist()
        ],
        "predicted_values": [
            float(value) for value in predictions.tolist()
        ],
        "model": model
    }
