
"use client";

import { useState } from "react";
import { useParams } from "next/navigation";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000";

type SQLResult = {
  status: string;
  columns: string[];
  rows: unknown[][];
  returned_rows: number;
  truncated: boolean;
  execution_time_ms: number;
};

const examples = [
  {
    label: "View all rows",
    query: "SELECT * FROM dataset LIMIT 10",
  },
  {
    label: "Department salary",
    query:
      "SELECT Department, AVG(Salary) AS average_salary FROM dataset GROUP BY Department",
  },
  {
    label: "Highest salaries",
    query:
      "SELECT * FROM dataset ORDER BY Salary DESC LIMIT 5",
  },
  {
    label: "Count departments",
    query:
      "SELECT Department, COUNT(*) AS employee_count FROM dataset GROUP BY Department",
  },
];

export default function SQLAnalyticsPage() {
  const params = useParams();
  const id = params.id as string;

  console.log("SQL Dataset ID:", id);
  console.log("SQL API URL:", `${API_URL}/datasets/${id}/sql`);

  const [query, setQuery] = useState(examples[0].query);
  const [result, setResult] = useState<SQLResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function executeQuery() {
    if (!query.trim()) {
      setError("Please enter a SQL query.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        `${API_URL}/datasets/${id}/sql`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({ query }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "SQL execution failed.");
      }

      setResult(data.sql_result);
    } catch (err) {
      setError(
        err instanceof Error
          ? err.message
          : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }

  function formatValue(value: unknown) {
    if (value === null || value === undefined) {
      return "NULL";
    }

    if (typeof value === "object") {
      return JSON.stringify(value);
    }

    return String(value);
  }

  return (
    <main className="min-h-screen bg-slate-50 p-6 text-slate-900 md:p-10">
      <div className="mx-auto max-w-6xl">

        <a
          href={`/datasets/${id}`}
          className="text-sm text-emerald-700 hover:underline"
        >
          ← Back to Dataset
        </a>

        <div className="mt-6">
          <p className="text-sm text-slate-500">
            WORKSPACE / DATASETS / SQL ANALYTICS
          </p>

          <h1 className="mt-2 text-3xl font-bold">
            SQL Analytics
          </h1>

          <p className="mt-2 text-slate-500">
            Query your uploaded dataset using SQL powered by DuckDB.
          </p>
        </div>

        {/* Query Editor */}
        <section className="mt-8 rounded-xl border border-slate-200 bg-white p-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-xl font-semibold">
              SQL Query Editor
            </h2>

            <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-700">
              DuckDB
            </span>
          </div>

          <p className="mt-2 text-sm text-slate-500">
            Your uploaded dataset is available as a SQL table named
            {" "}<strong>dataset</strong>.
          </p>

          <textarea
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            spellCheck={false}
            placeholder="Write your SQL query here..."
            className="mt-5 min-h-48 w-full resize-y rounded-lg border border-slate-300 bg-slate-950 p-5 font-mono text-sm leading-7 text-green-300 outline-none focus:border-emerald-500"
          />

          <div className="mt-5 flex flex-wrap items-center justify-between gap-4">
            <p className="text-xs text-slate-500">
              Only SELECT and WITH queries are supported.
            </p>

            <button
              onClick={executeQuery}
              disabled={loading}
              className="rounded-lg bg-emerald-700 px-6 py-3 text-sm font-semibold text-white transition hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? "Executing Query..." : "▶ Run Query"}
            </button>
          </div>
        </section>

        {/* Example Queries */}
        <section className="mt-6 rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="text-lg font-semibold">
            Example Queries
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Select an example to load it into the editor.
          </p>

          <div className="mt-4 flex flex-wrap gap-3">
            {examples.map((example) => (
              <button
                key={example.label}
                onClick={() => {
                  setQuery(example.query);
                  setError("");
                }}
                className="rounded-lg border border-slate-200 px-4 py-2 text-sm font-medium transition hover:border-emerald-500 hover:bg-emerald-50"
              >
                {example.label}
              </button>
            ))}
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
              <h2 className="text-xl font-semibold">
                Query Results
              </h2>

              <span className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-medium text-emerald-700">
                {result.status}
              </span>
            </div>

            {/* Result Statistics */}
            <div className="mt-5 grid gap-4 sm:grid-cols-3">
              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">
                  Returned Rows
                </p>
                <p className="mt-1 text-2xl font-bold">
                  {result.returned_rows}
                </p>
              </div>

              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">
                  Columns
                </p>
                <p className="mt-1 text-2xl font-bold">
                  {result.columns.length}
                </p>
              </div>

              <div className="rounded-lg bg-slate-50 p-4">
                <p className="text-sm text-slate-500">
                  Execution Time
                </p>
                <p className="mt-1 text-2xl font-bold">
                  {result.execution_time_ms} ms
                </p>
              </div>
            </div>

            {result.truncated && (
              <p className="mt-5 rounded-lg bg-amber-50 p-3 text-sm text-amber-800">
                Results were limited to 1,000 rows.
              </p>
            )}

            {/* Results Table */}
            <h3 className="mt-8 font-semibold">
              Result Table
            </h3>

            <div className="mt-4 overflow-x-auto rounded-lg border border-slate-200">
              <table className="w-full text-left text-sm">
                <thead className="bg-slate-50">
                  <tr>
                    {result.columns.map((column) => (
                      <th
                        key={column}
                        className="whitespace-nowrap px-4 py-3 font-semibold"
                      >
                        {column}
                      </th>
                    ))}
                  </tr>
                </thead>

                <tbody>
                  {result.rows.map((row, rowIndex) => (
                    <tr
                      key={rowIndex}
                      className="border-t border-slate-100 hover:bg-slate-50"
                    >
                      {row.map((value, columnIndex) => (
                        <td
                          key={columnIndex}
                          className="whitespace-nowrap px-4 py-3"
                        >
                          {formatValue(value)}
                        </td>
                      ))}
                    </tr>
                  ))}

                  {result.rows.length === 0 && (
                    <tr>
                      <td
                        colSpan={Math.max(result.columns.length, 1)}
                        className="px-4 py-8 text-center text-slate-500"
                      >
                        The query returned no rows.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>

            <p className="mt-4 text-sm text-slate-500">
              Displaying {result.returned_rows} returned rows.
            </p>
          </section>
        )}

      </div>
    </main>
  );
}
