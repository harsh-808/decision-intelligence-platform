
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import (
    RandomForestClassifier,
    GradientBoostingClassifier
)
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def train_classification_model(
    df: pd.DataFrame,
    target_column: str,
    algorithm: str = "logistic_regression",
    test_size: float = 0.2,
    random_state: int = 42
) -> dict:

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

    if len(data) < 10:
        raise ValueError("At least 10 valid rows are required.")

    X = data.drop(columns=[target_column])
    y = data[target_column].astype(str)

    if y.nunique() < 2:
        raise ValueError("Classification requires at least two classes.")

    if y.nunique() > 50:
        raise ValueError("Too many target classes. Check your target column.")

    # 3. Identify numerical and categorical features.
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

    # 4. Remove constant feature columns.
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

    # 5. Select classification algorithm.
    algorithms = {
        "logistic_regression": LogisticRegression(
            max_iter=1000,
            random_state=random_state
        ),
        "random_forest": RandomForestClassifier(
            n_estimators=100,
            random_state=random_state,
            n_jobs=-1
        ),
        "gradient_boosting": GradientBoostingClassifier(
            random_state=random_state
        )
    }

    if algorithm not in algorithms:
        raise ValueError(
            f"Unsupported algorithm: {algorithm}"
        )

    # 6. Build preprocessing pipelines.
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

    # 7. Split training and testing data.
    class_counts = y.value_counts()

    can_stratify = (
        class_counts.min() >= 2
        and int(len(y) * test_size) >= y.nunique()
        and int(len(y) * (1 - test_size)) >= y.nunique()
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=random_state,
        stratify=y if can_stratify else None
    )

    if y_train.nunique() < 2:
        raise ValueError(
            "Training data must contain at least two classes. "
            "Try a larger dataset or a different test size."
        )

    # 8. Build and train the model.
    model = Pipeline([
        ("preprocessor", preprocessor),
        ("classifier", algorithms[algorithm])
    ])

    model.fit(X_train, y_train)

    # 9. Generate predictions.
    predictions = model.predict(X_test)

    # 10. Evaluate model performance.
    accuracy = accuracy_score(y_test, predictions)
    precision = precision_score(
        y_test, predictions, average="weighted", zero_division=0
    )
    recall = recall_score(
        y_test, predictions, average="weighted", zero_division=0
    )
    f1 = f1_score(
        y_test, predictions, average="weighted", zero_division=0
    )

    labels = sorted(y.unique().tolist())

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=labels
    )

    report = classification_report(
        y_test,
        predictions,
        labels=labels,
        output_dict=True,
        zero_division=0
    )

    # 11. Return evaluation results.
    return {
        "status": "completed",
        "algorithm": algorithm,
        "target_column": target_column,
        "total_rows": int(len(X)),
        "training_rows": int(len(X_train)),
        "testing_rows": int(len(X_test)),
        "total_classes": int(y.nunique()),
        "classes": labels,
        "features_used": X.columns.tolist(),
        "excluded_constant_columns": constant_columns,
        "metrics": {
            "accuracy": round(float(accuracy), 4),
            "precision": round(float(precision), 4),
            "recall": round(float(recall), 4),
            "f1_score": round(float(f1), 4)
        },
        "confusion_matrix": matrix.tolist(),
        "classification_report": report,
        "actual_values": y_test.tolist(),
        "predicted_values": predictions.tolist(),
        "model": model
    }
