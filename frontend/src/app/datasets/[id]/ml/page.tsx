
"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type MLTask =
  | "regression"
  | "classification"
  | "clustering"
  | "forecasting"
  | "anomaly_detection";

type Dataset = {
  id: string;
  filename: string;
};

type MLResult = Record<string, unknown>;

const TASKS: {
  id: MLTask;
  title: string;
  description: string;
}[] = [
  {
    id: "regression",
    title: "Regression",
    description: "Predict numerical values using machine learning.",
  },
  {
    id: "classification",
    title: "Classification",
    description: "Predict categories such as Yes or No.",
  },
  {
    id: "clustering",
    title: "Clustering",
    description: "Discover groups and patterns in your data.",
  },
  {
    id: "forecasting",
    title: "Forecasting",
    description: "Predict future values using historical data.",
  },
  {
    id: "anomaly_detection",
    title: "Anomaly Detection",
    description: "Identify unusual observations in your dataset.",
  },
];

export default function MachineLearningPage() {
  const params = useParams();
  const id = params.id as string;

  const [dataset, setDataset] = useState<Dataset | null>(null);
  const [columns, setColumns] = useState<string[]>([]);

  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);

  const [selectedTask, setSelectedTask] =
    useState<MLTask>("regression");

  const [targetColumn, setTargetColumn] = useState("");
  const [dateColumn, setDateColumn] = useState("");

  const [algorithm, setAlgorithm] = useState("linear_regression");
  const [testSize, setTestSize] = useState("0.2");
  const [nClusters, setNClusters] = useState("3");
  const [periods, setPeriods] = useState("5");
  const [contamination, setContamination] = useState("0.05");

  const [result, setResult] = useState<MLResult | null>(null);
  const [error, setError] = useState("");

  // Load dataset information and column names.
  useEffect(() => {
    async function loadDataset() {
      try {
        const datasetResponse = await fetch(
          `${API_URL}/datasets/${id}`
        );

        const datasetData = await datasetResponse.json();

        if (!datasetResponse.ok) {
          throw new Error(
            datasetData.detail || "Could not load dataset."
          );
        }

        setDataset(datasetData.dataset);

        const profileResponse = await fetch(
          `${API_URL}/datasets/${id}/profile`,
          { method: "POST" }
        );

        const profileData = await profileResponse.json();

        if (!profileResponse.ok) {
          throw new Error(
            profileData.detail ||
              "Could not retrieve dataset columns."
          );
        }

        const availableColumns =
          profileData.profile?.columns ?? [];

        setColumns(availableColumns);

        if (availableColumns.length > 0) {
          setTargetColumn(availableColumns[0]);
          setDateColumn(availableColumns[0]);
        }
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : "Something went wrong while loading the dataset."
        );
      } finally {
        setLoading(false);
      }
    }

    if (id) loadDataset();
  }, [id]);

  function getEndpoint() {
    switch (selectedTask) {
      case "regression":
        return "regression";
      case "classification":
        return "classification";
      case "clustering":
        return "clustering";
      case "forecasting":
        return "forecasting";
      case "anomaly_detection":
        return "anomaly-detection";
    }
  }

  function getRequestBody() {
    switch (selectedTask) {
      case "regression":
      case "classification":
        return {
          target_column: targetColumn,
          algorithm,
          test_size: Number(testSize),
        };

      case "clustering":
        return {
          n_clusters: Number(nClusters),
        };

      case "forecasting":
        return {
          date_column: dateColumn,
          target_column: targetColumn,
          periods: Number(periods),
        };

      case "anomaly_detection":
        return {
          contamination: Number(contamination),
        };
    }
  }

  async function runModel() {
    setRunning(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        `${API_URL}/datasets/${id}/ml/${getEndpoint()}`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify(getRequestBody()),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Machine learning operation failed."
        );
      }

      setResult(data);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "An unexpected error occurred."
      );
    } finally {
      setRunning(false);
    }
  }

  function changeTask(task: MLTask) {
    setSelectedTask(task);
    setResult(null);
    setError("");

    if (task === "regression") {
      setAlgorithm("linear_regression");
    } else if (task === "classification") {
      setAlgorithm("logistic_regression");
    }
  }

  function getTaskResult(): unknown {
    if (!result) return null;

    const resultKey =
      selectedTask === "anomaly_detection"
        ? "anomaly_detection_result"
        : `${selectedTask}_result`;

    return result[resultKey];
  }

  function formatLabel(value: string) {
    return value
      .replaceAll("_", " ")
      .replace(/\b\w/g, (char) => char.toUpperCase());
  }

  function formatValue(value: unknown): string {
    if (value === null || value === undefined) return "—";

    if (typeof value === "number") {
      return Number.isInteger(value)
        ? value.toString()
        : value.toLocaleString(undefined, {
            maximumFractionDigits: 4,
          });
    }

    if (typeof value === "boolean") {
      return value ? "Yes" : "No";
    }

    if (typeof value === "object") {
      return Array.isArray(value)
        ? `${value.length} records`
        : "View details below";
    }

    return String(value);
  }

  function getSummaryItems(data: Record<string, unknown>) {
    const preferredKeys = [
      "status",
      "algorithm",
      "target_column",
      "total_rows",
      "total_observations",
      "training_rows",
      "testing_rows",
      "accuracy",
      "r2",
      "mae",
      "rmse",
      "silhouette_score",
      "anomalies_detected",
      "normal_observations",
      "total_clusters",
    ];

    return preferredKeys
      .filter((key) => data[key] !== undefined)
      .map((key) => ({
        label: formatLabel(key),
        value: formatValue(data[key]),
      }));
  }

  const taskResult = getTaskResult();

  const resultObject =
    taskResult &&
    typeof taskResult === "object" &&
    !Array.isArray(taskResult)
      ? (taskResult as Record<string, unknown>)
      : null;

  const summaryItems = resultObject
    ? getSummaryItems(resultObject)
    : [];

  if (loading) {
    return (
      <main className="min-h-screen bg-slate-50 p-10">
        Loading Machine Learning Lab...
      </main>
    );
  }

  if (!dataset) {
    return (
      <main className="min-h-screen bg-slate-50 p-10">
        <p className="text-red-600">
          {error || "Dataset could not be found."}
        </p>

        <Link
          href="/datasets"
          className="mt-4 inline-block text-emerald-700 hover:underline"
        >
          Back to Datasets
        </Link>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-slate-50 p-6 text-slate-900 md:p-10">
      <div className="mx-auto max-w-6xl">
        {/* Navigation */}
        <Link
          href={`/datasets/${id}`}
          className="text-sm text-emerald-700 hover:underline"
        >
          ← Back to Dataset Analysis
        </Link>

        {/* Header */}
        <header className="mb-8 mt-6">
          <p className="text-sm text-slate-500">
            WORKSPACE / DATASETS / MACHINE LEARNING
          </p>

          <h1 className="mt-2 text-3xl font-bold">
            Machine Learning Lab
          </h1>

          <p className="mt-2 text-slate-500">
            Train machine learning models and discover insights
            from your dataset.
          </p>

          <div className="mt-4 rounded-lg border border-slate-200 bg-white p-4">
            <p className="text-sm text-slate-500">
              Current Dataset
            </p>

            <p className="mt-1 font-semibold">
              {dataset.filename}
            </p>

            <p className="mt-1 text-xs text-slate-400">
              {columns.length} columns detected
            </p>
          </div>
        </header>

        {/* Task Selection */}
        <section className="rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="text-xl font-semibold">
            Select Machine Learning Task
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Choose the type of analysis you want to perform.
          </p>

          <div className="mt-5 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {TASKS.map((task) => (
              <button
                key={task.id}
                type="button"
                onClick={() => changeTask(task.id)}
                className={`rounded-lg border p-5 text-left transition ${
                  selectedTask === task.id
                    ? "border-emerald-600 bg-emerald-50"
                    : "border-slate-200 hover:border-emerald-400"
                }`}
              >
                <h3 className="font-semibold">
                  {task.title}
                </h3>

                <p className="mt-2 text-sm text-slate-500">
                  {task.description}
                </p>

                <span className="mt-4 inline-block text-xs font-medium text-emerald-700">
                  {selectedTask === task.id
                    ? "Selected"
                    : "Select task →"}
                </span>
              </button>
            ))}
          </div>
        </section>

        {/* Model Configuration */}
        <section className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="text-xl font-semibold">
            Model Configuration
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Configure the parameters for your selected machine
            learning task.
          </p>

          <div className="mt-6 grid gap-5 sm:grid-cols-2">
            {/* Regression and Classification */}
            {(selectedTask === "regression" ||
              selectedTask === "classification") && (
              <>
                <div>
                  <label className="mb-2 block text-sm font-medium">
                    Target Column
                  </label>

                  <select
                    value={targetColumn}
                    onChange={(e) =>
                      setTargetColumn(e.target.value)
                    }
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm"
                  >
                    {columns.map((column) => (
                      <option key={column} value={column}>
                        {column}
                      </option>
                    ))}
                  </select>

                  <p className="mt-1 text-xs text-slate-400">
                    The column the model will learn to predict.
                  </p>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium">
                    Algorithm
                  </label>

                  <select
                    value={algorithm}
                    onChange={(e) =>
                      setAlgorithm(e.target.value)
                    }
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm"
                  >
                    {selectedTask === "regression" ? (
                      <>
                        <option value="linear_regression">
                          Linear Regression
                        </option>
                        <option value="random_forest">
                          Random Forest
                        </option>
                        <option value="gradient_boosting">
                          Gradient Boosting
                        </option>
                      </>
                    ) : (
                      <>
                        <option value="logistic_regression">
                          Logistic Regression
                        </option>
                        <option value="random_forest">
                          Random Forest
                        </option>
                        <option value="gradient_boosting">
                          Gradient Boosting
                        </option>
                      </>
                    )}
                  </select>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium">
                    Test Data Percentage
                  </label>

                  <select
                    value={testSize}
                    onChange={(e) => setTestSize(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm"
                  >
                    <option value="0.1">10%</option>
                    <option value="0.2">20%</option>
                    <option value="0.3">30%</option>
                    <option value="0.4">40%</option>
                  </select>

                  <p className="mt-1 text-xs text-slate-400">
                    Data reserved to evaluate model performance.
                  </p>
                </div>
              </>
            )}

            {/* Clustering */}
            {selectedTask === "clustering" && (
              <div>
                <label className="mb-2 block text-sm font-medium">
                  Number of Clusters
                </label>

                <input
                  type="number"
                  min="2"
                  max="20"
                  value={nClusters}
                  onChange={(e) => setNClusters(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 p-3 text-sm"
                />

                <p className="mt-1 text-xs text-slate-400">
                  Number of groups K-Means should create.
                </p>
              </div>
            )}

            {/* Forecasting */}
            {selectedTask === "forecasting" && (
              <>
                <div>
                  <label className="mb-2 block text-sm font-medium">
                    Date Column
                  </label>

                  <select
                    value={dateColumn}
                    onChange={(e) =>
                      setDateColumn(e.target.value)
                    }
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm"
                  >
                    {columns.map((column) => (
                      <option key={column} value={column}>
                        {column}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium">
                    Target Column
                  </label>

                  <select
                    value={targetColumn}
                    onChange={(e) =>
                      setTargetColumn(e.target.value)
                    }
                    className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm"
                  >
                    {columns.map((column) => (
                      <option key={column} value={column}>
                        {column}
                      </option>
                    ))}
                  </select>
                </div>

                <div>
                  <label className="mb-2 block text-sm font-medium">
                    Future Periods
                  </label>

                  <input
                    type="number"
                    min="1"
                    max="365"
                    value={periods}
                    onChange={(e) => setPeriods(e.target.value)}
                    className="w-full rounded-lg border border-slate-300 p-3 text-sm"
                  />

                  <p className="mt-1 text-xs text-slate-400">
                    Number of future observations to forecast.
                  </p>
                </div>
              </>
            )}

            {/* Anomaly Detection */}
            {selectedTask === "anomaly_detection" && (
              <div>
                <label className="mb-2 block text-sm font-medium">
                  Expected Anomaly Percentage
                </label>

                <select
                  value={contamination}
                  onChange={(e) =>
                    setContamination(e.target.value)
                  }
                  className="w-full rounded-lg border border-slate-300 bg-white p-3 text-sm"
                >
                  <option value="0.01">1%</option>
                  <option value="0.05">5%</option>
                  <option value="0.10">10%</option>
                  <option value="0.15">15%</option>
                  <option value="0.20">20%</option>
                </select>

                <p className="mt-1 text-xs text-slate-400">
                  Your estimate of how much of the dataset may
                  contain unusual observations.
                </p>
              </div>
            )}
          </div>

          {/* Run Button */}
          <div className="mt-8 border-t border-slate-100 pt-6">
            <button
              type="button"
              onClick={runModel}
              disabled={
                running ||
                columns.length === 0 ||
                (selectedTask !== "clustering" &&
                  selectedTask !== "anomaly_detection" &&
                  !targetColumn) ||
                (selectedTask === "forecasting" &&
                  (!dateColumn || dateColumn === targetColumn))
              }
              className="rounded-lg bg-emerald-700 px-6 py-3 text-sm font-medium text-white transition hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-50"
            >
              {running
                ? "Running Model..."
                : "Run Machine Learning →"}
            </button>

            <p className="mt-3 text-xs text-slate-400">
              Model execution may take a few moments depending on
              dataset size and selected algorithm.
            </p>
          </div>
        </section>

        {/* Error */}
        {error && (
          <div className="mt-6 rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Results */}
        {result && (
          <section className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <h2 className="text-xl font-semibold">
                  Machine Learning Results
                </h2>

                <p className="mt-1 text-sm text-slate-500">
                  {TASKS.find(
                    (task) => task.id === selectedTask
                  )?.title}{" "}
                  completed for {dataset.filename}.
                </p>
              </div>

              <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-700">
                Completed
              </span>
            </div>

            {summaryItems.length > 0 && (
              <div className="mt-6 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                {summaryItems.map((item) => (
                  <div
                    key={item.label}
                    className="rounded-lg bg-slate-50 p-4"
                  >
                    <p className="text-sm text-slate-500">
                      {item.label}
                    </p>

                    <p className="mt-2 break-words text-xl font-bold">
                      {item.value}
                    </p>
                  </div>
                ))}
              </div>
            )}

            {/* Model Evaluation Metrics */}
            {resultObject &&
              typeof resultObject.metrics === "object" &&
              resultObject.metrics !== null &&
              !Array.isArray(resultObject.metrics) && (
                <div className="mt-6">
                  <h3 className="font-semibold">
                    Model Evaluation Metrics
                  </h3>

                  <div className="mt-4 grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                    {Object.entries(
                      resultObject.metrics as Record<
                        string,
                        unknown
                      >
                    ).map(([key, value]) => (
                      <div
                        key={key}
                        className="rounded-lg border border-slate-200 p-4"
                      >
                        <p className="text-sm text-slate-500">
                          {formatLabel(key)}
                        </p>

                        <p className="mt-2 text-xl font-bold">
                          {formatValue(value)}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

            <details className="mt-8 rounded-lg border border-slate-200 p-4">
              <summary className="cursor-pointer font-medium">
                View Complete Results
              </summary>

              <pre className="mt-4 max-h-[600px] overflow-auto rounded-lg bg-slate-950 p-4 text-xs text-green-300">
                {JSON.stringify(taskResult, null, 2)}
              </pre>
            </details>

            <p className="mt-5 text-xs text-slate-400">
              Results are based on the selected dataset and model
              configuration. Model performance should be evaluated
              against appropriate real-world data.
            </p>
          </section>
        )}
      </div>
    </main>
  );
}
