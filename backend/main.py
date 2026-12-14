
import logging
from io import BytesIO
from uuid import uuid4

import pandas as pd
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from backend.analytics.data_processor import profile_dataset
from backend.analytics.data_cleaner import clean_dataset
from backend.analytics.data_quality import assess_data_quality
from backend.analytics.eda import generate_eda_report
from backend.analytics.visualizations import generate_visualizations
from backend.analytics.sql_engine import execute_sql_query

from backend.ai.analyst import (
    generate_sql_query,
    generate_result_explanation
)

from backend.agent.graph import run_agent

from backend.ml.regression import train_regression_model
from backend.ml.classification import train_classification_model
from backend.ml.clustering import train_clustering_model
from backend.ml.forecasting import train_forecasting_model
from backend.ml.anomaly_detection import detect_anomalies

from backend.optimization.optimizer import optimize_production
from backend.optimization.what_if import run_what_if_analysis
from backend.optimization.recommendations import generate_recommendations

from backend.storage.dataset_store import (
    save_dataset,
    get_dataset_metadata,
    load_dataset,
    list_datasets,
    delete_dataset
)


# --------------------------------------------------
# Logging
# --------------------------------------------------

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# --------------------------------------------------
# FastAPI Application
# --------------------------------------------------

app = FastAPI(
    title="Decision Intelligence Platform",
    description="An AI-powered analytics and decision support platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://decision-intelligence-platform-sigma.vercel.app",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# Request Models
# --------------------------------------------------

class SQLQueryRequest(BaseModel):
    query: str = Field(
        ...,
        min_length=1,
        max_length=10000,
        description="Read-only SQL query to execute on the dataset."
    )


class AnalystRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Ask a question about the uploaded dataset."
    )


class AgentRequest(BaseModel):
    session_id: str = Field(
        default_factory=lambda: str(uuid4()),
        min_length=1,
        max_length=100,
        description="Conversation session ID. Reuse this ID for follow-up questions."
    )

    question: str = Field(
        ...,
        min_length=1,
        max_length=2000,
        description="Business question for the AI decision agent."
    )

    parameters: dict = Field(
        default_factory=dict,
        description="Optional structured parameters for analysis and decision tools."
    )


class RegressionRequest(BaseModel):
    target_column: str = Field(
        ...,
        min_length=1,
        description="Numerical column the model should predict."
    )

    algorithm: str = Field(
        default="linear_regression",
        description="Regression algorithm to train."
    )

    test_size: float = Field(
        default=0.2,
        ge=0.1,
        le=0.4,
        description="Proportion of data reserved for testing."
    )


class ClassificationRequest(BaseModel):
    target_column: str = Field(
        ...,
        min_length=1,
        description="Categorical column the model should predict."
    )

    algorithm: str = Field(
        default="logistic_regression",
        description="Classification algorithm to train."
    )

    test_size: float = Field(
        default=0.2,
        ge=0.1,
        le=0.4,
        description="Proportion of data reserved for testing."
    )


class ClusteringRequest(BaseModel):
    n_clusters: int = Field(
        default=3,
        ge=2,
        le=20,
        description="Number of clusters to create."
    )


class ForecastingRequest(BaseModel):
    date_column: str = Field(
        ...,
        min_length=1,
        description="Column containing historical dates."
    )

    target_column: str = Field(
        ...,
        min_length=1,
        description="Numerical column to forecast."
    )

    periods: int = Field(
        default=5,
        ge=1,
        le=365,
        description="Number of future periods to forecast."
    )


class AnomalyDetectionRequest(BaseModel):
    contamination: float = Field(
        default=0.05,
        ge=0.01,
        le=0.20,
        description="Expected proportion of anomalies in the dataset."
    )


# --------------------------------------------------
# Optimization Request Models
# --------------------------------------------------

class ResourceConstraint(BaseModel):
    limit: float = Field(
        ...,
        ge=0,
        description="Total available quantity of this resource."
    )

    usage: dict[str, float] = Field(
        ...,
        description="Resource quantity required by each product."
    )


class OptimizationRequest(BaseModel):
    profits: dict[str, float] = Field(
        ...,
        min_length=1,
        description="Profit earned per unit of each product."
    )

    resource_constraints: dict[str, ResourceConstraint] = Field(
        ...,
        min_length=1,
        description="Available resources and their usage constraints."
    )


