
"use client";

import { useParams } from "next/navigation";
import { useState } from "react";
import Link from "next/link";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8001";

type ApiResult = Record<string, any>;

export default function DecisionIntelligencePage() {
  const params = useParams();
  const datasetId = params.id as string;

  const [profits, setProfits] = useState({
    productA: "40",
    productB: "30",
  });

  const [resources, setResources] = useState({
    labour: "100",
    material: "80",
  });

  const [usage, setUsage] = useState({
    labourA: "2",
    labourB: "1",
    materialA: "1",
    materialB: "2",
  });

  const [resourceChanges, setResourceChanges] = useState({
    labour: "120",
    material: "80",
  });

  const [optimizationResult, setOptimizationResult] =
    useState<ApiResult | null>(null);

  const [whatIfResult, setWhatIfResult] =
    useState<ApiResult | null>(null);

  const [recommendationsResult, setRecommendationsResult] =
    useState<ApiResult | null>(null);

  const [loading, setLoading] = useState("");
  const [error, setError] = useState("");

  const [successMessage, setSuccessMessage] = useState("");

  const optimizationPayload = {
    profits: {
      Product_A: Number(profits.productA),
      Product_B: Number(profits.productB),
    },
    resource_constraints: {
      Labour: {
        limit: Number(resources.labour),
        usage: {
          Product_A: Number(usage.labourA),
          Product_B: Number(usage.labourB),
        },
      },
      Material: {
        limit: Number(resources.material),
        usage: {
          Product_A: Number(usage.materialA),
          Product_B: Number(usage.materialB),
        },
      },
    },
  };

  async function callApi(endpoint: string, body: ApiResult) {
    const response = await fetch(
      `${API_URL}/datasets/${datasetId}/${endpoint}`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(body),
      }
    );

    const data = await response.json();

    if (!response.ok) {
      throw new Error(
        data.detail || "Something went wrong while processing the request."
      );
    }

    return data;
  }

  async function runOptimization() {
    setLoading("optimization");
    setError("");
    setSuccessMessage("");
    setWhatIfResult(null);
    setRecommendationsResult(null);

    try {
      const result = await callApi(
        "optimize",
        optimizationPayload
      );

      setOptimizationResult(result.optimization_result);

      setSuccessMessage("Production optimization completed.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Optimization failed."
      );
    } finally {
      setLoading("");
    }
  }

  async function runWhatIfAnalysis() {
    if (!optimizationResult) {
      setError("Run production optimization first.");
      return;
    }

    setLoading("whatif");
    setError("");
    setSuccessMessage("");
    setRecommendationsResult(null);

    try {
      const result = await callApi("what-if", {
        ...optimizationPayload,
        resource_changes: {
          Labour: Number(resourceChanges.labour),
          Material: Number(resourceChanges.material),
        },
      });

      setWhatIfResult(result.what_if_result);

      setSuccessMessage("What-if analysis completed.");
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "What-if analysis failed."
      );
    } finally {
      setLoading("");
    }
  }

  async function generateRecommendations() {
    if (!optimizationResult) {
      setError("Run production optimization first.");
      return;
    }

    setLoading("recommendations");
    setError("");
    setSuccessMessage("");

    try {
      const result = await callApi("recommendations", {
        optimization_result: optimizationResult,
        what_if_result: whatIfResult,
      });

      setRecommendationsResult(
        result.recommendations_result
      );

      setSuccessMessage("Business recommendations generated.");
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Recommendation generation failed."
      );
    } finally {
      setLoading("");
    }
  }

  function updateNumber(
    setter: React.Dispatch<React.SetStateAction<any>>,
    field: string,
    value: string
  ) {
    setter((previous: any) => ({
      ...previous,
      [field]: value,
    }));
  }

  const inputClass =
    "mt-1 w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm text-slate-900 outline-none focus:border-emerald-500 focus:ring-2 focus:ring-emerald-100";

  const labelClass = "text-sm font-medium text-slate-700";

  const cardClass =
    "rounded-xl border border-slate-200 bg-white p-5 shadow-sm";

  const formatValue = (value: unknown) => {
    if (typeof value === "number") {
      return value.toLocaleString();
    }
    return String(value ?? "-");
  };

  return (
    <div className="min-h-screen bg-slate-50 p-5 md:p-8">
      <div className="mx-auto max-w-6xl space-y-7">

        {/* Header */}
        <div>
          <Link
            href={`/datasets/${datasetId}`}
            className="text-sm text-emerald-700 hover:underline"
          >
            ← Back to Dataset
          </Link>

          <div className="mt-4">
            <p className="text-sm font-medium text-emerald-700">
              DECISION INTELLIGENCE
            </p>

            <h1 className="mt-1 text-3xl font-bold text-slate-900">
              Business Decision Lab
            </h1>

            <p className="mt-2 text-sm text-slate-500">
              Optimize resources, explore alternative scenarios,
              and generate actionable business recommendations.
            </p>
          </div>
        </div>

        {/* Notifications */}
        {error && (
          <div className="rounded-lg border border-red-200 bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {successMessage && (
          <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-800">
            {successMessage}
          </div>
        )}

        {/* Optimization Inputs */}
        <section className={cardClass}>
          <div className="mb-5">
            <h2 className="text-xl font-semibold text-slate-900">
              1. Production Optimization
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Define product profits and available resources.
            </p>
          </div>

          <h3 className="mb-3 font-medium text-slate-800">
            Product Profit per Unit
          </h3>

          <div className="grid gap-4 md:grid-cols-2">
            <label className={labelClass}>
              Product A Profit
              <input
                type="number"
                min="0"
                className={inputClass}
                value={profits.productA}
                onChange={(e) =>
                  updateNumber(setProfits, "productA", e.target.value)
                }
              />
            </label>

            <label className={labelClass}>
              Product B Profit
              <input
                type="number"
                min="0"
                className={inputClass}
                value={profits.productB}
                onChange={(e) =>
                  updateNumber(setProfits, "productB", e.target.value)
                }
              />
            </label>
          </div>

          <h3 className="mb-3 mt-6 font-medium text-slate-800">
            Available Resources
          </h3>

          <div className="grid gap-4 md:grid-cols-2">
            <label className={labelClass}>
              Labour Capacity
              <input
                type="number"
                min="0"
                className={inputClass}
                value={resources.labour}
                onChange={(e) =>
                  updateNumber(setResources, "labour", e.target.value)
                }
              />
            </label>

            <label className={labelClass}>
              Material Capacity
              <input
                type="number"
                min="0"
                className={inputClass}
                value={resources.material}
                onChange={(e) =>
                  updateNumber(setResources, "material", e.target.value)
                }
              />
            </label>
          </div>

          <h3 className="mb-3 mt-6 font-medium text-slate-800">
            Resource Usage per Product
          </h3>

          <div className="grid gap-4 md:grid-cols-2">
            <label className={labelClass}>
              Labour used by Product A
              <input
                type="number"
                min="0"
                className={inputClass}
                value={usage.labourA}
                onChange={(e) =>
                  updateNumber(setUsage, "labourA", e.target.value)
                }
              />
            </label>

            <label className={labelClass}>
              Labour used by Product B
              <input
                type="number"
                min="0"
                className={inputClass}
                value={usage.labourB}
                onChange={(e) =>
                  updateNumber(setUsage, "labourB", e.target.value)
                }
              />
            </label>

            <label className={labelClass}>
              Material used by Product A
              <input
                type="number"
                min="0"
                className={inputClass}
                value={usage.materialA}
                onChange={(e) =>
                  updateNumber(setUsage, "materialA", e.target.value)
                }
              />
            </label>

            <label className={labelClass}>
              Material used by Product B
              <input
                type="number"
                min="0"
                className={inputClass}
                value={usage.materialB}
                onChange={(e) =>
                  updateNumber(setUsage, "materialB", e.target.value)
                }
              />
            </label>
          </div>

          <button
            onClick={runOptimization}
            disabled={loading !== ""}
            className="mt-6 rounded-lg bg-emerald-700 px-5 py-3 text-sm font-semibold text-white hover:bg-emerald-800 disabled:opacity-50"
          >
            {loading === "optimization"
              ? "Optimizing..."
              : "Run Production Optimization"}
          </button>
        </section>

        {/* Optimization Results */}
        {optimizationResult && (
          <section className={cardClass}>
            <h2 className="text-xl font-semibold text-slate-900">
              Optimization Results
            </h2>

            <div className="mt-4 rounded-xl bg-emerald-50 p-5">
              <p className="text-sm text-emerald-800">
                Maximum Achievable Profit
              </p>
              <p className="mt-1 text-3xl font-bold text-emerald-800">
                {formatValue(optimizationResult.maximum_profit)}
              </p>
            </div>

            <div className="mt-5 grid gap-4 md:grid-cols-2">
              {Object.entries(
                optimizationResult.production_plan || {}
              ).map(([product, quantity]) => (
                <div
                  key={product}
                  className="rounded-lg border border-slate-200 p-4"
                >
                  <p className="text-sm text-slate-500">
                    {product.replace("_", " ")}
                  </p>
                  <p className="mt-1 text-2xl font-semibold text-slate-900">
                    {formatValue(quantity)} units
                  </p>
                </div>
              ))}
            </div>

            <h3 className="mb-3 mt-6 font-medium text-slate-800">
              Resource Utilization
            </h3>

            <div className="space-y-3">
              {Object.entries(
                optimizationResult.resource_usage || {}
              ).map(([resource, used]) => (
                <div
                  key={resource}
                  className="flex items-center justify-between rounded-lg bg-slate-50 p-3"
                >
                  <span className="text-sm text-slate-700">
                    {resource}
                  </span>
                  <span className="text-sm font-semibold text-slate-900">
                    Used: {formatValue(used)} / Remaining:{" "}
                    {formatValue(
                      optimizationResult.remaining_resources?.[resource]
                    )}
                  </span>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* What-if Analysis */}
        <section className={cardClass}>
          <div>
            <h2 className="text-xl font-semibold text-slate-900">
              2. What-if Analysis
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Change resource availability and compare the new
              production plan with the original.
            </p>
          </div>

          <div className="mt-5 grid gap-4 md:grid-cols-2">
            <label className={labelClass}>
              Modified Labour Capacity
              <input
                type="number"
                min="0"
                className={inputClass}
                value={resourceChanges.labour}
                onChange={(e) =>
                  updateNumber(
                    setResourceChanges,
                    "labour",
                    e.target.value
                  )
                }
              />
            </label>

            <label className={labelClass}>
              Modified Material Capacity
              <input
                type="number"
                min="0"
                className={inputClass}
                value={resourceChanges.material}
                onChange={(e) =>
                  updateNumber(
                    setResourceChanges,
                    "material",
                    e.target.value
                  )
                }
              />
            </label>
          </div>

          <button
            onClick={runWhatIfAnalysis}
            disabled={loading !== "" || !optimizationResult}
            className="mt-6 rounded-lg bg-blue-700 px-5 py-3 text-sm font-semibold text-white hover:bg-blue-800 disabled:opacity-50"
          >
            {loading === "whatif"
              ? "Analyzing..."
              : "Run What-if Analysis"}
          </button>

          {!optimizationResult && (
            <p className="mt-3 text-xs text-slate-500">
              Run Production Optimization first.
            </p>
          )}
        </section>

        {/* What-if Results */}
        {whatIfResult?.comparison && (
          <section className={cardClass}>
            <h2 className="text-xl font-semibold text-slate-900">
              What-if Comparison
            </h2>

            <div className="mt-5 grid gap-4 md:grid-cols-3">
              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">
                  Original Profit
                </p>
                <p className="mt-1 text-2xl font-bold text-slate-900">
                  {formatValue(
                    whatIfResult.comparison.original_profit
                  )}
                </p>
              </div>

              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">
                  Modified Profit
                </p>
                <p className="mt-1 text-2xl font-bold text-slate-900">
                  {formatValue(
                    whatIfResult.comparison.modified_profit
                  )}
                </p>
              </div>

              <div className="rounded-lg bg-emerald-50 p-4">
                <p className="text-sm text-emerald-800">
                  Profit Difference
                </p>
                <p className="mt-1 text-2xl font-bold text-emerald-800">
                  {Number(
                    whatIfResult.comparison.profit_difference
                  ) > 0
                    ? "+"
                    : ""}
                  {formatValue(
                    whatIfResult.comparison.profit_difference
                  )}
                </p>
              </div>
            </div>

            <h3 className="mb-3 mt-6 font-medium text-slate-800">
              Production Changes
            </h3>

            <div className="space-y-3">
              {Object.entries(
                whatIfResult.comparison.production_changes || {}
              ).map(([product, changes]: [string, any]) => (
                <div
                  key={product}
                  className="flex items-center justify-between rounded-lg border border-slate-200 p-4"
                >
                  <div>
                    <p className="font-medium text-slate-900">
                      {product.replace("_", " ")}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      {formatValue(changes.original_quantity)} →{" "}
                      {formatValue(changes.modified_quantity)}
                    </p>
                  </div>

                  <span
                    className={`font-semibold ${
                      changes.difference > 0
                        ? "text-emerald-700"
                        : changes.difference < 0
                        ? "text-red-600"
                        : "text-slate-600"
                    }`}
                  >
                    {changes.difference > 0 ? "+" : ""}
                    {formatValue(changes.difference)}
                  </span>
                </div>
              ))}
            </div>
          </section>
        )}

        {/* Recommendations */}
        <section className={cardClass}>
          <div>
            <h2 className="text-xl font-semibold text-slate-900">
              3. Business Recommendations
            </h2>
            <p className="mt-1 text-sm text-slate-500">
              Generate business suggestions using your optimization
              and What-if Analysis results.
            </p>
          </div>

          <button
            onClick={generateRecommendations}
            disabled={loading !== "" || !optimizationResult}
            className="mt-5 rounded-lg bg-slate-900 px-5 py-3 text-sm font-semibold text-white hover:bg-slate-800 disabled:opacity-50"
          >
            {loading === "recommendations"
              ? "Generating..."
              : "Generate Recommendations"}
          </button>

          {recommendationsResult && (
            <div className="mt-6 space-y-4">
              <p className="text-sm font-medium text-slate-700">
                {recommendationsResult.total_recommendations} recommendations
                generated
              </p>

              {recommendationsResult.recommendations?.map(
                (recommendation: any, index: number) => (
                  <div
                    key={index}
                    className="rounded-lg border border-slate-200 p-4"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <h3 className="font-semibold text-slate-900">
                        {recommendation.title}
                      </h3>

                      <span
                        className={`rounded-full px-3 py-1 text-xs font-medium ${
                          recommendation.priority === "high"
                            ? "bg-red-50 text-red-700"
                            : recommendation.priority === "medium"
                            ? "bg-amber-50 text-amber-700"
                            : "bg-slate-100 text-slate-600"
                        }`}
                      >
                        {recommendation.priority} priority
                      </span>
                    </div>

                    <p className="mt-2 text-sm leading-6 text-slate-600">
                      {recommendation.description}
                    </p>

                    <p className="mt-3 text-xs uppercase tracking-wide text-slate-400">
                      {recommendation.category}
                    </p>
                  </div>
                )
              )}
            </div>
          )}
        </section>

      </div>
    </div>
  );
}
