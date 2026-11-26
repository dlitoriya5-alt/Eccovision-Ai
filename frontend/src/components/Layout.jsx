import { useEffect, useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import {
  Award,
  BarChart3,
  History,
  LayoutDashboard,
  Leaf,
  Menu,
  MessageSquareText,
  ScanLine,
  X,
} from "lucide-react";
import { getHealth } from "../api/ecovisionApi";

const NAV_ITEMS = [
  { to: "/", label: "Dashboard", icon: LayoutDashboard, end: true },
  { to: "/scanner", label: "AI Scanner", icon: ScanLine },
  { to: "/history", label: "Waste History", icon: History },
  { to: "/ecopoints", label: "EcoPoints", icon: Award },
  { to: "/analytics", label: "Analytics", icon: BarChart3 },
  { to: "/chat", label: "EcoChat", icon: MessageSquareText },
];

export default function Layout() {
  const [mobileOpen, setMobileOpen] = useState(false);
  const [healthStatus, setHealthStatus] = useState("checking");
  const location = useLocation();

  useEffect(() => {
    setMobileOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    let active = true;
    const check = async () => {
      try {
        const data = await getHealth();
        if (active) {
          setHealthStatus(data?.status === "healthy" ? "online" : "degraded");
        }
      } catch {
        if (active) setHealthStatus("offline");
      }
    };
    check();
    const timer = setInterval(check, 30000);
    return () => {
      active = false;
      clearInterval(timer);
    };
  }, []);

  const currentNav =
    NAV_ITEMS.find((item) =>
      item.end
        ? location.pathname === item.to
        : location.pathname.startsWith(item.to)
    ) || NAV_ITEMS[0];

  const renderSidebarContent = () => (
    <div className="flex h-full flex-col justify-between bg-forest-900 px-4 py-6 text-white">
      <div>
        <div className="flex items-center gap-3 px-2">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-emerald-500/20 text-emerald-300 ring-1 ring-emerald-400/30">
            <Leaf className="h-5 w-5" />
          </div>
          <div>
            <p className="text-base font-bold tracking-tight text-white">
              EcoVision AI
            </p>
            <p className="text-[11px] font-medium text-emerald-300/90">
              See Waste. Make Change.
            </p>
          </div>
        </div>

        <nav className="mt-8 space-y-1.5" aria-label="Main navigation">
          {NAV_ITEMS.map(({ to, label, icon: Icon, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `flex items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-all duration-150 ${isActive
                  ? "bg-emerald-500 text-forest-950 shadow-sm font-semibold"
                  : "text-emerald-100/80 hover:bg-white/10 hover:text-white"
                }`
              }
            >
              <Icon className="h-4 w-4 shrink-0" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      </div>

      <div className="rounded-xl border border-white/10 bg-white/5 p-3.5">
        <div className="flex items-center justify-between">
          <span className="text-xs font-medium text-emerald-100/80">
            Backend API
          </span>
          <span className="inline-flex items-center gap-1.5 text-xs font-semibold">
            <span
              className={`h-2 w-2 rounded-full ${healthStatus === "online"
                ? "bg-emerald-400"
                : healthStatus === "checking"
                  ? "bg-amber-300 animate-pulse"
                  : "bg-rose-400"
                }`}
            />
            {healthStatus === "online"
              ? "Connected"
              : healthStatus === "checking"
                ? "Checking..."
                : "Offline"}
          </span>
        </div>
        <p className="mt-1.5 truncate font-mono text-[11px] text-emerald-200/60">
          {import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"}
        </p>
      </div>
    </div>
  );

  return (
    <div className="min-h-screen bg-[#F6F8F7] text-slate-900 lg:flex">
      <aside className="hidden lg:fixed lg:inset-y-0 lg:left-0 lg:z-30 lg:block lg:w-64">
        {renderSidebarContent()}
      </aside>

      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div
            className="fixed inset-0 bg-slate-950/50 backdrop-blur-xs"
            onClick={() => setMobileOpen(false)}
          />
          <div className="relative z-10 w-72 max-w-[82vw] shadow-2xl">
            <button
              type="button"
              onClick={() => setMobileOpen(false)}
              aria-label="Close navigation menu"
              className="absolute right-3 top-5 rounded-lg p-1.5 text-emerald-100 hover:bg-white/10"
            >
              <X className="h-5 w-5" />
            </button>
            {renderSidebarContent()}
          </div>
        </div>
      )}

      <div className="flex min-h-screen flex-1 flex-col lg:pl-64">
        <header className="sticky top-0 z-20 flex items-center justify-between border-b border-[#E3EBE6] bg-white/90 px-4 py-3 backdrop-blur-md lg:hidden">
          <div className="flex items-center gap-2.5">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation menu"
              className="rounded-lg border border-[#E3EBE6] bg-white p-2 text-slate-700 hover:bg-slate-50"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div>
              <p className="text-sm font-bold text-slate-900">EcoVision AI</p>
              <p className="text-[11px] font-medium text-emerald-700">
                {currentNav.label}
              </p>
            </div>
          </div>

          <span
            className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-[11px] font-semibold ${healthStatus === "online"
              ? "border-emerald-200 bg-emerald-50 text-emerald-700"
              : "border-rose-200 bg-rose-50 text-rose-700"
              }`}
          >
            <span
              className={`h-1.5 w-1.5 rounded-full ${healthStatus === "online" ? "bg-emerald-500" : "bg-rose-500"
                }`}
            />
            {healthStatus === "online" ? "API Online" : "API Offline"}
          </span>
        </header>

        <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
