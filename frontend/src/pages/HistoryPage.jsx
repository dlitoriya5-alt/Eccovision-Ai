import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ChevronLeft,
  ChevronRight,
  History,
  RefreshCw,
  ScanLine,
} from "lucide-react";
import { resolveImageUrl } from "../api/client";
import { getWasteHistory } from "../api/ecovisionApi";
import {
  EmptyState,
  ErrorBanner,
  LoadingState,
} from "../components/FeedbackStates";
import { formatConfidence, formatDateTime } from "../utils/formatters";

export default function HistoryPage() {
  const [limit, setLimit] = useState(12);
  const [offset, setOffset] = useState(0);
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const loadHistory = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await getWasteHistory({ limit, offset });
      setData(response);
    } catch (err) {
      setError(err);
    } finally {
      setLoading(false);
    }
  }, [limit, offset]);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  const items = data?.items ?? [];
  const total = data?.total ?? 0;
  const currentPage = Math.floor(offset / limit) + 1;
  const totalPages = Math.max(1, Math.ceil(total / limit));

  return (
    <div className="space-y-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">
            Waste Analysis History
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Browse past AI waste classifications and disposal records stored in
            SQLite.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <label className="flex items-center gap-2 text-xs font-semibold text-slate-600">
            Per page
            <select
              value={limit}
              onChange={(e) => {
                setLimit(Number(e.target.value));
                setOffset(0);
              }}
              className="rounded-xl border border-[#E3EBE6] bg-white px-3 py-2 text-xs font-semibold text-slate-800 shadow-xs focus:border-emerald-500 focus:outline-none"
            >
              <option value={10}>10</option>
              <option value={12}>12</option>
              <option value={20}>20</option>
              <option value={50}>50</option>
            </select>
          </label>
          <button
            type="button"
            onClick={loadHistory}
            className="inline-flex items-center gap-1.5 rounded-xl border border-[#E3EBE6] bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 shadow-xs transition hover:bg-slate-50"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Refresh
          </button>
        </div>
      </div>

      {error && (
        <ErrorBanner
          title="Could not load waste history"
          message={error.message}
          onRetry={loadHistory}
        />
      )}

      {loading ? (
        <LoadingState label="Fetching waste analysis history..." />
      ) : items.length === 0 ? (
        <EmptyState
          icon={History}
          title="No waste analyses found"
          description="Once you scan waste items in the AI Scanner, your classification thumbnails, confidence scores, and disposal records will appear here."
          action={
            <Link
              to="/scanner"
              className="inline-flex items-center gap-2 rounded-xl bg-emerald-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-emerald-700"
            >
              <ScanLine className="h-4 w-4" />
              Scan First Item
            </Link>
          }
        />
      ) : (
        <>
          <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
            {items.map((item) => (
              <article
                key={item.analysis_id}
                className="flex flex-col overflow-hidden rounded-2xl border border-[#E3EBE6] bg-white shadow-card transition hover:-translate-y-0.5 hover:shadow-elevated"
              >
                <div className="relative h-44 w-full bg-slate-100">
                  <img
                    src={resolveImageUrl(item.image_url)}
                    alt={item.predicted_category}
                    className="h-full w-full object-cover"
                    loading="lazy"
                  />
                  <span
                    className={`absolute right-3 top-3 rounded-full border px-2.5 py-1 text-[11px] font-bold shadow-xs backdrop-blur-sm ${
                      !item.is_confident
                        ? "border-amber-200 bg-amber-50/95 text-amber-800"
                        : item.is_recyclable
                          ? "border-emerald-200 bg-emerald-50/95 text-emerald-800"
                          : "border-slate-200 bg-white/95 text-slate-700"
                    }`}
                  >
                    {!item.is_confident
                      ? "Uncertain"
                      : item.is_recyclable
                        ? "Recyclable"
                        : "Non-Recyclable"}
                  </span>
                </div>

                <div className="flex flex-1 flex-col justify-between p-4">
                  <div>
                    <div className="flex items-start justify-between gap-2">
                      <h2 className="text-base font-bold text-slate-900">
                        {item.predicted_category}
                      </h2>
                      <span className="shrink-0 rounded-lg bg-slate-100 px-2 py-0.5 font-mono text-xs font-semibold text-slate-700">
                        {formatConfidence(item.confidence)}
                      </span>
                    </div>
                    <p className="mt-2 line-clamp-3 text-xs leading-relaxed text-slate-600">
                      {item.disposal_instructions}
                    </p>
                  </div>

                  <div className="mt-4 flex items-center justify-between border-t border-slate-100 pt-3 text-[11px] text-slate-500">
                    <span className="font-mono">#{item.analysis_id}</span>
                    <span>{formatDateTime(item.created_at)}</span>
                  </div>
                </div>
              </article>
            ))}
          </div>

          <div className="flex flex-col items-center justify-between gap-3 rounded-2xl border border-[#E3EBE6] bg-white px-5 py-3.5 shadow-card sm:flex-row">
            <p className="text-xs text-slate-600">
              Showing{" "}
              <span className="font-semibold text-slate-900">
                {offset + 1}–{Math.min(offset + items.length, total)}
              </span>{" "}
              of <span className="font-semibold text-slate-900">{total}</span>{" "}
              analyses (Page {currentPage} of {totalPages})
            </p>

            <div className="flex items-center gap-2">
              <button
                type="button"
                disabled={offset === 0}
                onClick={() => setOffset(Math.max(0, offset - limit))}
                className="inline-flex items-center gap-1 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-45"
              >
                <ChevronLeft className="h-4 w-4" />
                Previous
              </button>
              <button
                type="button"
                disabled={offset + limit >= total}
                onClick={() => setOffset(offset + limit)}
                className="inline-flex items-center gap-1 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-45"
              >
                Next
                <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
