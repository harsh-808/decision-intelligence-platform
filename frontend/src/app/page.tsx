
export default function Home() {
  return (
    <div className="min-h-screen bg-slate-50 text-slate-900">

      {/* Sidebar */}
      <aside className="fixed left-0 top-0 hidden h-screen w-64 border-r border-slate-200 bg-white p-6 md:block">
        <h1 className="text-xl font-bold text-emerald-700">
          Decision Intelligence
        </h1>

        <p className="mb-10 mt-2 text-xs text-slate-400">
          DATA ANALYTICS PLATFORM
        </p>

        <nav className="space-y-2">
          <div className="rounded-lg bg-emerald-50 px-4 py-3 font-medium text-emerald-700">
            Dashboard
          </div>

          <div className="rounded-lg px-4 py-3 text-slate-600">
            Datasets
          </div>

          <div className="rounded-lg px-4 py-3 text-slate-600">
            Analytics
          </div>

          <div className="rounded-lg px-4 py-3 text-slate-600">
            AI Analyst
          </div>

          <div className="rounded-lg px-4 py-3 text-slate-600">
            Machine Learning
          </div>

          <div className="rounded-lg px-4 py-3 text-slate-600">
            Reports
          </div>
        </nav>
      </aside>

      {/* Main Content */}
      <main className="p-6 md:ml-64 md:p-10">

        {/* Header */}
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

        {/* Statistics */}
        <section className="grid grid-cols-1 gap-5 sm:grid-cols-2 xl:grid-cols-4">

          <div className="rounded-xl border border-slate-200 bg-white p-6">
            <p className="text-sm text-slate-500">Total Datasets</p>
            <h3 className="mt-3 text-3xl font-bold">0</h3>
            <p className="mt-2 text-xs text-slate-400">Datasets uploaded</p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-6">
            <p className="text-sm text-slate-500">Analyses Completed</p>
            <h3 className="mt-3 text-3xl font-bold">0</h3>
            <p className="mt-2 text-xs text-slate-400">Analysis operations</p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-6">
            <p className="text-sm text-slate-500">ML Models</p>
            <h3 className="mt-3 text-3xl font-bold">0</h3>
            <p className="mt-2 text-xs text-slate-400">Models trained</p>
          </div>

          <div className="rounded-xl border border-slate-200 bg-white p-6">
            <p className="text-sm text-slate-500">Reports Generated</p>
            <h3 className="mt-3 text-3xl font-bold">0</h3>
            <p className="mt-2 text-xs text-slate-400">Reports available</p>
          </div>

        </section>

        {/* Upload Section */}
        <section className="mt-10 rounded-xl border border-slate-200 bg-white p-8">
          <h3 className="text-xl font-semibold">
            Start with your data
          </h3>

          <p className="mt-2 text-sm text-slate-500">
            Upload a CSV or Excel dataset to begin exploring your data.
          </p>

          <button className="mt-6 rounded-lg bg-emerald-700 px-6 py-3 text-sm font-medium text-white transition hover:bg-emerald-800">
            + Upload Dataset
          </button>
        </section>

        {/* Features */}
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
