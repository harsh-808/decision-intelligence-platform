
"use client";

import { useEffect, useRef, useState } from "react";
import type { ChangeEvent } from "react";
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

export default function DatasetsPage() {
  const [datasets, setDatasets] = useState<Dataset[]>([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const fileInputRef = useRef<HTMLInputElement>(null);

  async function fetchDatasets() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(`${API_URL}/datasets`);

      if (!response.ok) {
        throw new Error("Could not retrieve datasets.");
      }

      const data = await response.json();
      setDatasets(data.datasets || []);
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Something went wrong."
      );
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    fetchDatasets();
  }, []);

  async function handleUpload(event: ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];

    if (!file) return;

    setUploading(true);
    setError("");
    setMessage("");

    const formData = new FormData();
    formData.append("file", file);

    try {
      const response = await fetch(`${API_URL}/datasets`, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Upload failed.");
      }

      setMessage("Dataset uploaded successfully!");
      await fetchDatasets();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Upload failed."
      );
    } finally {
      setUploading(false);

      if (fileInputRef.current) {
        fileInputRef.current.value = "";
      }
    }
  }

  async function handleDelete(datasetId: string) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this dataset?"
    );

    if (!confirmed) return;

    setError("");
    setMessage("");

    try {
      const response = await fetch(
        `${API_URL}/datasets/${datasetId}`,
        { method: "DELETE" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Could not delete dataset.");
      }

      setMessage("Dataset deleted successfully!");
      await fetchDatasets();
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Delete failed."
      );
    }
  }

  function formatFileSize(bytes: number) {
    if (bytes < 1024) return `${bytes} B`;

    if (bytes < 1024 * 1024) {
      return `${(bytes / 1024).toFixed(1)} KB`;
    }

    return `${(bytes / (1024 * 1024)).toFixed(2)} MB`;
  }

  return (
    <main className="min-h-screen bg-slate-50 p-6 text-slate-900 md:p-10">
      <div className="mx-auto max-w-6xl">
        <div className="mb-8">
          <p className="text-sm text-slate-500">
            WORKSPACE / DATASETS
          </p>

          <h1 className="mt-2 text-3xl font-bold">
            Datasets
          </h1>

          <p className="mt-2 text-slate-500">
            Upload, manage and organize your datasets.
          </p>
        </div>

        {/* Upload Dataset */}
        <section className="mb-8 rounded-xl border border-slate-200 bg-white p-6">
          <h2 className="text-xl font-semibold">
            Upload a dataset
          </h2>

          <p className="mt-2 text-sm text-slate-500">
            Supported formats: CSV and Excel (.xlsx). Maximum file size: 10 MB.
          </p>

          <input
            ref={fileInputRef}
            type="file"
            accept=".csv,.xlsx"
            className="hidden"
            disabled={uploading}
            onChange={handleUpload}
          />

          <button
            type="button"
            onClick={() => fileInputRef.current?.click()}
            disabled={uploading}
            className="mt-5 inline-flex items-center rounded-lg bg-emerald-700 px-6 py-3 text-sm font-medium text-white transition hover:bg-emerald-800 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {uploading ? "Uploading..." : "+ Choose Dataset"}
          </button>
        </section>

        {/* Messages */}
        {message && (
          <div className="mb-5 rounded-lg bg-emerald-50 p-4 text-sm text-emerald-800">
            {message}
          </div>
        )}

        {error && (
          <div className="mb-5 rounded-lg bg-red-50 p-4 text-sm text-red-700">
            {error}
          </div>
        )}

        {/* Dataset List */}
        <section className="rounded-xl border border-slate-200 bg-white p-6">
          <div className="mb-6 flex items-center justify-between">
            <div>
              <h2 className="text-xl font-semibold">
                Your datasets
              </h2>

              <p className="mt-1 text-sm text-slate-500">
                {datasets.length} dataset(s) stored
              </p>
            </div>

            <button
              type="button"
              onClick={fetchDatasets}
              disabled={loading}
              className="rounded-lg border border-slate-200 px-4 py-2 text-sm hover:bg-slate-50 disabled:opacity-50"
            >
              Refresh
            </button>
          </div>

          {loading ? (
            <p className="py-8 text-center text-slate-500">
              Loading datasets...
            </p>
          ) : datasets.length === 0 ? (
            <p className="py-8 text-center text-slate-500">
              No datasets found. Upload your first CSV or Excel file.
            </p>
          ) : (
            <div className="overflow-x-auto">
              <table className="w-full text-left text-sm">
                <thead>
                  <tr className="border-b border-slate-200 text-slate-500">
                    <th className="px-3 py-4 font-medium">Filename</th>
                    <th className="px-3 py-4 font-medium">Format</th>
                    <th className="px-3 py-4 font-medium">Size</th>
                    <th className="px-3 py-4 font-medium">Action</th>
                  </tr>
                </thead>

                <tbody>
                  {datasets.map((dataset) => (
                    <tr
                      key={dataset.id}
                      className="border-b border-slate-100 last:border-0"
                    >
                      <td className="px-3 py-4 font-medium">
                        <Link
                          href={`/datasets/${dataset.id}`}
                          className="text-emerald-700 hover:underline"
                        >
                          {dataset.filename}
                        </Link>
                      </td>

                      <td className="px-3 py-4 uppercase text-slate-500">
                        {dataset.file_format}
                      </td>

                      <td className="px-3 py-4 text-slate-500">
                        {formatFileSize(dataset.size_bytes)}
                      </td>

                      <td className="px-3 py-4">
                        <button
                          type="button"
                          onClick={() => handleDelete(dataset.id)}
                          className="rounded-md px-3 py-2 text-red-600 hover:bg-red-50"
                        >
                          Delete
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
