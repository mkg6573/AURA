
import { useEffect, useState } from "react";
import {
  Target,
  ListTodo,
  CheckCircle2,
  TrendingUp,
  Clock,
  Sparkles,
  BrainCircuit,
  ArrowRight,
  RefreshCw,
  LoaderCircle,
} from "lucide-react";
import { Link } from "react-router-dom";
import api from "../api/axios";
import toast from "react-hot-toast";

export default function Dashboard() {
  const [user, setUser] = useState(null);
  const [stats, setStats] = useState(null);
  const [analytics, setAnalytics] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  async function loadDashboard() {
    setLoading(true);
    setError(false);

    try {
      const [u, s, a, t] = await Promise.all([
        api.get("/users/me"),
        api.get("/dashboard/stats"),
        api.get("/analytics/rl"),
        api.get("/tasks"),
      ]);

      setUser(u.data);
      setStats(s.data);
      setAnalytics(a.data);
      setTasks(t.data);
    } catch {
      setError(true);
      toast.error("Unable to load dashboard");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadDashboard();
  }, []);

  const cards = [
    {
      label: "Total Goals",
      value: stats?.total_goals,
      icon: Target,
      color: "text-violet-400",
      background: "bg-violet-500/10",
    },
    {
      label: "Total Tasks",
      value: stats?.total_tasks,
      icon: ListTodo,
      color: "text-cyan-400",
      background: "bg-cyan-500/10",
    },
    {
      label: "Completed Tasks",
      value: stats?.completed_tasks,
      icon: CheckCircle2,
      color: "text-emerald-400",
      background: "bg-emerald-500/10",
    },
    {
      label: "Completion Rate",
      value:
        stats?.completion_rate != null
          ? `${stats.completion_rate}%`
          : null,
      icon: TrendingUp,
      color: "text-amber-400",
      background: "bg-amber-500/10",
    },
  ];

  const taskOverview = [
    {
      label: "Pending",
      value: stats?.pending_tasks,
      color: "bg-amber-400",
    },
    {
      label: "In Progress",
      value: stats?.in_progress_tasks,
      color: "bg-cyan-400",
    },
    {
      label: "Completed",
      value: stats?.completed_tasks,
      color: "bg-emerald-400",
    },
    {
      label: "Cancelled",
      value: stats?.cancelled_tasks,
      color: "bg-red-400",
    },
  ];

  const statusColors = {
    pending: "bg-amber-500/10 text-amber-400",
    in_progress: "bg-cyan-500/10 text-cyan-400",
    completed: "bg-emerald-500/10 text-emerald-400",
    cancelled: "bg-red-500/10 text-red-400",
  };

  return (
    <div className="aura-page">

      {/* Welcome Section */}

      <div className="flex flex-wrap items-center justify-between gap-4 mb-8">
        <div>
          <div className="flex items-center gap-2 text-violet-400 mb-3">
            <Sparkles size={18} />
            <span className="text-sm tracking-wider">
              PERSONAL AI WORKSPACE
            </span>
          </div>

          <h1 className="text-3xl md:text-4xl font-bold">
            Welcome, {user?.name || "User"}
          </h1>

          <p className="text-slate-400 mt-2">
            Monitor your goals, tasks and learning performance.
          </p>
        </div>

        <button
          onClick={loadDashboard}
          disabled={loading}
          className="aura-secondary flex items-center gap-2"
        >
          <RefreshCw
            size={17}
            className={loading ? "animate-spin" : ""}
          />
          Refresh
        </button>
      </div>

      {/* Loading State */}

      {loading && (
        <div className="flex items-center gap-3 text-violet-400 mb-6">
          <LoaderCircle size={22} className="animate-spin" />
          Loading your workspace...
        </div>
      )}

      {/* Error State */}

      {error && (
        <div className="border border-red-500/30 bg-red-500/10 text-red-300 rounded-xl p-4 mb-6">
          Unable to retrieve dashboard data. Make sure your
          backend is running and click Refresh.
        </div>
      )}

      {/* AI Planner Banner */}

      <div className="relative overflow-hidden rounded-2xl border border-violet-500/20 bg-gradient-to-r from-violet-950 via-[#1e1b4b] to-[#111827] p-6 md:p-8 mb-8">
        <div className="flex flex-wrap items-center justify-between gap-6">
          <div className="max-w-xl">
            <div className="flex items-center gap-2 text-violet-300 mb-3">
              <BrainCircuit size={24} />
              <span className="text-sm font-medium">
                AURA INTELLIGENCE
              </span>
            </div>

            <h2 className="text-2xl md:text-3xl font-bold mb-3">
              Turn your goals into action.
            </h2>

            <p className="text-slate-300 leading-relaxed">
              Let AURA analyze your goals, generate personalized
              tasks and adapt your schedule using reinforcement
              learning.
            </p>

            <Link
              to="/goals"
              className="aura-button inline-flex items-center gap-2 mt-5"
            >
              <Sparkles size={18} />
              Generate AI Plan
              <ArrowRight size={18} />
            </Link>
          </div>

          <BrainCircuit
            size={120}
            strokeWidth={1}
            className="hidden xl:block text-violet-400/40"
          />
        </div>
      </div>

      {/* Statistics Cards */}

      <div className="grid sm:grid-cols-2 xl:grid-cols-4 gap-5">
        {cards.map(
          ({ label, value, icon: Icon, color, background }) => (
            <div
              key={label}
              className="aura-card hover:border-violet-500/40 transition"
            >
              <div
                className={`inline-flex p-3 rounded-xl ${background}`}
              >
                <Icon className={color} size={27} />
              </div>

              <p className="text-slate-400 text-sm mt-5">
                {label}
              </p>

              <h2 className="text-3xl font-bold mt-2">
                {value ?? "—"}
              </h2>
            </div>
          )
        )}
      </div>

      {/* Task Overview and RL Performance */}

      <div className="grid lg:grid-cols-2 gap-6 mt-8">

        {/* Task Overview */}

        <div className="aura-card">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold">
              Task Overview
            </h2>

            <ListTodo size={22} className="text-cyan-400" />
          </div>

          {taskOverview.map(({ label, value, color }) => {
            const percentage = stats?.total_tasks
              ? ((value || 0) / stats.total_tasks) * 100
              : 0;

            return (
              <div key={label} className="mb-6">
                <div className="flex justify-between mb-2">
                  <span className="text-slate-400 text-sm">
                    {label}
                  </span>

                  <span className="font-medium">
                    {value ?? "—"}
                  </span>
                </div>

                <div className="h-2.5 rounded-full bg-slate-800 overflow-hidden">
                  <div
                    className={`h-full ${color} rounded-full transition-all duration-500`}
                    style={{
                      width: `${Math.min(100, percentage)}%`,
                    }}
                  />
                </div>
              </div>
            );
          })}

          <Link
            to="/tasks"
            className="inline-flex items-center gap-2 text-violet-400 text-sm hover:text-violet-300"
          >
            Manage Tasks
            <ArrowRight size={16} />
          </Link>
        </div>

        {/* Reinforcement Learning */}

        <div className="aura-card">
          <div className="flex items-center justify-between mb-6">
            <h2 className="text-xl font-bold">
              Reinforcement Learning
            </h2>

            <BrainCircuit
              size={25}
              className="text-violet-400"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="bg-[#0b1120] rounded-xl p-4">
              <p className="text-sm text-slate-400">
                Total Reward
              </p>

              <h3 className="text-3xl font-bold text-emerald-400 mt-3">
                {analytics?.total_reward ?? "—"}
              </h3>
            </div>

            <div className="bg-[#0b1120] rounded-xl p-4">
              <p className="text-sm text-slate-400">
                Average Reward
              </p>

              <h3 className="text-3xl font-bold text-violet-400 mt-3">
                {analytics?.average_reward != null
                  ? Number(analytics.average_reward).toFixed(2)
                  : "—"}
              </h3>
            </div>
          </div>

          <div className="mt-5 bg-violet-500/5 border border-violet-500/15 rounded-xl p-4">
            <div className="flex items-center gap-2 text-violet-300 mb-2">
              <Sparkles size={17} />
              Adaptive Learning
            </div>

            <p className="text-sm text-slate-400 leading-relaxed">
              AURA uses your task outcomes and feedback to
              improve future decisions and personalize your
              planning experience.
            </p>
          </div>

          <Link
            to="/analytics"
            className="inline-flex items-center gap-2 text-violet-400 text-sm mt-5 hover:text-violet-300"
          >
            View Detailed Analytics
            <ArrowRight size={16} />
          </Link>
        </div>
      </div>

      {/* Recent Tasks */}

      <div className="aura-card mt-8">
        <div className="flex items-center justify-between gap-3 mb-5">
          <h2 className="text-xl font-bold">
            Recent Tasks
          </h2>

          <Link
            to="/tasks"
            className="flex items-center gap-2 text-violet-400 text-sm"
          >
            View All
            <ArrowRight size={16} />
          </Link>
        </div>

        {tasks.length === 0 && !loading && !error && (
          <div className="text-center py-10">
            <ListTodo
              size={40}
              className="mx-auto text-slate-600 mb-4"
            />

            <p className="text-slate-400">
              No tasks available.
            </p>

            <Link
              to="/goals"
              className="inline-block text-violet-400 mt-3"
            >
              Generate your first AI plan
            </Link>
          </div>
        )}

        {tasks.slice(0, 6).map((task) => (
          <div
            key={task.id}
            className="flex items-center justify-between gap-4 py-4 border-b border-slate-800 last:border-0"
          >
            <div className="flex items-center gap-3 min-w-0">
              <div className="bg-violet-500/10 p-3 rounded-xl shrink-0">
                <Clock
                  size={19}
                  className="text-violet-400"
                />
              </div>

              <div className="min-w-0">
                <p className="font-medium break-words">
                  {task.title}
                </p>

                <p className="text-sm text-slate-400 mt-1">
                  Priority: {task.priority || "medium"}
                </p>
              </div>
            </div>

            <span
              className={`text-xs px-3 py-1.5 rounded-full capitalize shrink-0 ${
                statusColors[task.status] ||
                "bg-slate-800 text-slate-400"
              }`}
            >
              {task.status?.replaceAll("_", " ")}
            </span>
          </div>
        ))}
      </div>

      {/* Footer */}

      <footer className="text-center text-xs text-slate-500 mt-10 pb-4">
        AURA — Autonomous Reinforcement Learning Based
        Personal AI Agent
      </footer>
    </div>
  );
}
