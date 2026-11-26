import { useCallback, useEffect, useState } from "react";
import {
  Award,
  CheckCircle2,
  ClipboardCheck,
  Loader2,
  PlusCircle,
  RefreshCw,
  Sparkles,
} from "lucide-react";
import { createEcoActivity, getEcoPointsSummary } from "../api/ecovisionApi";
import {
  EmptyState,
  ErrorBanner,
  LoadingState,
} from "../components/FeedbackStates";
import StatCard from "../components/StatCard";
import { formatActivityType, formatDateTime } from "../utils/formatters";

const MANUAL_ACTIVITY_OPTIONS = [
  {
    value: "disposal_action",
    label: "Eco-Friendly Disposal Action",
    helper: "Logged when you properly rinse, sort, or drop off an item.",
  },
  {
    value: "campus_waste_report",
    label: "Campus Waste Report",
    helper: "Logged when you report overflowing bins or litter hotspots.",
  },
];

export default function EcoPointsPage() {
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const [activityType, setActivityType] = useState("disposal_action");
  const [description, setDescription] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [submitError, setSubmitError] = useState(null);
  const [submitSuccess, setSubmitSuccess] = useState(null);

  const loadSummary = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await getEcoPointsSummary({ limit: 15 });
      setSummary(data);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadSummary();
  }, [loadSummary]);

  const handleSubmit = async (event) => {
    event.preventDefault();
    const trimmed = description.trim();
    if (!trimmed) {
      setSubmitError({ message: "Please enter a brief description of your activity." });
      return;
    }

    setSubmitting(true);
    setSubmitError(null);
    setSubmitSuccess(null);

    try {
      const created = await createEcoActivity({
        activity_type: activityType,
        description: trimmed,
      });
      setDescription("");
      setSubmitSuccess(
        `Recorded "${formatActivityType(created.activity_type)}" — backend awarded +${created.points} EcoPoints.`
      );
      await loadSummary();
    } catch (err) {
      setSubmitError(err);
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return <LoadingState label="Loading EcoPoints rewards summary..." />;
  }

  if (error) {
    return (
      <ErrorBanner
        title="Unable to load EcoPoints"
        message={error.message}
        onRetry={loadSummary}
      />
    );
  }

  const totalPoints = summary?.total_points ?? 0;
  const totalActivities = summary?.total_activities ?? 0;
  const recentActivities = summary?.recent_activities ?? [];
  const breakdown = summary?.activity_breakdown ?? [];

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">
            EcoPoints Rewards
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Track sustainability actions and earn verified EcoPoints calculated
            by the EcoVision AI backend.
          </p>
        </div>

        <button
          type="button"
          onClick={loadSummary}
          className="inline-flex items-center gap-1.5 self-start rounded-xl border border-[#E3EBE6] bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 shadow-xs transition hover:bg-slate-50"
        >
          <RefreshCw className="h-3.5 w-3.5" />
          Refresh
        </button>
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
        <StatCard
          title="Total EcoPoints"
          value={totalPoints}
          subtitle={`Account: ${summary?.username ?? "eco_demo"}`}
          icon={Award}
          tone="emerald"
        />
        <StatCard
          title="Activities Completed"
          value={totalActivities}
          subtitle="Verified actions in SQLite"
          icon={ClipboardCheck}
          tone="forest"
        />
        <StatCard
          title="Activity Categories"
          value={breakdown.length}
          subtitle="Backend-enforced point tiers"
          icon={Sparkles}
          tone="slate"
        />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="space-y-5 lg:col-span-5">
          <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
            <h2 className="text-base font-bold text-slate-900">
              Log Sustainability Activity
            </h2>
            <p className="mt-1 text-xs text-slate-500">
              Points are calculated strictly on the backend after validation.
              Scanning waste in the AI Scanner automatically awards{" "}
              <span className="font-semibold text-emerald-700">
                waste_analysis
              </span>{" "}
              points.
            </p>

            <form onSubmit={handleSubmit} className="mt-5 space-y-4">
              <div>
                <label
                  htmlFor="activity-type"
                  className="block text-xs font-semibold uppercase tracking-wider text-slate-600"
                >
                  Activity Type
                </label>
                <select
                  id="activity-type"
                  value={activityType}
                  onChange={(e) => setActivityType(e.target.value)}
                  className="mt-1.5 w-full rounded-xl border border-[#D7E2DC] bg-white px-3.5 py-2.5 text-sm font-medium text-slate-900 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-500/20"
                >
                  {MANUAL_ACTIVITY_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
                <p className="mt-1.5 text-xs text-slate-500">
                  {
                    MANUAL_ACTIVITY_OPTIONS.find(
                      (opt) => opt.value === activityType
                    )?.helper
                  }
                </p>
              </div>

              <div>
                <label
                  htmlFor="activity-description"
                  className="block text-xs font-semibold uppercase tracking-wider text-slate-600"
                >
                  Description
                </label>
                <textarea
                  id="activity-description"
                  rows={3}
                  maxLength={500}
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="e.g., Rinsed aluminum cans and placed them in the metal recycling bin"
                  className="mt-1.5 w-full rounded-xl border border-[#D7E2DC] bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-500/20"
                />
                <div className="mt-1 text-right font-mono text-[11px] text-slate-400">
                  {description.length}/500
                </div>
              </div>

              {submitError && (
                <ErrorBanner
                  title="Could not log activity"
                  message={submitError.message}
                />
              )}

              {submitSuccess && (
                <div className="flex items-start gap-2.5 rounded-xl border border-emerald-200 bg-emerald-50 p-3.5 text-sm text-emerald-900">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
                  <span className="font-medium">{submitSuccess}</span>
                </div>
              )}

              <button
                type="submit"
                disabled={submitting}
                className="inline-flex w-full items-center justify-center gap-2 rounded-xl bg-emerald-600 px-4 py-3 text-sm font-bold text-white shadow-sm transition hover:bg-emerald-700 disabled:cursor-not-allowed disabled:opacity-60"
              >
                {submitting ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" />
                    Submitting...
                  </>
                ) : (
                  <>
                    <PlusCircle className="h-4 w-4" />
                    Submit Activity
                  </>
                )}
              </button>
            </form>
          </div>

          <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
            <h2 className="text-base font-bold text-slate-900">
              Activity Breakdown
            </h2>
            {breakdown.length === 0 ? (
              <p className="mt-3 text-xs text-slate-500">
                No activities recorded yet.
              </p>
            ) : (
              <div className="mt-4 space-y-3">
                {breakdown.map((item) => (
                  <div
                    key={item.activity_type}
                    className="flex items-center justify-between rounded-xl border border-slate-100 bg-slate-50/70 px-4 py-3"
                  >
                    <div>
                      <p className="text-sm font-semibold text-slate-900">
                        {formatActivityType(item.activity_type)}
                      </p>
                      <p className="text-xs text-slate-500">
                        {item.count}{" "}
                        {item.count === 1 ? "submission" : "submissions"}
                      </p>
                    </div>
                    <span className="rounded-full bg-emerald-100 px-3 py-1 font-mono text-xs font-bold text-emerald-800">
                      +{item.total_points} pts
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        <div className="lg:col-span-7">
          <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
            <h2 className="text-base font-bold text-slate-900">
              Recent EcoPoints Activities
            </h2>
            <p className="mt-0.5 text-xs text-slate-500">
              Newest sustainability activities recorded for your account
            </p>

            {recentActivities.length === 0 ? (
              <div className="mt-5">
                <EmptyState
                  icon={Award}
                  title="No EcoPoints activities yet"
                  description="Log a disposal action on the left or scan a waste item to earn your first EcoPoints."
                />
              </div>
            ) : (
              <div className="mt-4 divide-y divide-slate-100">
                {recentActivities.map((act) => (
                  <div
                    key={act.id}
                    className="flex items-start justify-between gap-4 py-4"
                  >
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <span className="rounded-full bg-forest-50 px-2.5 py-0.5 text-xs font-semibold text-forest-700">
                          {formatActivityType(act.activity_type)}
                        </span>
                        <span className="text-xs text-slate-400">
                          {formatDateTime(act.created_at)}
                        </span>
                      </div>
                      <p className="mt-1.5 text-sm text-slate-700">
                        {act.description}
                      </p>
                    </div>
                    <span className="shrink-0 rounded-xl bg-emerald-50 px-3 py-1.5 font-mono text-xs font-bold text-emerald-700 ring-1 ring-emerald-200/80">
                      +{act.points} pts
                    </span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
