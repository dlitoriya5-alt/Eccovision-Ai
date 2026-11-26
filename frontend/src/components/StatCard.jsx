export default function StatCard({
  title,
  value,
  subtitle,
  icon: Icon,
  tone = "emerald",
}) {
  const toneClasses = {
    emerald: "bg-emerald-50 text-emerald-700 border-emerald-200/70",
    forest: "bg-forest-50 text-forest-700 border-emerald-200/70",
    amber: "bg-amber-50 text-amber-700 border-amber-200/70",
    slate: "bg-slate-100 text-slate-700 border-slate-200/70",
  };

  return (
    <div className="group rounded-2xl border border-[#E3EBE6] bg-white p-5 shadow-card transition-all duration-200 hover:-translate-y-0.5 hover:shadow-elevated">
      <div className="flex items-start justify-between gap-4">
        <div className="min-w-0">
          <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">
            {title}
          </p>
          <p className="mt-2 text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            {value}
          </p>
          {subtitle && (
            <p className="mt-1.5 text-xs text-slate-500">{subtitle}</p>
          )}
        </div>
        {Icon && (
          <div
            className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-xl border ${
              toneClasses[tone] || toneClasses.emerald
            }`}
          >
            <Icon className="h-5 w-5" />
          </div>
        )}
      </div>
    </div>
  );
}
