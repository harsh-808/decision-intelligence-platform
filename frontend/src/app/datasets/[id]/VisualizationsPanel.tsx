
"use client";

import { useState } from "react";
import dynamic from "next/dynamic";
import type { Data, Layout, Config } from "plotly.js";


const Plot = dynamic(() => import("react-plotly.js"), {
  ssr: false,
  loading: () => (
    <p className="p-4 text-sm text-slate-500">
      Loading chart...
    </p>
  ),
});

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type Chart = {
  chart_type: string;
  title: string;
  column: string;
  figure: {
    data: Data[];
    layout: Partial<Layout>;
  };
};

type Props = {
  datasetId: string;
};

export default function VisualizationsPanel({ datasetId }: Props) {
  const [charts, setCharts] = useState<Chart[]>([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [generated, setGenerated] = useState(false);

  async function generateVisualizations() {
    setLoading(true);
    setError("");
    setCharts([]);

    try {
      const response = await fetch(
        `${API_URL}/datasets/${datasetId}/visualizations`,
        { method: "POST" }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.detail || "Could not generate visualizations."
        );
      }

      const report =
        result.visualizations ??
        result.visualization_report ??
        result;

      if (!Array.isArray(report.charts)) {
        throw new Error(
          "The API response does not contain a charts array."
        );
      }

      setCharts(report.charts);
      setGenerated(true);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="text-xl font-semibold">
            Data Visualizations
          </h2>
          <p className="mt-2 text-sm text-slate-500">
            Explore your dataset through interactive charts.
          </p>
        </div>

        <button
          onClick={generateVisualizations}
          disabled={loading}
          className="rounded-lg bg-emerald-700 px-5 py-2.5 text-sm font-medium text-white transition hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {loading
            ? "Generating..."
            : generated
              ? "Regenerate Charts"
              : "Generate Visualizations"}
        </button>
      </div>

      {error && (
        <div className="mt-5 rounded-lg bg-red-50 p-4 text-sm text-red-700">
          {error}
        </div>
      )}

      {loading && (
        <p className="mt-6 text-sm text-slate-500">
          Generating charts. Please wait...
        </p>
      )}

      {!loading && charts.length > 0 && (
        <>
          <p className="mt-6 text-sm font-medium text-emerald-700">
            Successfully generated {charts.length} charts.
          </p>

          <div className="mt-5 grid gap-6">
            {charts.map((chart, index) => (
              <div
                key={`${chart.column}-${index}`}
                className="overflow-hidden rounded-xl border border-slate-200 p-4"
              >
                <h3 className="font-semibold">{chart.title}</h3>

                <p className="mt-1 text-xs capitalize text-slate-500">
                  {chart.chart_type.replaceAll("_", " ")} · {chart.column}
                </p>

                <div className="mt-4 w-full overflow-hidden">
                  <Plot
                    data={chart.figure.data}
                    layout={{
                      ...chart.figure.layout,
                      autosize: true,
                    }}
                    config={{
                      responsive: true,
                      displaylogo: false,
                    } as Partial<Config>}
                    useResizeHandler
                    style={{
                      width: "100%",
                      height: "420px",
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </>
      )}

      {!loading && generated && charts.length === 0 && !error && (
        <p className="mt-6 text-sm text-slate-500">
          No charts were generated for this dataset.
        </p>
      )}
    </section>
  );
}
