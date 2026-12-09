import { NavLink, Outlet, useNavigate } from "react-router-dom";
import {
  BrainCircuit, LayoutDashboard, Target, ListTodo,
  CalendarDays, ChartNoAxesCombined, Sparkles,
  LogOut, Menu
} from "lucide-react";
import { useState } from "react";

const links = [
  { name: "Dashboard", path: "/dashboard", icon: LayoutDashboard },
  { name: "AI Goals", path: "/goals", icon: Target },
  { name: "Tasks", path: "/tasks", icon: ListTodo },
  { name: "Analytics", path: "/analytics", icon: ChartNoAxesCombined },
  { name: "Reflection", path: "/reflection", icon: Sparkles },
  { name: "Calendar", path: "/calendar", icon: CalendarDays },
];

export default function DashboardLayout() {
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);

  function logout() {
    localStorage.removeItem("aura_token");
    navigate("/login", { replace: true });
  }

  return (
    <div className="min-h-screen bg-[#080c16]">
      <button
        onClick={() => setOpen(!open)}
        className="lg:hidden fixed top-4 right-4 z-50 bg-violet-600 p-3 rounded-xl"
      >
        <Menu />
      </button>

      <aside className={`fixed top-0 left-0 h-screen w-64 z-40
        bg-[#101624] border-r border-slate-800 flex flex-col
        transition-transform lg:translate-x-0
        ${open ? "translate-x-0" : "-translate-x-full"}`}>

        <div className="p-7 border-b border-slate-800">
          <div className="flex items-center gap-3">
            <BrainCircuit size={36} className="text-violet-400" />
            <h1 className="text-3xl font-bold tracking-widest">AURA</h1>
          </div>
          <p className="text-xs text-slate-400 mt-3">
            PERSONAL AI AGENT
          </p>
        </div>

        <nav className="flex-1 p-4 space-y-2">
          {links.map(({ name, path, icon: Icon }) => (
            <NavLink
              key={path}
              to={path}
              onClick={() => setOpen(false)}
              className={({ isActive }) =>
                `flex items-center gap-3 px-4 py-3 rounded-xl transition ${
                  isActive
                    ? "bg-violet-600/20 text-violet-300"
                    : "text-slate-400 hover:bg-slate-800 hover:text-white"
                }`
              }
            >
              <Icon size={21} />
              {name}
            </NavLink>
          ))}
        </nav>

        <div className="p-5 border-t border-slate-800">
          <p className="text-xs text-emerald-400 mb-4">
            ● AURA Workspace
          </p>
          <button
            onClick={logout}
            className="flex items-center gap-3 text-red-400 p-3 w-full hover:bg-red-500/10 rounded-xl"
          >
            <LogOut size={20} />
            Logout
          </button>
        </div>
      </aside>

      <main className="lg:ml-64 min-h-screen">
        <Outlet />
      </main>
    </div>
  );
}