class WhatIfRequest(BaseModel):
    profits: dict[str, float] = Field(
        ...,
        min_length=1,
        description="Profit earned per unit of each product."
    )

    resource_constraints: dict[str, ResourceConstraint] = Field(
        ...,
        min_length=1,
        description="Original resource constraints."
    )

    resource_changes: dict[str, float] = Field(
        ...,
        min_length=1,
        description="Modified resource limits for the what-if scenario."
    )


# --------------------------------------------------
# Recommendation Request Model
# --------------------------------------------------

class RecommendationRequest(BaseModel):
    optimization_result: dict = Field(
        ...,
        description="Result returned by the Optimization Engine."
    )

    what_if_result: dict | None = Field(
        default=None,
        description="Optional result returned by What-if Analysis."
    )


# --------------------------------------------------
# Helper: Load a stored dataset into a DataFrame
# --------------------------------------------------

def get_stored_dataframe(dataset_id: str):
    try:
        metadata = get_dataset_metadata(dataset_id)
        content = load_dataset(dataset_id)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except Exception as exc:
        logger.exception("Dataset retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve the stored dataset."
        ) from exc

    try:
        if metadata["file_format"] == "csv":
            df = pd.read_csv(BytesIO(content))

        elif metadata["file_format"] == "xlsx":
            df = pd.read_excel(BytesIO(content))

        else:
            raise HTTPException(
                status_code=400,
                detail="Unsupported dataset format."
            )

    except HTTPException:
        raise

    except Exception as exc:
        logger.exception("Dataset reading failed")

        raise HTTPException(
            status_code=400,
            detail="Could not read the stored dataset."
        ) from exc

    return metadata, df


# --------------------------------------------------
# Basic Endpoints
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to the Decision Intelligence Platform",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# --------------------------------------------------
# Dataset Storage Endpoints
# --------------------------------------------------

@app.post("/datasets")
async def upload_and_store_dataset(file: UploadFile = File(...)):
    content = await file.read()

    try:
        metadata = save_dataset(
            content=content,
            filename=file.filename or ""
        )

        return {
            "message": "Dataset uploaded successfully.",
            "dataset": metadata
        }

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        logger.exception("Dataset upload failed")

        raise HTTPException(
            status_code=500,
            detail="Could not store the dataset."
        ) from exc


@app.get("/datasets")
def get_all_datasets():
    try:
        return {"datasets": list_datasets()}

    except Exception as exc:
        logger.exception("Dataset listing failed")

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve datasets."
        ) from exc


@app.get("/datasets/{dataset_id}")
def get_dataset_details(dataset_id: str):
    try:
        return {"dataset": get_dataset_metadata(dataset_id)}

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except Exception as exc:
        logger.exception("Dataset details retrieval failed")

        raise HTTPException(
            status_code=500,
            detail="Could not retrieve dataset details."
        ) from exc


@app.delete("/datasets/{dataset_id}")
def remove_dataset(dataset_id: str):
    try:
        return delete_dataset(dataset_id)

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except Exception as exc:
        logger.exception("Dataset deletion failed")

        raise HTTPException(
            status_code=500,
            detail="Could not delete the dataset."
        ) from exc


# --------------------------------------------------
# Dataset Analytics Endpoints
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/profile")
def profile_stored_dataset(dataset_id: str):
    metadata, df = get_stored_dataframe(dataset_id)

    return {
        "dataset_id": dataset_id,
        "filename": metadata["filename"],
        "profile": profile_dataset(df)
    }


@app.post("/datasets/{dataset_id}/clean")
def clean_stored_dataset(
    dataset_id: str,
    strategy: str = "median"
):
    if strategy not in {"median", "mean"}:
        raise HTTPException(
            status_code=400,
            detail="Strategy must be either 'median' or 'mean'."
        )

    metadata, df = get_stored_dataframe(dataset_id)

    cleaned_df, cleaning_report = clean_dataset(df, strategy)

    cleaned_data = (
        cleaned_df.astype(object)
        .where(pd.notna(cleaned_df), None)
        .to_dict(orient="records")
    )

    return {
        "dataset_id": dataset_id,
        "filename": metadata["filename"],
        "cleaning_report": cleaning_report,
        "cleaned_data": cleaned_data
    }


