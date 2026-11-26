import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  BarChart3,
  HelpCircle,
  Info,
  Recycle,
  RefreshCw,
  ScanLine,
} from "lucide-react";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Legend,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getAnalyticsSummary } from "../api/ecovisionApi";
import {
  EmptyState,
  ErrorBanner,
  LoadingState,
} from "../components/FeedbackStates";
import StatCard from "../components/StatCard";
import { formatShortDate } from "../utils/formatters";

const CATEGORY_COLORS = [
  "#059669",
  "#14532D",
  "#0D9488",
  "#65A30D",
  "#D97706",
  "#0284C7",
  "#475569",
  "#DC2626",
];

export default function AnalyticsPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadAnalytics = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await getAnalyticsSummary({ recent_limit: 10 });
      setData(response);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  if (loading) {
    return <LoadingState label="Calculating analytics from SQLite..." />;
  }

  if (error) {
    return (
      <ErrorBanner
        title="Unable to load waste analytics"
        message={error.message}
        onRetry={loadAnalytics}
      />
    );
  }

  const totalAnalyses = data?.total_analyses ?? 0;
  const categoryDistribution = data?.category_distribution ?? [];
  const dailyTrend = (data?.daily_analysis_trend ?? []).map((item) => ({
    ...item,
    label: formatShortDate(item.date),
  }));

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">
            Waste Sorting Analytics
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Real-time statistics computed from stored EcoVision AI
            classifications.
          </p>
        </div>

        <button
          type="button"
          onClick={loadAnalytics}
          className="inline-flex items-center gap-1.5 self-start rounded-xl border border-[#E3EBE6] bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 shadow-xs transition hover:bg-slate-50"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          Refresh
        </button>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <StatCard
          title="Total Analyses"
          value={totalAnalyses}
          subtitle="Stored classifications"
          icon={ScanLine}
          tone="forest"
        />
        <StatCard
          title="Recyclable Share"
          value={`${(data?.recyclable_percentage ?? 0).toFixed(1)}%`}
          subtitle="Excludes uncertain predictions"
          icon={Recycle}
          tone="emerald"
        />
        <StatCard
          title="Confident Non-Recyclable"
          value={data?.non_recyclable_count ?? 0}
          subtitle={`${data?.recyclable_count ?? 0} confident recyclable`}
          icon={BarChart3}
          tone="slate"
        />
        <StatCard
          title="Uncertain Predictions"
          value={data?.uncertain_count ?? 0}
          subtitle="Below confidence threshold"
          icon={HelpCircle}
          tone="amber"
        />
      </div>

      {totalAnalyses === 0 ? (
        <EmptyState
          icon={BarChart3}
          title="No analytics data available yet"
          description="Analyze your first waste image to populate category distribution and daily trend charts."
          action={
            <Link
              to="/scanner"
              className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-700"
            >
              <ScanLine className="h-4 w-4" />
              Scan Waste Item
            </Link>
          }
        />
      ) : (
        <>
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
              <h2 className="text-base font-bold text-slate-900">
                Category Distribution (Counts)
              </h2>
              <p className="text-xs text-slate-500">
                Number of scans per predicted waste category
              </p>

              <div className="mt-4 h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={categoryDistribution}
                    margin={{ top: 10, right: 16, left: -12, bottom: 20 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis
                      dataKey="category"
                      tick={{ fontSize: 11, fill: "#475569" }}
                      interval={0}
                      angle={-18}
                      textAnchor="end"
                      height={56}
                    />
                    <YAxis
                      allowDecimals={false}
                      tick={{ fontSize: 12, fill: "#64748B" }}
                    />
                    <Tooltip
                      formatter={(val, _name, props) => [
                        `${val} (${props.payload.percentage}%)`,
                        "Count",
                      ]}
                    />
                    <Bar dataKey="count" radius={[8, 8, 0, 0]}>
                      {categoryDistribution.map((entry, idx) => (
                        <Cell
                          key={entry.category}
                          fill={CATEGORY_COLORS[idx % CATEGORY_COLORS.length]}
                        />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
              <h2 className="text-base font-bold text-slate-900">
                Daily Analysis Trend
              </h2>
              <p className="text-xs text-slate-500">
                Daily breakdown by recyclable, non-recyclable, and uncertain
              </p>

              <div className="mt-4 h-72 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart
                    data={dailyTrend}
                    margin={{ top: 10, right: 16, left: -12, bottom: 8 }}
                  >
                    <CartesianGrid strokeDasharray="3 3" stroke="#E2E8F0" />
                    <XAxis
                      dataKey="label"
                      tick={{ fontSize: 12, fill: "#475569" }}
                    />
                    <YAxis
                      allowDecimals={false}
                      tick={{ fontSize: 12, fill: "#64748B" }}
                    />
                    <Tooltip />
                    <Legend wrapperStyle={{ fontSize: "12px" }} />
                    <Bar
                      dataKey="recyclable_count"
                      name="Recyclable"
                      stackId="a"
                      fill="#059669"
                    />
                    <Bar
                      dataKey="non_recyclable_count"
                      name="Non-Recyclable"
                      stackId="a"
                      fill="#475569"
                    />
                    <Bar
                      dataKey="uncertain_count"
                      name="Uncertain"
                      stackId="a"
                      fill="#D97706"
                      radius={[6, 6, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card lg:col-span-5">
              <h2 className="text-base font-bold text-slate-900">
                Category Share
              </h2>
              <div className="mt-3 h-64 w-full">
                <ResponsiveContainer width="100%" height="100%">
                  <PieChart>
                    <Pie
                      data={categoryDistribution}
                      dataKey="count"
                      nameKey="category"
                      innerRadius={52}
                      outerRadius={86}
                      paddingAngle={2}
                    >
                      {categoryDistribution.map((entry, idx) => (
                        <Cell
                          key={entry.category}
                          fill={CATEGORY_COLORS[idx % CATEGORY_COLORS.length]}
                        />
                      ))}
                    </Pie>
                    <Tooltip
                      formatter={(val, name, props) => [
                        `${val} (${props.payload.percentage}%)`,
                        name,
                      ]}
                    />
                  </PieChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card lg:col-span-7">
              <h2 className="text-base font-bold text-slate-900">
                Category Breakdown Table
              </h2>
              <div className="mt-4 overflow-x-auto">
                <table className="w-full text-left text-sm">
                  <thead>
                    <tr className="border-b border-slate-200 text-xs font-semibold uppercase tracking-wider text-slate-500">
                      <th className="pb-3">Category</th>
                      <th className="pb-3 text-right">Count</th>
                      <th className="pb-3 text-right">Share</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {categoryDistribution.map((row, idx) => (
                      <tr key={row.category}>
                        <td className="py-3 font-medium text-slate-800">
                          <span className="inline-flex items-center gap-2">
                            <span
                              className="h-2.5 w-2.5 rounded-full"
                              style={{
                                backgroundColor:
                                  CATEGORY_COLORS[idx % CATEGORY_COLORS.length],
                              }}
                            />
                            {row.category}
                          </span>
                        </td>
                        <td className="py-3 text-right font-mono text-slate-700">
                          {row.count}
                        </td>
                        <td className="py-3 text-right font-mono font-semibold text-emerald-700">
                          {row.percentage.toFixed(1)}%
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </>
      )}

      {data?.prediction_note && (
        <div className="flex items-start gap-3 rounded-2xl border border-[#E3EBE6] bg-white px-4 py-3.5 text-xs text-slate-600 shadow-card">
          <Info className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" />
          <p>{data.prediction_note}</p>
        </div>
      )}
    </div>
  );
}
