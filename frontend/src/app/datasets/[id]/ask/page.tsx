
"use client";

import { FormEvent, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";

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

type AnalystResponse = {
  dataset_id: string;
  filename: string;
  question: string;
  generated_sql: string;
  sql_result: SQLResult;
  explanation: string;
};

const exampleQuestions = [
  "Which department has the highest average salary?",
  "What is the total salary across all departments?",
  "How many employees are in each department?",
  "Show the top 5 highest-paid employees.",
];

export default function AIAnalystPage() {
  const params = useParams<{ id: string }>();
  const id = params.id;

  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<AnalystResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleAsk(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();

    if (!question.trim()) {
      setError("Please enter a question.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(
        `${API_URL}/datasets/${id}/ask`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            question: question.trim(),
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          typeof data.detail === "string"
            ? data.detail
            : "Unable to process your question."
        );
      }

      setResult(data);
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

  return (
    <main className="min-h-screen bg-slate-950 px-5 py-8 text-slate-100 md:px-10">
      <div className="mx-auto max-w-6xl">

        <Link
          href={`/datasets/${id}`}
          className="text-sm text-slate-400 hover:text-white"
        >
          ← Back to Dataset
        </Link>

        <div className="mb-8 mt-6">
          <p className="mb-2 text-sm font-medium text-emerald-400">
            AI-POWERED ANALYTICS
          </p>

          <h1 className="text-3xl font-bold">
            AI Data Analyst
          </h1>

          <p className="mt-2 text-slate-400">
            Ask questions about your dataset using natural language.
            Get SQL queries, results, and AI-generated explanations.
          </p>
        </div>

        <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
          <form onSubmit={handleAsk}>
            <label
              htmlFor="question"
              className="mb-3 block text-sm font-medium"
            >
              What would you like to know about your data?
            </label>

            <textarea
              id="question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              placeholder="Example: Which department has the highest average salary?"
              rows={3}
              className="w-full resize-y rounded-lg border border-slate-700 bg-slate-950 p-4 text-sm outline-none transition focus:border-emerald-500"
            />

            <div className="mt-4 flex flex-wrap items-center justify-between gap-3">
              <p className="text-xs text-slate-500">
                Your question is converted into a read-only SQL query.
              </p>

              <button
                type="submit"
                disabled={loading || !question.trim()}
                className="rounded-lg bg-emerald-600 px-6 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {loading ? "Analyzing..." : "Ask AI Analyst →"}
              </button>
            </div>
          </form>

          <div className="mt-6">
            <p className="mb-3 text-xs font-medium uppercase tracking-wider text-slate-500">
              Try an example
            </p>

            <div className="flex flex-wrap gap-2">
              {exampleQuestions.map((example) => (
                <button
                  key={example}
                  type="button"
                  onClick={() => setQuestion(example)}
                  className="rounded-full border border-slate-700 px-3 py-2 text-xs text-slate-300 transition hover:border-emerald-500 hover:text-emerald-400"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>
        </section>

        {error && (
          <div className="mt-6 rounded-lg border border-red-800 bg-red-950/40 p-4 text-sm text-red-300">
            {error}
          </div>
        )}

        {loading && (
          <div className="mt-8 rounded-xl border border-slate-800 bg-slate-900 p-8 text-center">
            <p className="text-emerald-400">
              Analyzing your dataset...
            </p>
            <p className="mt-2 text-sm text-slate-400">
              Generating SQL, executing the query, and preparing an explanation.
            </p>
          </div>
        )}

        {result && (
          <div className="mt-8 space-y-6">

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <h2 className="mb-3 text-lg font-semibold">
                AI Explanation
              </h2>

              <p className="whitespace-pre-wrap leading-7 text-slate-300">
                {result.explanation}
              </p>
            </section>

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <h2 className="mb-3 text-lg font-semibold">
                Generated SQL
              </h2>

              <pre className="overflow-x-auto rounded-lg bg-slate-950 p-4 text-sm leading-6 text-emerald-300">
                <code>{result.generated_sql}</code>
              </pre>
            </section>

            <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">
              <div className="mb-5 flex flex-wrap items-center justify-between gap-3">
                <h2 className="text-lg font-semibold">
                  Query Results
                </h2>

                <div className="flex flex-wrap gap-4 text-xs text-slate-400">
                  <span>
                    Rows: {result.sql_result.returned_rows}
                  </span>
                  <span>
                    Time: {result.sql_result.execution_time_ms} ms
                  </span>
                  {result.sql_result.truncated && (
                    <span className="text-amber-400">
                      Results truncated
                    </span>
                  )}
                </div>
              </div>

              {result.sql_result.rows.length > 0 ? (
                <div className="overflow-x-auto">
                  <table className="w-full border-collapse text-left text-sm">
                    <thead>
                      <tr className="border-b border-slate-700">
                        {result.sql_result.columns.map((column) => (
                          <th
                            key={column}
                            className="px-4 py-3 font-semibold text-emerald-400"
                          >
                            {column}
                          </th>
                        ))}
                      </tr>
                    </thead>

                    <tbody>
                      {result.sql_result.rows.map((row, rowIndex) => (
                        <tr
                          key={rowIndex}
                          className="border-b border-slate-800 hover:bg-slate-800/50"
                        >
                          {row.map((value, columnIndex) => (
                            <td
                              key={columnIndex}
                              className="px-4 py-3 text-slate-300"
                            >
                              {value === null || value === undefined
                                ? "—"
                                : String(value)}
                            </td>
                          ))}
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              ) : (
                <p className="text-sm text-slate-400">
                  No matching records were found.
                </p>
              )}
            </section>
          </div>
        )}
      </div>
    </main>
  );
}

