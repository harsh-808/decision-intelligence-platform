
"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import VisualizationsPanel from "./VisualizationsPanel";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8001";

type Dataset = {
  id: string;
  filename: string;
  file_format: string;
  storage_path: string;
  size_bytes: number;
  created_at: string | null;
};

type Profile = {
  total_rows: number;
  total_columns: number;
  columns: string[];
  missing_values: Record<string, number>;
  duplicate_rows: number;
  data_types: Record<string, string>;
};

type CleaningReport = {
  original_rows: number;
  cleaned_rows: number;
  rows_removed: number;
  missing_values_before: number;
  missing_values_after: number;
  missing_values_handled: number;
  duplicates_removed: number;
  outlier_report: Record<
    string,
    {
      outlier_count: number;
      outlier_values: number[];
      lower_bound: number;
      upper_bound: number;
    }
  >;
};

type CleanedRow = Record<string, string | number | boolean | null>;

type QualityReport = {
  status: string;
  quality_score: {
    overall_score: number;
    category_scores: Record<string, number>;
  };
  missing_values: {
    total_missing_values: number;
    missing_value_percentage: number;
    columns: Record<
      string,
      {
        missing_count: number;
        missing_percentage: number;
      }
    >;
  };
  duplicates: {
    duplicate_rows: number;
    duplicate_percentage: number;
  };
  column_names: {
    total_columns: number;
    columns_with_issues: number;
    issues: string[];
  };
  data_types: {
    inconsistent_columns: number;
    columns: {
      column: string;
      data_type: string;
      detected_types: string[];
      has_mixed_types: boolean;
    }[];
  };
};

type NumericalStats = {
  count: number;
  mean: number;
  median: number;
  standard_deviation: number;
  minimum: number;
  maximum: number;
  q1: number;
  q3: number;
};

type CategoricalStats = {
  unique_values: number;
  most_frequent_value: string;
  value_counts: Record<string, number>;
};

type EDAReport = {
  status: string;
  dataset_overview: {
    total_rows: number;
    total_columns: number;
    numerical_columns: number;
    categorical_columns: number;
  };
  numerical_analysis: Record<string, NumericalStats>;
  categorical_analysis: Record<string, CategoricalStats>;
  correlation_analysis: {
    method: string;
    correlations: Record<string, Record<string, number>>;
  };
  distribution_analysis: Record<
    string,
    {
      skewness: number;
      kurtosis: number;
    }
  >;
  outlier_analysis: Record<
    string,
    {
      outlier_count: number;
      outlier_values: number[];
      lower_bound: number;
      upper_bound: number;
    }
  >;
};

