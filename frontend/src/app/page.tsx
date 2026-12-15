
"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type Dataset = {
  id: string;
  filename: string;
  file_format: string;
  size_bytes: number;
  created_at: string | null;
};

export default function Home() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [selectedDataset, setSelectedDataset] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    async function loadDatasets() {
      try {
        const response = await fetch(`${API_URL}/datasets`);

        if (!response.ok) {
          throw new Error("Could not load datasets.");
        }

        const data = await response.json();
        const loadedDatasets: Dataset[] = data.datasets || [];

        setDatasets(loadedDatasets);

        if (loadedDatasets.length > 0) {
          setSelectedDataset(loadedDatasets[0].id);
        }
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "Something went wrong."
        );
      } finally {
        setLoading(false);
      }
    }

    loadDatasets();
  }, []);

  const datasetRoute = (section?: string) => {
    if (!selectedDataset) return "/datasets";

    return section
      ? `/datasets/${selectedDataset}/${section}`
      : `/datasets/${selectedDataset}`;
  };

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">
      <aside className="fixed left-0 top-0 hidden h-screen w-64 border-r border-slate-200 bg-white p-6 md:block">
        <Link href="/" className="text-xl font-bold text-emerald-700">
          Decision Intelligence
        </Link>

        <p className="mb-10 mt-2 text-xs text-slate-400">
          DATA ANALYTICS PLATFORM
        </p>

        <nav className="space-y-2">
          <Link
            href="/"
            className="block rounded-lg bg-emerald-50 px-4 py-3 font-medium text-emerald-700"
          >
            Dashboard
          </Link>

          <Link
            href="/datasets"
            className="block rounded-lg px-4 py-3 text-slate-600 transition hover:bg-slate-50 hover:text-emerald-700"
          >
            Datasets
          </Link>

          <Link
            href={datasetRoute()}
            className="block rounded-lg px-4 py-3 text-slate-600 transition hover:bg-slate-50 hover:text-emerald-700"
          >
            Analytics
          </Link>

          <Link
            href={datasetRoute("ask")}
            className="block rounded-lg px-4 py-3 text-slate-600 transition hover:bg-slate-50 hover:text-emerald-700"
          >
            AI Analyst
          </Link>

          <Link
            href={datasetRoute("ml")}
            className="block rounded-lg px-4 py-3 text-slate-600 transition hover:bg-slate-50 hover:text-emerald-700"
          >
            Machine Learning
          </Link>

          <Link
            href={datasetRoute("decisions")}
            className="block rounded-lg px-4 py-3 text-slate-600 transition hover:bg-slate-50 hover:text-emerald-700"
          >
            Decisions
          </Link>

          <Link
            href={datasetRoute("sql")}
            className="block rounded-lg px-4 py-3 text-slate-600 transition hover:bg-slate-50 hover:text-emerald-700"
          >
            SQL Workspace
          </Link>
        </nav>
      </aside>

      <main className="p-6 md:ml-64 md:p-10">
        <header className="mb-10">
          <p className="text-sm text-slate-500">
            WORKSPACE / OVERVIEW
          </p>

          <h2 className="mt-2 text-3xl font-bold">
            Welcome to your workspace
          </h2>

          <p className="mt-2 text-slate-500">
            Your central hub for data analysis and intelligent decisions.
          </p>
        </header>

        <section className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">
          <div className="rounded-xl border border-slate-200 bg-white p-6">
            <p className="text-sm text-slate-500">Total Datasets</p>
            <h3 className="mt-3 text-3xl font-bold">
              {loading ? "..." : datasets.length}
            </h3>
            <p className="mt-2 text-xs text-slate-400">
              Datasets uploaded
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-6">
            <p className="text-sm text-slate-500">Analyses Completed</p>
            <h3 className="mt-3 text-3xl font-bold">—</h3>
            <p className="mt-2 text-xs text-slate-400">
              Analysis operations
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-6">
            <p className="text-sm text-slate-500">ML Models</p>
            <h3 className="mt-3 text-3xl font-bold">—</h3>
            <p className="mt-2 text-xs text-slate-400">
              Models trained
            </p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-6">
            <p className="text-sm text-slate-500">Reports Generated</p>
            <h3 className="mt-3 text-3xl font-bold">—</h3>
            <p className="mt-2 text-xs text-slate-400">
              Reports available
            </p>
          </div>
        </section>

        <section className="mt-10 rounded-xl border border-slate-200 bg-white p-8">
          <h3 className="text-xl font-semibold">
            Start with your data
          </h3>

          <p className="mt-2 text-sm text-slate-500">
            Upload a CSV or Excel dataset to begin exploring your data.
          </p>

          <Link
            href="/datasets"
            className="mt-6 inline-flex rounded-lg bg-emerald-700 px-6 py-3 text-sm font-medium text-white transition hover:bg-emerald-800"
          >
            + Upload Dataset
          </Link>
        </section>

        <section className="mt-10 rounded-xl border border-slate-200 bg-white p-8">
          <h3 className="text-xl font-semibold">
            Choose a dataset
          </h3>

          <p className="mt-2 text-sm text-slate-500">
            Select a dataset before opening its analytics and AI tools.
          </p>

          {error && (
            <p className="mt-4 text-sm text-red-600">{error}</p>
          )}

          {loading ? (
            <p className="mt-5 text-sm text-slate-500">
              Loading datasets...
            </p>
          ) : datasets.length === 0 ? (
            <div className="mt-5">
              <p className="text-sm text-slate-500">
                No datasets available yet.
              </p>

              <Link
                href="/datasets"
                className="mt-3 inline-block text-sm font-medium text-emerald-700 hover:underline"
              >
                Upload your first dataset
              </Link>
            </div>
          ) : (
            <>
              <select
                value={selectedDataset}
                onChange={(event) =>
                  setSelectedDataset(event.target.value)
                }
                className="mt-5 w-full rounded-lg border border-slate-200 bg-white px-4 py-3 text-sm outline-none focus:border-emerald-600 md:max-w-xl"
              >
                {datasets.map((dataset) => (
                  <option key={dataset.id} value={dataset.id}>
                    {dataset.filename}
                  </option>
                ))}
              </select>

              <div className="mt-5 flex flex-wrap gap-3">
                <Link
                  href={datasetRoute()}
                  className="rounded-lg bg-emerald-700 px-5 py-3 text-sm font-medium text-white hover:bg-emerald-800"
                >
                  Open Dataset
                </Link>

                <Link
                  href={datasetRoute("ask")}
                  className="rounded-lg border border-slate-200 px-5 py-3 text-sm font-medium hover:bg-slate-50"
                >
                  AI Analyst
                </Link>

                <Link
                  href={datasetRoute("ml")}
                  className="rounded-lg border border-slate-200 px-5 py-3 text-sm font-medium hover:bg-slate-50"
                >
                  Machine Learning
                </Link>

                <Link
                  href={datasetRoute("decisions")}
                  className="rounded-lg border border-slate-200 px-5 py-3 text-sm font-medium hover:bg-slate-50"
                >
                  Decision Tools
                </Link>

                <Link
                  href={datasetRoute("sql")}
                  className="rounded-lg border border-slate-200 px-5 py-3 text-sm font-medium hover:bg-slate-50"
                >
                  SQL Workspace
                </Link>
              </div>
            </>
          )}
        </section>

        <section className="mt-10">
          <h3 className="mb-5 text-xl font-semibold">
            Platform capabilities
          </h3>

          <div className="grid grid-cols-1 gap-5 md:grid-cols-2 xl:grid-cols-3">
            <div className="rounded-xl border border-slate-200 bg-white p-6">
              <h4 className="font-semibold">Data Quality</h4>
              <p className="mt-2 text-sm text-slate-500">
                Identify missing values, duplicates and data quality issues.
              </p>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-6">
              <h4 className="font-semibold">Exploratory Analysis</h4>
              <p className="mt-2 text-sm text-slate-500">
                Explore distributions, correlations and statistical insights.
              </p>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-6">
              <h4 className="font-semibold">AI Analyst</h4>
              <p className="mt-2 text-sm text-slate-500">
                Ask questions about your datasets using natural language.
              </p>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
