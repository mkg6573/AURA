import { useEffect, useState } from "react";
import {
  LayoutDashboard,
  Target,
  CheckSquare,
  CalendarDays,
  Bot,
  BarChart3,
  Settings,
  LogOut,
  Bell,
  Search,
  Plus,
  ArrowUpRight,
  Clock,
  CheckCircle2,
  Circle,
  Sparkles,
  MoreHorizontal,
  Flame,
  Menu,
  X,
  Loader2,
  RefreshCw,
} from "lucide-react";

import { useNavigate } from "react-router-dom";
import api from "../services/api";

const navigation = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "My Goals", icon: Target },
  { name: "My Tasks", icon: CheckSquare },
  { name: "Calendar", icon: CalendarDays },
  { name: "AI Assistant", icon: Bot },
  { name: "Analytics", icon: BarChart3 },
];

function Dashboard() {
  const navigate = useNavigate();

  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [updatingTask, setUpdatingTask] = useState(null);

  const fetchTasks = async () => {
    try {
      setLoading(true);
      setError("");

      const response = await api.get("/tasks");

      // Support both direct arrays and wrapped API responses.
      const taskData = Array.isArray(response.data)
        ? response.data
        : response.data?.tasks || response.data?.items || [];

      setTasks(taskData);
    } catch (err) {
      if (err.response?.status === 401) {
        localStorage.removeItem("aura_token");
        navigate("/login");
        return;
      }

      setError(
        err.response?.data?.detail ||
          "Unable to load tasks. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTasks();
  }, []);

  const handleLogout = () => {
    localStorage.removeItem("aura_token");
    navigate("/login");
  };

  const getTaskId = (task) =>
    task.id ?? task.task_id;

  const isCompleted = (task) => {
    const status = String(task.status || "").toLowerCase();

    return (
      status === "completed" ||
      status === "complete" ||
      task.completed === true ||
      task.is_completed === true
    );
  };

  const completedCount = tasks.filter(isCompleted).length;
  const pendingCount = tasks.length - completedCount;

  const toggleTask = async (task) => {
    const taskId = getTaskId(task);

    if (taskId == null) {
      setError("This task does not have a valid ID.");
      return;
    }

    const wasCompleted = isCompleted(task);

    // Optimistic UI update.
    setTasks((previous) =>
      previous.map((item) =>
        getTaskId(item) === taskId
          ? {
              ...item,
              status: wasCompleted ? "pending" : "completed",
            }
          : item
      )
    );

    setUpdatingTask(taskId);
    setError("");

    try {
      await api.patch(`/tasks/${taskId}`, {
        status: wasCompleted ? "pending" : "completed",
      });
    } catch (err) {
      // Restore server state if the update fails.
      await fetchTasks();

      setError(
        err.response?.data?.detail ||
          "Unable to update task. Please try again."
      );
    } finally {
      setUpdatingTask(null);
    }
  };

  const formatTime = (value) => {
    if (!value) return "No time set";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return String(value);

    return date.toLocaleTimeString("en-IN", {
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  return (
    <div className="min-h-screen bg-[#F7F8FC] flex">

      {sidebarOpen && (
        <div
          className="fixed inset-0 bg-black/30 z-40 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed lg:static inset-y-0 left-0 z-50 w-64 bg-white border-r border-gray-100 flex flex-col transition-transform duration-300 ${
          sidebarOpen
            ? "translate-x-0"
            : "-translate-x-full lg:translate-x-0"
        }`}
      >
        <div className="h-20 flex items-center justify-between px-7 border-b border-gray-100">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-purple-600 flex items-center justify-center">
              <Sparkles className="text-white" size={23} />
            </div>
            <span className="text-2xl font-bold text-gray-900">AURA</span>
          </div>

          <button
            className="lg:hidden text-gray-500"
            onClick={() => setSidebarOpen(false)}
          >
            <X size={22} />
          </button>
        </div>

        <div className="px-5 py-7 flex-1">
          <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider px-3 mb-4">
            Workspace
          </p>

          <nav className="space-y-2">
            {navigation.map((item, index) => (
              <button
                key={item.name}
                onClick={() => {
                  if (index !== 0) {
                    alert(`${item.name} page will be connected next.`);
                  }
                  setSidebarOpen(false);
                }}
                className={`w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition ${
                  index === 0
                    ? "bg-purple-50 text-purple-700"
                    : "text-gray-500 hover:bg-gray-50 hover:text-gray-900"
                }`}
              >
                <item.icon size={19} />
                {item.name}

                {item.name === "AI Assistant" && (
                  <span className="ml-auto text-[10px] bg-purple-100 text-purple-600 px-2 py-1 rounded-full">
                    AI
                  </span>
                )}
              </button>
            ))}
          </nav>

          <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider px-3 mt-10 mb-4">
            Preferences
          </p>

          <button className="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium text-gray-500 hover:bg-gray-50">
            <Settings size={19} />
            Settings
          </button>
        </div>

        <div className="p-5 border-t border-gray-100">
          <div className="flex items-center gap-3 p-3 rounded-xl bg-gray-50">
            <div className="w-10 h-10 rounded-full bg-purple-200 flex items-center justify-center text-purple-700 font-bold">
              M
            </div>

            <div className="flex-1 min-w-0">
              <p className="text-sm font-semibold text-gray-800">My Account</p>
              <p className="text-xs text-gray-400">Personal Workspace</p>
            </div>

            <button
              onClick={handleLogout}
              title="Logout"
              className="text-gray-400 hover:text-red-500"
            >
              <LogOut size={18} />
            </button>
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="flex-1 min-w-0">

        {/* Header */}
        <header className="h-20 bg-white border-b border-gray-100 flex items-center justify-between px-5 md:px-8 lg:px-10">
          <div className="flex items-center gap-4">
            <button
              onClick={() => setSidebarOpen(true)}
              className="lg:hidden text-gray-600"
            >
              <Menu size={23} />
            </button>

            <div>
              <h2 className="text-lg font-bold text-gray-900">
                Dashboard
              </h2>
              <p className="text-xs text-gray-400 hidden sm:block">
                Your personal productivity space
              </p>
            </div>
          </div>

          <div className="flex items-center gap-3 md:gap-5">
            <div className="hidden md:flex items-center gap-2 bg-gray-50 rounded-xl px-4 py-2.5 w-56">
              <Search size={17} className="text-gray-400" />
              <input
                placeholder="Search anything..."
                className="bg-transparent outline-none text-sm w-full"
              />
            </div>

            <button className="relative w-10 h-10 rounded-xl bg-gray-50 flex items-center justify-center text-gray-500">
              <Bell size={19} />
            </button>

            <div className="w-10 h-10 rounded-full bg-purple-100 text-purple-700 font-bold flex items-center justify-center">
              M
            </div>
          </div>
        </header>

        <div className="p-5 md:p-8 lg:p-10 max-w-[1600px] mx-auto">

          {/* Welcome */}
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-5 mb-8">
            <div>
              <h1 className="text-2xl md:text-3xl font-bold text-gray-900">
                Welcome back! 👋
              </h1>

              <p className="text-gray-500 mt-2 text-sm">
                Here's your productivity overview.
              </p>
            </div>

            <button
              onClick={fetchTasks}
              disabled={loading}
              className="flex items-center justify-center gap-2 bg-purple-600 hover:bg-purple-700 disabled:opacity-60 text-white px-5 py-3 rounded-xl font-semibold text-sm shadow-lg shadow-purple-200 transition"
            >
              <RefreshCw size={17} />
              Refresh Data
            </button>
          </div>

          {/* Statistics */}
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-5 mb-8">

            <StatCard
              title="Total Tasks"
              value={tasks.length}
              icon={CheckSquare}
              color="bg-purple-100 text-purple-600"
            />

            <StatCard
              title="Completed Tasks"
              value={completedCount}
              icon={CheckCircle2}
              color="bg-green-100 text-green-600"
            />

            <StatCard
              title="Pending Tasks"
              value={pendingCount}
              icon={Clock}
              color="bg-orange-100 text-orange-600"
            />

          </div>

          {/* Tasks */}
          <section className="bg-white border border-gray-100 rounded-2xl p-6">

            <div className="flex items-center justify-between mb-6">
              <div>
                <h2 className="text-lg font-bold text-gray-900">
                  My Tasks
                </h2>

                <p className="text-sm text-gray-400 mt-1">
                  Tasks retrieved from your AURA account.
                </p>
              </div>

              <span className="text-sm font-semibold text-purple-600">
                {tasks.length} tasks
              </span>
            </div>

            {loading && (
              <div className="py-16 flex flex-col items-center justify-center text-gray-400">
                <Loader2 className="animate-spin text-purple-600 mb-3" size={30} />
                <p className="text-sm">Loading your tasks...</p>
              </div>
            )}

            {!loading && error && (
              <div className="bg-red-50 text-red-600 rounded-xl p-5 text-sm">
                {error}

                <button
                  onClick={fetchTasks}
                  className="block mt-3 font-semibold underline"
                >
                  Try again
                </button>
              </div>
            )}

            {!loading && !error && tasks.length === 0 && (
              <div className="py-16 text-center">
                <div className="w-16 h-16 bg-purple-50 text-purple-600 rounded-2xl flex items-center justify-center mx-auto mb-4">
                  <CheckSquare size={28} />
                </div>

                <h3 className="font-bold text-gray-800">
                  No tasks found
                </h3>

                <p className="text-sm text-gray-400 mt-2">
                  Your tasks will appear here when they are created.
                </p>
              </div>
            )}

            {!loading && !error && tasks.length > 0 && (
              <div className="space-y-3">
                {tasks.map((task, index) => {
                  const completed = isCompleted(task);
                  const taskId = getTaskId(task);

                  return (
                    <div
                      key={taskId ?? index}
                      className="flex items-center gap-4 p-4 rounded-xl bg-gray-50 hover:bg-purple-50/50 transition"
                    >
                      <button
                        disabled={updatingTask === taskId}
                        onClick={() => toggleTask(task)}
                        className={
                          completed
                            ? "text-green-500"
                            : "text-gray-300 hover:text-purple-600"
                        }
                      >
                        {updatingTask === taskId ? (
                          <Loader2 size={22} className="animate-spin" />
                        ) : completed ? (
                          <CheckCircle2 size={22} />
                        ) : (
                          <Circle size={22} />
                        )}
                      </button>

                      <div className="flex-1 min-w-0">
                        <p
                          className={`text-sm font-semibold ${
                            completed
                              ? "text-gray-400 line-through"
                              : "text-gray-800"
                          }`}
                        >
                          {task.title || task.name || "Untitled task"}
                        </p>

                        <p className="text-xs text-gray-400 mt-1">
                          {task.description || task.category || "AURA Task"}
                        </p>
                      </div>

                      <div className="hidden sm:flex items-center gap-2 text-xs text-gray-400">
                        <Clock size={14} />
                        {formatTime(
                          task.scheduled_at ||
                          task.due_date ||
                          task.start_time
                        )}
                      </div>

                      <span
                        className={`text-xs px-3 py-1.5 rounded-full ${
                          completed
                            ? "bg-green-100 text-green-700"
                            : "bg-orange-100 text-orange-700"
                        }`}
                      >
                        {completed ? "Completed" : "Pending"}
                      </span>

                      <button className="text-gray-300 hover:text-gray-600">
                        <MoreHorizontal size={19} />
                      </button>
                    </div>
                  );
                })}
              </div>
            )}

          </section>

          {/* AI Insights */}
          <section className="relative overflow-hidden bg-gradient-to-br from-[#351078] to-[#8128CE] rounded-2xl p-7 text-white mt-6">
            <div className="relative flex flex-col md:flex-row md:items-center justify-between gap-6">
              <div>
                <div className="flex items-center gap-2 mb-4">
                  <Sparkles size={23} />
                  <h2 className="font-bold text-lg">AURA Insights</h2>
                </div>

                <h3 className="text-xl font-bold">
                  Every small step moves you forward.
                </h3>

                <p className="text-sm text-purple-100 mt-3 max-w-xl leading-6">
                  You currently have {pendingCount} pending tasks and have
                  completed {completedCount} tasks. Keep making progress
                  towards your goals.
                </p>
              </div>

              <button
                onClick={() => alert("AI Assistant will be connected next.")}
                className="bg-white text-purple-700 rounded-xl py-3 px-6 font-semibold text-sm hover:bg-purple-50 transition whitespace-nowrap"
              >
                Talk to AURA <ArrowUpRight size={16} className="inline ml-1" />
              </button>
            </div>
          </section>

          <p className="text-center text-xs text-gray-400 mt-8">
            AURA — Autonomous Reinforcement Learning-Based Personal AI Agent
          </p>

        </div>
      </main>
    </div>
  );
}

function StatCard({ title, value, icon: Icon, color }) {
  return (
    <div className="bg-white rounded-2xl border border-gray-100 p-5 hover:shadow-lg transition">
      <div className="flex justify-between items-center">
        <div>
          <p className="text-sm text-gray-500 font-medium">{title}</p>
          <h3 className="text-3xl font-bold text-gray-900 mt-3">
            {value}
          </h3>
        </div>

        <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${color}`}>
          <Icon size={22} />
        </div>
      </div>
    </div>
  );
}

export default Dashboard;