export default function DatasetDetailsPage() {
  const params = useParams();
  const id = params.id as string;

  const [dataset, setDataset] = useState<Dataset | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const [profile, setProfile] = useState<Profile | null>(null);
  const [profiling, setProfiling] = useState(false);

  const [cleaningReport, setCleaningReport] =
    useState<CleaningReport | null>(null);
  const [cleanedData, setCleanedData] = useState<CleanedRow[]>([]);
  const [cleaning, setCleaning] = useState(false);

  const [qualityReport, setQualityReport] =
    useState<QualityReport | null>(null);
  const [assessingQuality, setAssessingQuality] = useState(false);

  const [edaReport, setEdaReport] = useState<EDAReport | null>(null);
  const [runningEDA, setRunningEDA] = useState(false);

  const [showVisualizations, setShowVisualizations] = useState(false);

  useEffect(() => {
    async function fetchDataset() {
      try {
        const response = await fetch(`${API_URL}/datasets/${id}`);

        if (!response.ok) {
          throw new Error("Could not retrieve dataset details.");
        }

        const data = await response.json();
        setDataset(data.dataset);
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Something went wrong."
        );
      } finally {
        setLoading(false);
      }
    }

    if (id) fetchDataset();
  }, [id]);

  async function handleProfiling() {
    setProfiling(true);
    setError("");
    setProfile(null);

    try {
      const response = await fetch(
        `${API_URL}/datasets/${id}/profile`,
        { method: "POST" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Profiling failed.");
      }

      setProfile(data.profile ?? data);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Profiling failed."
      );
    } finally {
      setProfiling(false);
    }
  }

  async function handleCleaning() {
    setCleaning(true);
    setError("");
    setCleaningReport(null);
    setCleanedData([]);

    try {
      const response = await fetch(
        `${API_URL}/datasets/${id}/clean`,
        { method: "POST" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Data cleaning failed.");
      }

      setCleaningReport(data.cleaning_report);
      setCleanedData(data.cleaned_data ?? []);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Data cleaning failed."
      );
    } finally {
      setCleaning(false);
    }
  }

  async function handleQualityAssessment() {
    setAssessingQuality(true);
    setError("");
    setQualityReport(null);

    try {
      const response = await fetch(
        `${API_URL}/datasets/${id}/quality`,
        { method: "POST" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Quality assessment failed.");
      }

      setQualityReport(data.quality_report);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Quality assessment failed."
      );
    } finally {
      setAssessingQuality(false);
    }
  }

  async function handleEDA() {
    setRunningEDA(true);
    setError("");
    setEdaReport(null);

    try {
      const response = await fetch(
        `${API_URL}/datasets/${id}/eda`,
        { method: "POST" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "EDA failed.");
      }

      setEdaReport(data.eda_report);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "EDA failed."
      );
    } finally {
      setRunningEDA(false);
    }
  }

  function formatFileSize(bytes: number) {
    if (bytes < 1024) return `${bytes} B`;

    if (bytes < 1024 * 1024) {
      return `${(bytes / 1024).toFixed(1)} KB`;
    }

    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  function formatNumber(value: number) {
    return Number.isInteger(value)
      ? value.toString()
      : value.toLocaleString(undefined, {
          maximumFractionDigits: 3,
        });
  }

  if (loading) {
    return <main className="p-10">Loading dataset...</main>;
  }

  if (error && !dataset) {
    return <main className="p-10 text-red-600">{error}</main>;
  }

  if (!dataset) {
    return <main className="p-10">Dataset not found.</main>;
  }

  const anyOperationRunning =
    profiling || cleaning || assessingQuality || runningEDA;

  return (
    <main className="min-h-screen bg-slate-50 p-6 text-slate-900 md:p-10">
      <div className="mx-auto max-w-5xl">
        <a
          href="/datasets"
          className="text-sm text-emerald-700 hover:underline"
        >
          ← Back to Datasets
        </a>

        <div className="mt-6 mb-8">
          <p className="text-sm text-slate-500">
            WORKSPACE / DATASETS / DETAILS
          </p>

          <h1 className="mt-2 text-3xl font-bold">
            {dataset.filename}
          </h1>

          <p className="mt-2 text-slate-500">
            Dataset information and available analysis operations.
          </p>
        </div>

        {/* Dataset Information */}
        <section className="rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="text-xl font-semibold">
            Dataset Information
          </h2>

          <div className="mt-5 grid gap-5 sm:grid-cols-2">
            <div>
              <p className="text-sm text-slate-500">Filename</p>
              <p className="mt-1 font-medium">{dataset.filename}</p>
            </div>

            <div>
              <p className="text-sm text-slate-500">File Format</p>
              <p className="mt-1 font-medium uppercase">
                {dataset.file_format}
              </p>
            </div>

            <div>
              <p className="text-sm text-slate-500">File Size</p>
              <p className="mt-1 font-medium">
                {formatFileSize(dataset.size_bytes)}
              </p>
            </div>

            <div>
              <p className="text-sm text-slate-500">Uploaded At</p>
              <p className="mt-1 font-medium">
                {dataset.created_at
                  ? new Date(dataset.created_at).toLocaleString()
                  : "Not available"}
              </p>
            </div>

            <div className="sm:col-span-2">
              <p className="text-sm text-slate-500">Dataset ID</p>
              <p className="mt-1 break-all font-mono text-sm">
                {dataset.id}
              </p>
            </div>
          </div>
        </section>

        {/* Analysis Operations */}
        <section className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="text-xl font-semibold">
            Dataset Analysis
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Choose an operation to analyse your dataset.
          </p>

          <div className="mt-6 grid gap-4 sm:grid-cols-2">
            {[
              {
                title: "Data Profiling",
                description:
                  "Understand rows, columns, data types and missing values.",
              },
              {
                title: "Data Cleaning",
                description:
                  "Handle missing values, duplicates and outliers.",
              },
              {
                title: "Data Quality",
                description:
                  "Evaluate the overall quality of your dataset.",
              },
              {
                title: "Exploratory Data Analysis",
                description:
                  "Explore statistics, distributions and correlations.",
              },
              {
                title: "Visualizations",
                description:
                  "Generate charts to understand your data visually.",
              },
            ].map((operation) => {
              const isActive =
                operation.title === "Data Profiling" ||
                operation.title === "Data Cleaning" ||
                operation.title === "Data Quality" ||
                operation.title === "Exploratory Data Analysis" ||
                operation.title === "Visualizations";

              return (
                <div
                  key={operation.title}
                  onClick={
                    anyOperationRunning
                      ? undefined
                      : operation.title === "Data Profiling"
                        ? handleProfiling
                        : operation.title === "Data Cleaning"
                          ? handleCleaning
                          : operation.title === "Data Quality"
                            ? handleQualityAssessment
                            : operation.title === "Exploratory Data Analysis"
                              ? handleEDA
                              : operation.title === "Visualizations"
                                ? () => setShowVisualizations(true)
                                : undefined
                  }
                  className={`rounded-lg border border-slate-200 p-5 ${
                    isActive
                      ? "cursor-pointer transition hover:border-emerald-500 hover:shadow-sm"
                      : ""
                  }`}
                >
                  <h3 className="font-semibold">
                    {operation.title}
                  </h3>

                  <p className="mt-2 text-sm text-slate-500">
                    {operation.description}
                  </p>

                  {operation.title === "Data Profiling" ? (
                    <span className="mt-4 inline-block text-xs font-medium text-emerald-700">
                      {profiling ? "Analysing..." : "Run Profiling →"}
                    </span>
                  ) : operation.title === "Data Cleaning" ? (
                    <span className="mt-4 inline-block text-xs font-medium text-emerald-700">
                      {cleaning ? "Cleaning..." : "Run Cleaning →"}
                    </span>
                  ) : operation.title === "Data Quality" ? (
                    <span className="mt-4 inline-block text-xs font-medium text-emerald-700">
                      {assessingQuality
                        ? "Assessing..."
                        : "Assess Quality →"}
                    </span>
                  ) : operation.title === "Exploratory Data Analysis" ? (
                    <span className="mt-4 inline-block text-xs font-medium text-emerald-700">
                      {runningEDA ? "Analysing..." : "Run EDA →"}
                    </span>
                  ) : operation.title === "Visualizations" ? (
                    <span className="mt-4 inline-block text-xs font-medium text-emerald-700">
                      {showVisualizations
                        ? "Visualizations selected"
                        : "Open Visualizations →"}
                    </span>
                  ) : (
                    <span className="mt-4 inline-block text-xs font-medium text-amber-600">
                      Coming next
                    </span>
                  )}
                </div>
              );
            })}

            {/* AI Data Analyst */}
            <Link
              href={`/datasets/${id}/ask`}
              className="rounded-lg border border-emerald-200 bg-emerald-50 p-5 transition hover:border-emerald-500 hover:shadow-sm"
            >
              <h3 className="font-semibold text-emerald-900">
                AI Data Analyst
              </h3>

              <p className="mt-2 text-sm text-slate-600">
                Ask questions about your dataset in plain English and
                receive SQL queries, results, and AI-generated explanations.
              </p>

              <span className="mt-4 inline-block text-xs font-medium text-emerald-700">
                Open AI Analyst →
              </span>
            </Link>

            {/* Machine Learning Lab */}
            <Link
              href={`/datasets/${id}/ml`}
              className="rounded-lg border border-blue-200 bg-blue-50 p-5 transition hover:border-blue-500 hover:shadow-sm"
            >
              <h3 className="font-semibold text-blue-900">
                Machine Learning Lab
              </h3>

              <p className="mt-2 text-sm text-slate-600">
                Train regression and classification models, discover
                clusters, forecast future values, and detect anomalies.
              </p>

              <span className="mt-4 inline-block text-xs font-medium text-blue-700">
                Open Machine Learning Lab →
              </span>
            </Link>

            {/* Business Decision Lab */}
            <Link
              href={`/datasets/${id}/decisions`}
              className="rounded-lg border border-purple-200 bg-purple-50 p-5 transition hover:border-purple-500 hover:shadow-sm"
            >
              <h3 className="font-semibold text-purple-900">
                Business Decision Lab
              </h3>

              <p className="mt-2 text-sm text-slate-600">
                Optimize production plans, run what-if scenarios,
                compare potential profits, and generate actionable
                business recommendations.
              </p>

              <span className="mt-4 inline-block text-xs font-medium text-purple-700">
                Open Business Decision Lab →
              </span>
            </Link>
          </div>
        </section>

        {/* Error Message */}
        {error && (
          <div className="mt-6 rounded-lg bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Visualizations Panel */}
        {showVisualizations && (
          <VisualizationsPanel datasetId={id} />
        )}

        {/* Profiling Results */}
        {profile && (
          <section className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
            <h2 className="text-xl font-semibold">
              Profiling Results
            </h2>

            <div className="mt-5 grid gap-4 sm:grid-cols-3">
              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">Total Rows</p>
                <p className="mt-1 text-2xl font-bold">
                  {profile.total_rows}
                </p>
              </div>

              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">Total Columns</p>
                <p className="mt-1 text-2xl font-bold">
                  {profile.total_columns}
                </p>
              </div>

              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">Duplicate Rows</p>
                <p className="mt-1 text-2xl font-bold">
                  {profile.duplicate_rows}
                </p>
              </div>
            </div>

            <h3 className="mt-8 font-semibold">
              Column Information
            </h3>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b text-slate-500">
                    <th className="px-3 py-3">Column</th>
                    <th className="px-3 py-3">Data Type</th>
                    <th className="px-3 py-3">Missing Values</th>
                  </tr>
                </thead>

                <tbody>
                  {(profile.columns ?? []).map((column) => (
                    <tr key={column} className="border-b border-slate-100">
                      <td className="px-3 py-3 font-medium">{column}</td>
                      <td className="px-3 py-3">
                        {profile.data_types?.[column]}
                      </td>
                      <td className="px-3 py-3">
                        {profile.missing_values?.[column] ?? 0}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {/* Cleaning Results */}
        {cleaningReport && (
          <section className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
            <h2 className="text-xl font-semibold">
              Data Cleaning Results
            </h2>

            <p className="mt-2 text-sm text-slate-500">
              Summary of the cleaning operation.
            </p>

            <div className="mt-5 grid gap-4 sm:grid-cols-3">
              {[
                ["Original Rows", cleaningReport.original_rows],
                ["Cleaned Rows", cleaningReport.cleaned_rows],
                ["Rows Removed", cleaningReport.rows_removed],
                ["Missing Values Before", cleaningReport.missing_values_before],
                ["Missing Values After", cleaningReport.missing_values_after],
                ["Missing Values Handled", cleaningReport.missing_values_handled],
                ["Duplicates Removed", cleaningReport.duplicates_removed],
              ].map(([label, value]) => (
                <div key={label} className="rounded-lg bg-slate-50 p-4">
                  <p className="text-sm text-slate-500">{label}</p>
                  <p className="mt-1 text-2xl font-bold">{value}</p>
                </div>
              ))}
            </div>

            <h3 className="mt-8 font-semibold">
              Outlier Detection Report
            </h3>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b text-slate-500">
                    <th className="px-3 py-3">Column</th>
                    <th className="px-3 py-3">Outliers</th>
                    <th className="px-3 py-3">Lower Bound</th>
                    <th className="px-3 py-3">Upper Bound</th>
                  </tr>
                </thead>

                <tbody>
                  {Object.entries(cleaningReport.outlier_report ?? {}).map(
                    ([column, details]) => (
                      <tr key={column} className="border-b border-slate-100">
                        <td className="px-3 py-3 font-medium">{column}</td>
                        <td className="px-3 py-3">{details.outlier_count}</td>
                        <td className="px-3 py-3">{details.lower_bound}</td>
                        <td className="px-3 py-3">{details.upper_bound}</td>
                      </tr>
                    )
                  )}
                </tbody>
              </table>
            </div>

            <h3 className="mt-8 font-semibold">
              Cleaned Dataset Preview
            </h3>

            <p className="mt-1 text-sm text-slate-500">
              Showing up to the first 10 cleaned rows.
            </p>

            {cleanedData.length > 0 && (
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b text-slate-500">
                      {Object.keys(cleanedData[0]).map((column) => (
                        <th key={column} className="px-3 py-3">
                          {column}
                        </th>
                      ))}
                    </tr>
                  </thead>

                  <tbody>
                    {cleanedData.slice(0, 10).map((row, index) => (
                      <tr key={index} className="border-b border-slate-100">
                        {Object.keys(cleanedData[0]).map((column) => (
                          <td key={column} className="px-3 py-3">
                            {row[column] === null
                              ? "—"
                              : String(row[column])}
                          </td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </section>
        )}

        {/* Quality Assessment Results */}
        {qualityReport && (
          <section className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
            <h2 className="text-xl font-semibold">
              Data Quality Assessment
            </h2>

            <p className="mt-2 text-sm text-slate-500">
              Overall dataset quality and individual quality checks.
            </p>

            <div className="mt-6 rounded-xl bg-slate-50 p-6 text-center">
              <p className="text-sm font-medium text-slate-500">
                Overall Quality Score
              </p>

              <p className="mt-2 text-5xl font-bold text-emerald-700">
                {qualityReport.quality_score.overall_score.toFixed(2)}
                <span className="text-2xl">/100</span>
              </p>

              <p className="mt-2 text-sm text-slate-500">
                Assessment status: {qualityReport.status}
              </p>
            </div>

            <h3 className="mt-8 font-semibold">Category Scores</h3>

            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              {Object.entries(
                qualityReport.quality_score.category_scores
              ).map(([category, score]) => (
                <div key={category} className="rounded-lg border border-slate-200 p-4">
                  <div className="flex items-center justify-between gap-3">
                    <span className="text-sm font-medium capitalize">
                      {category.replaceAll("_", " ")}
                    </span>
                    <span className="font-semibold text-emerald-700">
                      {score.toFixed(2)}%
                    </span>
                  </div>

                  <div className="mt-3 h-2 overflow-hidden rounded-full bg-slate-100">
                    <div
                      className="h-full rounded-full bg-emerald-600"
                      style={{
                        width: `${Math.min(100, Math.max(0, score))}%`,
                      }}
                    />
                  </div>
                </div>
              ))}
            </div>

            <h3 className="mt-8 font-semibold">Missing Value Assessment</h3>

            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">Total Missing Values</p>
                <p className="mt-1 text-2xl font-bold">
                  {qualityReport.missing_values.total_missing_values}
                </p>
              </div>

              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">
                  Missing Value Percentage
                </p>
                <p className="mt-1 text-2xl font-bold">
                  {qualityReport.missing_values.missing_value_percentage}%
                </p>
              </div>
            </div>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b text-slate-500">
                    <th className="px-3 py-3">Column</th>
                    <th className="px-3 py-3">Missing Count</th>
                    <th className="px-3 py-3">Missing Percentage</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(qualityReport.missing_values.columns).map(
                    ([column, details]) => (
                      <tr key={column} className="border-b border-slate-100">
                        <td className="px-3 py-3 font-medium">{column}</td>
                        <td className="px-3 py-3">{details.missing_count}</td>
                        <td className="px-3 py-3">{details.missing_percentage}%</td>
                      </tr>
                    )
                  )}
                </tbody>
              </table>
            </div>

            <h3 className="mt-8 font-semibold">Duplicate Assessment</h3>

            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">Duplicate Rows</p>
                <p className="mt-1 text-2xl font-bold">
                  {qualityReport.duplicates.duplicate_rows}
                </p>
              </div>
              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">Duplicate Percentage</p>
                <p className="mt-1 text-2xl font-bold">
                  {qualityReport.duplicates.duplicate_percentage}%
                </p>
              </div>
            </div>

            <h3 className="mt-8 font-semibold">Column Name Assessment</h3>

            <div className="mt-4 rounded-lg bg-slate-50 p-4">
              <p className="text-sm text-slate-500">
                Columns with naming issues
              </p>

              <p className="mt-1 text-2xl font-bold">
                {qualityReport.column_names.columns_with_issues}
                <span className="text-base font-normal text-slate-500">
                  {" "} / {qualityReport.column_names.total_columns} columns
                </span>
              </p>

              {qualityReport.column_names.issues.length > 0 ? (
                <ul className="mt-3 list-inside list-disc text-sm text-red-600">
                  {qualityReport.column_names.issues.map((issue, index) => (
                    <li key={index}>{issue}</li>
                  ))}
                </ul>
              ) : (
                <p className="mt-2 text-sm text-emerald-700">
                  No column naming issues detected.
                </p>
              )}
            </div>

            <h3 className="mt-8 font-semibold">Data Type Assessment</h3>

            <p className="mt-1 text-sm text-slate-500">
              Inconsistent columns:{" "}
              {qualityReport.data_types.inconsistent_columns}
            </p>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b text-slate-500">
                    <th className="px-3 py-3">Column</th>
                    <th className="px-3 py-3">Data Type</th>
                    <th className="px-3 py-3">Detected Types</th>
                    <th className="px-3 py-3">Mixed Types</th>
                  </tr>
                </thead>
                <tbody>
                  {qualityReport.data_types.columns.map((item) => (
                    <tr key={item.column} className="border-b border-slate-100">
                      <td className="px-3 py-3 font-medium">{item.column}</td>
                      <td className="px-3 py-3">{item.data_type}</td>
                      <td className="px-3 py-3">
                        {item.detected_types.join(", ")}
                      </td>
                      <td className="px-3 py-3">
                        {item.has_mixed_types ? "Yes" : "No"}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>
        )}

        {/* EDA Results */}
        {edaReport && (
          <section className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
            <h2 className="text-xl font-semibold">
              Exploratory Data Analysis
            </h2>

            <p className="mt-2 text-sm text-slate-500">
              Statistical insights and patterns discovered in your dataset.
            </p>

            {/* Dataset Overview */}
            <h3 className="mt-8 font-semibold">Dataset Overview</h3>

            <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
              {[
                ["Total Rows", edaReport.dataset_overview.total_rows],
                ["Total Columns", edaReport.dataset_overview.total_columns],
                ["Numerical Columns", edaReport.dataset_overview.numerical_columns],
                ["Categorical Columns", edaReport.dataset_overview.categorical_columns],
              ].map(([label, value]) => (
                <div key={label} className="rounded-lg bg-slate-50 p-4">
                  <p className="text-sm text-slate-500">{label}</p>
                  <p className="mt-1 text-2xl font-bold">{value}</p>
                </div>
              ))}
            </div>

            {/* Numerical Analysis */}
            <h3 className="mt-8 font-semibold">Numerical Analysis</h3>

            <p className="mt-1 text-sm text-slate-500">
              Statistical summary of numerical columns.
            </p>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b text-slate-500">
                    <th className="px-3 py-3">Column</th>
                    <th className="px-3 py-3">Count</th>
                    <th className="px-3 py-3">Mean</th>
                    <th className="px-3 py-3">Median</th>
                    <th className="px-3 py-3">Std Dev</th>
                    <th className="px-3 py-3">Minimum</th>
                    <th className="px-3 py-3">Maximum</th>
                    <th className="px-3 py-3">Q1</th>
                    <th className="px-3 py-3">Q3</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(edaReport.numerical_analysis).map(
                    ([column, stats]) => (
                      <tr key={column} className="border-b border-slate-100">
                        <td className="px-3 py-3 font-medium">{column}</td>
                        <td className="px-3 py-3">{stats.count}</td>
                        <td className="px-3 py-3">{formatNumber(stats.mean)}</td>
                        <td className="px-3 py-3">{formatNumber(stats.median)}</td>
                        <td className="px-3 py-3">{formatNumber(stats.standard_deviation)}</td>
                        <td className="px-3 py-3">{formatNumber(stats.minimum)}</td>
                        <td className="px-3 py-3">{formatNumber(stats.maximum)}</td>
                        <td className="px-3 py-3">{formatNumber(stats.q1)}</td>
                        <td className="px-3 py-3">{formatNumber(stats.q3)}</td>
                      </tr>
                    )
                  )}
                </tbody>
              </table>
            </div>

            {/* Categorical Analysis */}
            <h3 className="mt-8 font-semibold">Categorical Analysis</h3>

            {Object.entries(edaReport.categorical_analysis).map(
              ([column, stats]) => (
                <div
                  key={column}
                  className="mt-4 rounded-lg border border-slate-200 p-4"
                >
                  <h4 className="font-semibold">{column}</h4>

                  <div className="mt-3 grid gap-3 sm:grid-cols-2">
                    <p className="text-sm text-slate-600">
                      Unique values:{" "}
                      <span className="font-semibold text-slate-900">
                        {stats.unique_values}
                      </span>
                    </p>
                    <p className="text-sm text-slate-600">
                      Most frequent:{" "}
                      <span className="font-semibold text-slate-900">
                        {stats.most_frequent_value}
                      </span>
                    </p>
                  </div>

                  <div className="mt-4 overflow-x-auto">
                    <table className="w-full text-left text-sm">
                      <thead>
                        <tr className="border-b text-slate-500">
                          <th className="px-3 py-2">Value</th>
                          <th className="px-3 py-2">Frequency</th>
                        </tr>
                      </thead>
                      <tbody>
                        {Object.entries(stats.value_counts).map(
                          ([value, count]) => (
                            <tr key={value} className="border-b border-slate-100">
                              <td className="px-3 py-2">{value}</td>
                              <td className="px-3 py-2">{count}</td>
                            </tr>
                          )
                        )}
                      </tbody>
                    </table>
                  </div>
                </div>
              )
            )}

            {/* Correlation Analysis */}
            <h3 className="mt-8 font-semibold">Correlation Analysis</h3>

            <p className="mt-1 text-sm text-slate-500">
              Correlation method: {edaReport.correlation_analysis.method}.
              Values closer to 1 indicate positive association; values closer
              to -1 indicate negative association.
            </p>

            {(() => {
              const correlations =
                edaReport.correlation_analysis.correlations;
              const columns = Object.keys(correlations);

              return (
                <div className="mt-4 overflow-x-auto">
                  <table className="w-full text-center text-sm">
                    <thead>
                      <tr className="border-b text-slate-500">
                        <th className="px-3 py-3 text-left">Column</th>
                        {columns.map((column) => (
                          <th key={column} className="px-3 py-3">
                            {column}
                          </th>
                        ))}
                      </tr>
                    </thead>
                    <tbody>
                      {columns.map((row) => (
                        <tr key={row} className="border-b border-slate-100">
                          <td className="px-3 py-3 text-left font-medium">
                            {row}
                          </td>
                          {columns.map((column) => {
                            const value = correlations[row]?.[column];
                            return (
                              <td key={column} className="px-3 py-3">
                                {value === undefined
                                  ? "—"
                                  : formatNumber(value)}
                              </td>
                            );
                          })}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              );
            })()}

            {/* Distribution Analysis */}
            <h3 className="mt-8 font-semibold">Distribution Analysis</h3>

            <p className="mt-1 text-sm text-slate-500">
              Skewness describes distribution asymmetry. Kurtosis describes
              the shape of the distribution's tails.
            </p>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b text-slate-500">
                    <th className="px-3 py-3">Column</th>
                    <th className="px-3 py-3">Skewness</th>
                    <th className="px-3 py-3">Kurtosis</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(edaReport.distribution_analysis).map(
                    ([column, stats]) => (
                      <tr key={column} className="border-b border-slate-100">
                        <td className="px-3 py-3 font-medium">{column}</td>
                        <td className="px-3 py-3">{formatNumber(stats.skewness)}</td>
                        <td className="px-3 py-3">{formatNumber(stats.kurtosis)}</td>
                      </tr>
                    )
                  )}
                </tbody>
              </table>
            </div>

            {/* Outlier Analysis */}
            <h3 className="mt-8 font-semibold">Outlier Analysis</h3>

            <p className="mt-1 text-sm text-slate-500">
              Outliers are identified using the IQR method. This assessment
              reports potential outliers; it does not remove them.
            </p>

            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b text-slate-500">
                    <th className="px-3 py-3">Column</th>
                    <th className="px-3 py-3">Outlier Count</th>
                    <th className="px-3 py-3">Outlier Values</th>
                    <th className="px-3 py-3">Lower Bound</th>
                    <th className="px-3 py-3">Upper Bound</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(edaReport.outlier_analysis).map(
                    ([column, details]) => (
                      <tr key={column} className="border-b border-slate-100">
                        <td className="px-3 py-3 font-medium">{column}</td>
                        <td className="px-3 py-3">{details.outlier_count}</td>
                        <td className="px-3 py-3">
                          {details.outlier_values.length > 0
                            ? details.outlier_values.join(", ")
                            : "None"}
                        </td>
                        <td className="px-3 py-3">
                          {formatNumber(details.lower_bound)}
                        </td>
                        <td className="px-3 py-3">
                          {formatNumber(details.upper_bound)}
                        </td>
                      </tr>
                    )
                  )}
                </tbody>
              </table>
            </div>

            <p className="mt-6 rounded-lg bg-slate-50 p-4 text-sm text-slate-600">
              EDA status:{" "}
              <span className="font-semibold capitalize text-emerald-700">
                {edaReport.status}
              </span>
            </p>
          </section>
        )}
      </div>
    </main>
  );
}
