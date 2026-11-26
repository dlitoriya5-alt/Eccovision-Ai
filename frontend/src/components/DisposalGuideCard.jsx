import {
  AlertTriangle,
  CheckCircle2,
  Leaf,
  Recycle,
  ShieldAlert,
  Trash2,
} from "lucide-react";

export default function DisposalGuideCard({ guide, isConfident }) {
  if (!guide) return null;

  const isHazardous =
    guide.category_name?.toLowerCase().includes("battery") ||
    guide.recycling_status?.toLowerCase().includes("hazardous");

  const statusBadgeClass = !isConfident
    ? "bg-amber-50 text-amber-800 border-amber-200"
    : guide.is_recyclable
      ? "bg-emerald-50 text-emerald-800 border-emerald-200"
      : isHazardous
        ? "bg-rose-50 text-rose-800 border-rose-200"
        : "bg-slate-100 text-slate-700 border-slate-200";

  return (
    <div className="rounded-2xl border border-[#E3EBE6] bg-white p-6 shadow-card">
      <div className="flex flex-wrap items-start justify-between gap-3 border-b border-slate-100 pb-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-emerald-700">
            Smart Disposal Guide
          </p>
          <h3 className="mt-1 text-lg font-bold text-slate-900">
            {guide.category_name}
          </h3>
        </div>
        <span
          className={`inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold ${statusBadgeClass}`}
        >
          {guide.is_recyclable ? (
            <Recycle className="h-3.5 w-3.5" />
          ) : isHazardous ? (
            <ShieldAlert className="h-3.5 w-3.5" />
          ) : (
            <Trash2 className="h-3.5 w-3.5" />
          )}
          {guide.recycling_status}
        </span>
      </div>

      <div className="mt-4 rounded-xl border border-emerald-200/70 bg-emerald-50/70 px-4 py-3">
        <p className="text-[11px] font-semibold uppercase tracking-wider text-emerald-800">
          Suggested Destination / Bin
        </p>
        <p className="mt-0.5 text-sm font-semibold text-forest-900">
          {guide.suggested_bin}
        </p>
      </div>

      <div className="mt-4">
        <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
          Disposal Instructions
        </h4>
        <p className="mt-1.5 text-sm leading-relaxed text-slate-700">
          {guide.disposal_instructions}
        </p>
      </div>

      {guide.preparation_steps?.length > 0 && (
        <div className="mt-5">
          <h4 className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            Preparation Steps
          </h4>
          <ul className="mt-2 space-y-2">
            {guide.preparation_steps.map((step, index) => (
              <li
                key={index}
                className="flex items-start gap-2.5 text-sm text-slate-700"
              >
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
                <span>{step}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {guide.safety_warnings?.length > 0 && (
        <div
          className={`mt-5 rounded-xl border p-4 ${
            isHazardous
              ? "border-rose-200 bg-rose-50 text-rose-900"
              : "border-amber-200 bg-amber-50/90 text-amber-900"
          }`}
        >
          <div className="flex items-center gap-2">
            <AlertTriangle
              className={`h-4 w-4 shrink-0 ${
                isHazardous ? "text-rose-600" : "text-amber-600"
              }`}
            />
            <h4 className="text-xs font-bold uppercase tracking-wider">
              Safety Warnings
            </h4>
          </div>
          <ul className="mt-2 space-y-1.5 text-sm">
            {guide.safety_warnings.map((warning, index) => (
              <li key={index} className="leading-relaxed">
                {warning}
              </li>
            ))}
          </ul>
        </div>
      )}

      {guide.environmental_impact && (
        <div className="mt-5 flex items-start gap-2.5 rounded-xl border border-slate-200/80 bg-slate-50 p-3.5">
          <Leaf className="mt-0.5 h-4 w-4 shrink-0 text-emerald-700" />
          <div>
            <p className="text-[11px] font-semibold uppercase tracking-wider text-slate-500">
              Environmental Impact
            </p>
            <p className="mt-0.5 text-sm text-slate-700">
              {guide.environmental_impact}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
