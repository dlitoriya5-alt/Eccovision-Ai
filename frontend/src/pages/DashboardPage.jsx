import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowRight,
  Award,
  BarChart3,
  CheckCircle2,
  HelpCircle,
  Recycle,
  RefreshCw,
  ScanLine,
} from "lucide-react";
import {
  Area,
  AreaChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { resolveImageUrl } from "../api/client";
import { getAnalyticsSummary, getEcoPointsSummary } from "../api/ecovisionApi";
import {
  EmptyState,
  ErrorBanner,
  LoadingState,
} from "../components/FeedbackStates";
import StatCard from "../components/StatCard";
import {
  formatConfidence,
  formatDateTime,
  formatShortDate,
} from "../utils/formatters";

const CHART_COLORS = [
  "#059669",
  "#14532D",
  "#0D9488",
  "#65A30D",
  "#D97706",
  "#0284C7",
  "#64748B",
];

export default function DashboardPage() {
  const [analytics, setAnalytics] = useState(null);
  const [ecopoints, setEcopoints] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadDashboard = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const [analyticsData, ecopointsData] = await Promise.all([
        getAnalyticsSummary({ recent_limit: 5 }),
        getEcoPointsSummary({ limit: 5 }),
      ]);
      setAnalytics(analyticsData);
      setEcopoints(ecopointsData);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadDashboard();
  }, [loadDashboard]);

  if (loading) {
    return <LoadingState label="Loading EcoVision AI dashboard..." />;
  }

  if (error) {
    return (
      <div className="space-y-6">
        <ErrorBanner
          title="Unable to load dashboard data"
          message={error.message}
          onRetry={loadDashboard}
        />
      </div>
    );
  }

  const totalAnalyses = analytics?.total_analyses ?? 0;
  const recyclablePct = analytics?.recyclable_percentage ?? 0;
  const totalPoints = ecopoints?.total_points ?? 0;
  const totalActivities = ecopoints?.total_activities ?? 0;
  const categoryData = analytics?.category_distribution ?? [];
  const trendData = (analytics?.daily_analysis_trend ?? []).map((item) => ({
    ...item,
    label: formatShortDate(item.date),
  }));
  const recentAnalyses = analytics?.recent_analyses ?? [];

  return (
    <div className="space-y-6">
      <section className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-forest-900 via-forest-800 to-emerald-800 p-6 text-white shadow-elevated sm:p-8">
        <div className="relative z-10 flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
          <div className="max-w-2xl">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-white/10 px-3 py-1 text-xs font-semibold text-emerald-200 ring-1 ring-white/15">
              EcoVision AI • Smart Waste Intelligence
            </span>
            <h1 className="mt-3 text-2xl font-extrabold tracking-tight sm:text-3xl">
              See Waste. Make Change.
            </h1>
            <p className="mt-2 text-sm leading-relaxed text-emerald-100/90 sm:text-base">
              Identify waste items with computer vision, follow verified disposal
              and safety guidance, earn EcoPoints, and track real sorting trends.
            </p>
          </div>

          <div className="flex flex-wrap items-center gap-3">
            <Link
              to="/scanner"
              className="inline-flex items-center gap-2 rounded-xl bg-emerald-400 px-5 py-3 text-sm font-bold text-forest-950 shadow-sm transition hover:bg-emerald-300"
            >
              <ScanLine className="h-4 w-4" />
              Scan Waste Item
            </Link>
            <button
              type="button"
              onClick={loadDashboard}
              className="inline-flex items-center gap-2 rounded-xl border border-white/20 bg-white/10 px-4 py-3 text-sm font-semibold text-white transition hover:bg-white/15"
            >
              <RefreshCw className="h-4 w-4" />
              Refresh
            </button>
          </div>
        </div>
      </section>

      <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Total Waste Analyses"
          value={totalAnalyses}
          subtitle="Recorded in SQLite database"
          icon={ScanLine}
          tone="forest"
        />
        <StatCard
          title="Total EcoPoints"
          value={totalPoints}
          subtitle={`${totalActivities} sustainability ${
            totalActivities === 1 ? "activity" : "activities"
          } logged`}
          icon={Award}
          tone="emerald"
        />
        <StatCard
          title="Recyclable Rate"
          value={`${recyclablePct.toFixed(1)}%`}
          subtitle={`${analytics?.recyclable_count ?? 0} recyclable of ${
            (analytics?.recyclable_count ?? 0) +
            (analytics?.non_recyclable_count ?? 0)
          } confident`}
          icon={Recycle}
          tone="emerald"
        />
        <StatCard
          title="Uncertain Scans"
          value={analytics?.uncertain_count ?? 0}
          subtitle="Excluded from recyclable %"
          icon={HelpCircle}
          tone="amber"
        />
      </section>

      <section className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-slate-900">
                Waste Category Distribution
              </h2>
              <p className="text-xs text-slate-500">
                Breakdown across classified waste items
              </p>
            </div>
            <Link
              to="/analytics"
              className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 hover:text-emerald-800"
            >
              Full analytics
              <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          {categoryData.length === 0 ? (
            <div className="mt-6">
              <EmptyState
                icon={BarChart3}
                title="No analyses recorded yet"
                description="Scan your first waste item to see live category distribution charts."
              />
            </div>
          ) : (
            <div className="mt-4 grid grid-cols-1 items-center gap-4 sm:grid-cols-2">
              <div className="h-56 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={categoryData}
                      dataKey="count"
                      nameKey="category"
                      innerRadius={48}
                      outerRadius={80}
                      paddingAngle={2}
                    >
                      {categoryData.map((entry, idx) => (
                        <Cell
                          key={entry.category}
                          fill={CHART_COLORS[idx % CHART_COLORS.length]}
                        />
                      ))}
                    </Pie>
                    <Tooltip
                      formatter={(value, name) => [`${value} scans`, name]}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <ul className="space-y-2.5">
                {categoryData.slice(0, 6).map((item, idx) => (
                  <li
                    key={item.category}
                    className="flex items-center justify-between text-xs"
                  >
                    <span className="flex items-center gap-2 truncate font-medium text-slate-700">
                      <span
                        className="h-2.5 w-2.5 shrink-0 rounded-full"
                        style={{
                          backgroundColor:
                            CHART_COLORS[idx % CHART_COLORS.length],
                        }}
                      />
                      <span className="truncate">{item.category}</span>
                    </span>
                    <span className="ml-2 shrink-0 font-mono text-slate-600">
                      {item.count} ({item.percentage}%)
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-base font-bold text-slate-900">
                Daily Analysis Trend
              </h2>
              <p className="text-xs text-slate-500">
                Daily scan volume over time
              </p>
            </div>
          </div>

          {trendData.length === 0 ? (
            <div className="mt-6">
              <EmptyState
                icon={BarChart3}
                title="No trend data yet"
                description="Daily trends appear automatically once waste images are analyzed."
              />
            </div>
          ) : (
            <div className="mt-4 h-56 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart
                  data={trendData}
                  margin={{ top: 10, right: 12, left: -16, bottom: 0 }}
                >
                  <defs>
                    <linearGradient id="ecoTrendFill" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="5%" stopColor="#059669" stopOpacity={0.35} />
                      <stop offset="95%" stopColor="#059669" stopOpacity={0.02} />
                    </linearGradient>
                  </defs>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                  <XAxis
                    dataKey="label"
                    tick={{ fontSize: 12, fill: "#64748B" }}
                  />
                  <YAxis
                    allowDecimals={false}
                    tick={{ fontSize: 12, fill: "#64748B" }}
                  />
                  <Tooltip />
                  <Area
                    type="monotone"
                    dataKey="count"
                    name="Total Analyses"
                    stroke="#059669"
                    strokeWidth={2.5}
                    fill="url(#ecoTrendFill)"
                  />
                </AreaChart>
              </ResponsiveContainer>
            </div>
          )}
        </div>
      </section>

      <section className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
        <div className="flex items-center justify-between gap-4">
          <div>
            <h2 className="text-base font-bold text-slate-900">
              Recent Waste Analyses
            </h2>
            <p className="text-xs text-slate-500">
              Latest classifications stored on the backend
            </p>
          </div>
          <Link
            to="/history"
            className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-700 hover:text-emerald-800"
          >
            View all history
            <ArrowRight className="h-3.5 w-3.5" />
          </Link>
        </div>

        {recentAnalyses.length === 0 ? (
          <div className="mt-5">
            <EmptyState
              icon={ScanLine}
              title="No waste scans yet"
              description="Upload an image in the AI Waste Scanner to classify waste and earn your first 5 EcoPoints."
              action={
                <Link
                  to="/scanner"
                  className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-700"
                >
                  <ScanLine className="h-4 w-4" />
                  Open AI Scanner
                </Link>
              }
            />
          </div>
        ) : (
          <div className="mt-4 divide-y divide-slate-100">
            {recentAnalyses.map((item) => (
              <div
                key={item.analysis_id}
                className="flex flex-col gap-3 py-3.5 sm:flex-row sm:items-center sm:justify-between"
              >
                <div className="flex items-center gap-3.5">
                  <img
                    src={resolveImageUrl(item.image_url)}
                    alt={item.predicted_category}
                    className="h-12 w-12 shrink-0 rounded-xl border border-slate-200 object-cover bg-slate-100"
                  />
                  <div className="min-w-0">
                    <p className="truncate text-sm font-semibold text-slate-900">
                      {item.predicted_category}
                    </p>
                    <p className="mt-0.5 text-xs text-slate-500">
                      {formatDateTime(item.created_at)}
                    </p>
                  </div>
                </div>

                <div className="flex flex-wrap items-center gap-2 sm:justify-end">
                  <span className="rounded-full bg-slate-100 px-2.5 py-1 font-mono text-xs font-medium text-slate-700">
                    {formatConfidence(item.confidence)}
                  </span>
                  <span
                    className={`inline-flex items-center gap-1 rounded-full px-2.5 py-1 text-xs font-semibold ${
                      !item.is_confident
                        ? "bg-amber-50 text-amber-800"
                        : item.is_recyclable
                          ? "bg-emerald-50 text-emerald-700"
                          : "bg-slate-100 text-slate-700"
                    }`}
                  >
                    <CheckCircle2 className="h-3 w-3" />
                    {!item.is_confident
                      ? "Uncertain"
                      : item.is_recyclable
                        ? "Recyclable"
                        : "Non-Recyclable"}
                  </span>
                </div>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