@app.post("/datasets/{dataset_id}/quality")
def check_stored_dataset_quality(dataset_id: str):
    metadata, df = get_stored_dataframe(dataset_id)

    quality_report = assess_data_quality(df)

    return {
        "dataset_id": dataset_id,
        "filename": metadata["filename"],
        "quality_report": quality_report
    }


@app.post("/datasets/{dataset_id}/eda")
def perform_stored_dataset_eda(dataset_id: str):
    metadata, df = get_stored_dataframe(dataset_id)

    eda_report = generate_eda_report(df)

    return {
        "dataset_id": dataset_id,
        "filename": metadata["filename"],
        "eda_report": eda_report
    }


@app.post("/datasets/{dataset_id}/visualizations")
def visualize_stored_dataset(dataset_id: str):
    metadata, df = get_stored_dataframe(dataset_id)

    visualization_report = generate_visualizations(df)

    return {
        "dataset_id": dataset_id,
        "filename": metadata["filename"],
        "visualization_report": visualization_report
    }


# --------------------------------------------------
# SQL Analytics Endpoint
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/sql")
def execute_dataset_sql(
    dataset_id: str,
    request: SQLQueryRequest
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        sql_result = execute_sql_query(
            df=df,
            query=request.query
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "sql_result": sql_result
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("SQL execution failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected SQL execution error occurred."
        ) from exc


# --------------------------------------------------
# AI Data Analyst Endpoint
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/ask")
def ask_ai_analyst(
    dataset_id: str,
    request: AnalystRequest
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        generated_sql = generate_sql_query(
            question=request.question,
            df=df
        )

        sql_result = execute_sql_query(
            df=df,
            query=generated_sql
        )

        explanation = generate_result_explanation(
            question=request.question,
            sql_result=sql_result
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "question": request.question,
            "generated_sql": generated_sql,
            "sql_result": sql_result,
            "explanation": explanation
        }

    except ValueError as exc:
        logger.warning("AI Analyst validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except RuntimeError as exc:
        logger.exception("AI Analyst / Groq request failed")

        raise HTTPException(
            status_code=502,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Unexpected AI Analyst error")

        raise HTTPException(
            status_code=500,
            detail=f"Unexpected AI Analyst error: {type(exc).__name__}"
        ) from exc


# --------------------------------------------------
# Machine Learning: Regression Endpoint
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/ml/regression")
def run_dataset_regression(
    dataset_id: str,
    request: RegressionRequest
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = train_regression_model(
            df=df,
            target_column=request.target_column,
            algorithm=request.algorithm,
            test_size=request.test_size
        )

        result.pop("model", None)

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "ml_task": "regression",
            "regression_result": result
        }

    except ValueError as exc:
        logger.warning("Regression validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Regression training failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected regression training error occurred."
        ) from exc


# --------------------------------------------------
# Machine Learning: Classification Endpoint
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/ml/classification")
def run_dataset_classification(
    dataset_id: str,
    request: ClassificationRequest
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = train_classification_model(
            df=df,
            target_column=request.target_column,
            algorithm=request.algorithm,
            test_size=request.test_size
        )

        result.pop("model", None)

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "ml_task": "classification",
            "classification_result": result
        }

    except ValueError as exc:
        logger.warning("Classification validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Classification training failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected classification training error occurred."
        ) from exc


# --------------------------------------------------
# Machine Learning: Clustering Endpoint
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/ml/clustering")
def run_dataset_clustering(
    dataset_id: str,
    request: ClusteringRequest
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = train_clustering_model(
            df=df,
            n_clusters=request.n_clusters
        )

        result.pop("model", None)

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "ml_task": "clustering",
            "clustering_result": result
        }

    except ValueError as exc:
        logger.warning("Clustering validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Clustering failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected clustering error occurred."
        ) from exc


# --------------------------------------------------
# Machine Learning: Forecasting Endpoint
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/ml/forecasting")
def run_dataset_forecasting(
    dataset_id: str,
    request: ForecastingRequest
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = train_forecasting_model(
            df=df,
            date_column=request.date_column,
            target_column=request.target_column,
            periods=request.periods
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "ml_task": "forecasting",
            "forecasting_result": result
        }

    except ValueError as exc:
        logger.warning("Forecasting validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Forecasting failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected forecasting error occurred."
        ) from exc


# --------------------------------------------------
# Machine Learning: Anomaly Detection Endpoint
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/ml/anomaly-detection")
def run_dataset_anomaly_detection(
    dataset_id: str,
    request: AnomalyDetectionRequest
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = detect_anomalies(
            df=df,
            contamination=request.contamination
        )

        result.pop("model", None)

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "ml_task": "anomaly_detection",
            "anomaly_detection_result": result
        }

    except ValueError as exc:
        logger.warning("Anomaly detection validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Anomaly detection failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected anomaly detection error occurred."
        ) from exc


# --------------------------------------------------
# Decision Intelligence: Optimization Endpoint
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/optimize")
def optimize_dataset_production(
    dataset_id: str,
    request: OptimizationRequest
):
    try:
        metadata = get_dataset_metadata(dataset_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Dataset verification failed")

        raise HTTPException(
            status_code=500,
            detail="Could not verify the dataset."
        ) from exc

    try:
        result = optimize_production(
            profits=request.profits,
            resource_constraints={
                resource: constraint.model_dump()
                for resource, constraint in request.resource_constraints.items()
            }
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "optimization_result": result
        }

    except ValueError as exc:
        logger.warning("Optimization validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except RuntimeError as exc:
        logger.exception("Optimization solver error")

        raise HTTPException(
            status_code=500,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Production optimization failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected optimization error occurred."
        ) from exc


# --------------------------------------------------
# Decision Intelligence: What-if Analysis Endpoint
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/what-if")
def run_dataset_what_if_analysis(
    dataset_id: str,
    request: WhatIfRequest
):
    try:
        metadata = get_dataset_metadata(dataset_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Dataset verification failed")

        raise HTTPException(
            status_code=500,
            detail="Could not verify the dataset."
        ) from exc

    try:
        result = run_what_if_analysis(
            profits=request.profits,
            resource_constraints={
                resource: constraint.model_dump()
                for resource, constraint in request.resource_constraints.items()
            },
            resource_changes=request.resource_changes
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "what_if_result": result
        }

    except ValueError as exc:
        logger.warning("What-if analysis validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except RuntimeError as exc:
        logger.exception("What-if optimization solver error")

        raise HTTPException(
            status_code=500,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("What-if analysis failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected what-if analysis error occurred."
        ) from exc


# --------------------------------------------------
# Decision Intelligence: Recommendation Endpoint
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/recommendations")
def get_dataset_recommendations(
    dataset_id: str,
    request: RecommendationRequest
):
    try:
        metadata = get_dataset_metadata(dataset_id)

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Dataset verification failed")

        raise HTTPException(
            status_code=500,
            detail="Could not verify the dataset."
        ) from exc

    try:
        result = generate_recommendations(
            optimization_result=request.optimization_result,
            what_if_result=request.what_if_result
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "recommendations_result": result
        }

    except ValueError as exc:
        logger.warning("Recommendation validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("Recommendation generation failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected recommendation generation error occurred."
        ) from exc


# --------------------------------------------------
# AI Agent: Conversational Decision Intelligence
# --------------------------------------------------

@app.post("/datasets/{dataset_id}/agent")
def run_dataset_agent(
    dataset_id: str,
    request: AgentRequest
):
    metadata, df = get_stored_dataframe(dataset_id)

    try:
        result = run_agent(
            dataset_id=dataset_id,
            session_id=request.session_id,
            question=request.question,
            dataframe=df,
            parameters=request.parameters
        )

        return {
            "dataset_id": dataset_id,
            "filename": metadata["filename"],
            "session_id": request.session_id,
            "question": request.question,
            "selected_tools": result.get("selected_tools", []),
            "reasoning": result.get("reasoning", ""),
            "missing_parameters": result.get("missing_parameters", []),
            "tool_results": result.get("tool_results", {}),
            "execution_errors": result.get("execution_errors", {}),
            "final_answer": result.get("final_answer", ""),
            "error": result.get("error", "")
        }

    except ValueError as exc:
        logger.warning("AI Agent validation error: %s", exc)

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        ) from exc

    except Exception as exc:
        logger.exception("AI Agent execution failed")

        raise HTTPException(
            status_code=500,
            detail="An unexpected AI Agent execution error occurred."
        ) from exc
