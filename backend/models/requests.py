
from uuid import uuid4

from pydantic import BaseModel, Field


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


class RecommendationRequest(BaseModel):
    optimization_result: dict = Field(
        ...,
        description="Result returned by the Optimization Engine."
    )

    what_if_result: dict | None = Field(
        default=None,
        description="Optional result returned by What-if Analysis."
    )
