"use client";

import { useState } from "react";
import {
  LayoutDashboard,
  Target,
  CheckSquare,
  CalendarDays,
  Bot,
  BarChart3,
  Settings,
  Search,
  Bell,
  Plus,
  ArrowUpRight,
  Clock,
  Flame,
  Sparkles,
  MoreHorizontal,
  Menu,
  X,
  ChevronRight,
  CircleCheck,
  Circle,
  Brain,
  Zap,
} from "lucide-react";

const navigation = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "My Goals", icon: Target },
  { name: "My Tasks", icon: CheckSquare },
  { name: "Calendar", icon: CalendarDays },
  { name: "AI Assistant", icon: Bot },
  { name: "Analytics", icon: BarChart3 },
];

const tasks = [
  {
    title: "Complete Machine Learning revision",
    category: "Learning",
    time: "10:00 AM",
    priority: "High",
    done: false,
  },
  {
    title: "Practice 5 DSA problems",
    category: "Development",
    time: "12:30 PM",
    priority: "Medium",
    done: false,
  },
  {
    title: "Review project architecture",
    category: "Project",
    time: "03:00 PM",
    priority: "High",
    done: true,
  },
  {
    title: "Read AI research paper",
    category: "Learning",
    time: "05:00 PM",
    priority: "Low",
    done: false,
  },
];

export default function Dashboard() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [mobileMenu, setMobileMenu] = useState(false);
  const [completedTasks, setCompletedTasks] = useState(
    tasks.map((task) => task.done)
  );

  const toggleTask = (index: number) => {
    setCompletedTasks((previous) =>
      previous.map((value, i) => (i === index ? !value : value))
    );
  };

  const completedCount = completedTasks.filter(Boolean).length;

  return (
    <div className="min-h-screen bg-[#f8f9fc] text-slate-900">

      {/* Mobile overlay */}
      {mobileMenu && (
        <div
          className="fixed inset-0 z-40 bg-black/40 lg:hidden"
          onClick={() => setMobileMenu(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed left-0 top-0 z-50 flex h-screen w-64 flex-col border-r border-slate-200 bg-white transition-transform duration-300 ${
          mobileMenu ? "translate-x-0" : "-translate-x-full"
        } lg:translate-x-0`}
      >
        <div className="flex h-20 items-center justify-between px-7">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-violet-600 text-white shadow-lg shadow-violet-200">
              <Brain size={23} />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight">AURA</h1>
              <p className="text-[10px] font-medium tracking-[2px] text-slate-400">
                PERSONAL AI AGENT
              </p>
            </div>
          </div>

          <button
            className="lg:hidden"
            onClick={() => setMobileMenu(false)}
          >
            <X size={20} />
          </button>
        </div>

        <div className="px-4 pt-8">
          <p className="mb-4 px-3 text-[11px] font-semibold uppercase tracking-widest text-slate-400">
            Workspace
          </p>

          <nav className="space-y-1">
            {navigation.map((item) => {
              const Icon = item.icon;
              const active = activePage === item.name;

              return (
                <button
                  key={item.name}
                  onClick={() => {
                    setActivePage(item.name);
                    setMobileMenu(false);
                  }}
                  className={`flex w-full items-center gap-3 rounded-xl px-3 py-3 text-sm font-medium transition ${
                    active
                      ? "bg-violet-50 text-violet-700"
                      : "text-slate-500 hover:bg-slate-50 hover:text-slate-900"
                  }`}
                >
                  <Icon size={19} />
                  {item.name}
                  {active && (
                    <span className="ml-auto h-2 w-2 rounded-full bg-violet-600" />
                  )}
                </button>
              );
            })}
          </nav>
        </div>

        <div className="mt-auto p-4">
          <div className="mb-4 rounded-2xl bg-gradient-to-br from-violet-600 to-indigo-700 p-4 text-white">
            <div className="mb-3 flex h-9 w-9 items-center justify-center rounded-xl bg-white/20">
              <Sparkles size={19} />
            </div>
            <h3 className="text-sm font-semibold">AURA Intelligence</h3>
            <p className="mt-2 text-xs leading-5 text-violet-100">
              Your personal AI agent is ready to help you achieve your goals.
            </p>
            <button
              onClick={() => setActivePage("AI Assistant")}
              className="mt-4 flex items-center gap-2 text-xs font-semibold"
            >
              Explore AI <ArrowUpRight size={14} />
            </button>
          </div>

          <button
            onClick={() => setActivePage("Settings")}
            className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-sm text-slate-500 hover:bg-slate-50"
          >
            <Settings size={19} />
            Settings
          </button>

          <div className="mt-3 flex items-center gap-3 border-t border-slate-100 px-2 pt-4">
            <div className="flex h-10 w-10 items-center justify-center rounded-full bg-violet-100 font-semibold text-violet-700">
              M
            </div>
            <div className="min-w-0">
              <p className="text-sm font-semibold">Mohit</p>
              <p className="text-xs text-slate-400">Personal Workspace</p>
            </div>
            <MoreHorizontal className="ml-auto text-slate-400" size={20} />
          </div>
        </div>
      </aside>

      {/* Main content */}
      <main className="min-h-screen lg:ml-64">

        {/* Topbar */}
        <header className="sticky top-0 z-30 flex h-20 items-center justify-between border-b border-slate-200 bg-white/90 px-5 backdrop-blur-xl md:px-8">

          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileMenu(true)}
              className="rounded-lg p-2 hover:bg-slate-100 lg:hidden"
            >
              <Menu size={22} />
            </button>

            <div>
              <p className="text-xs text-slate-400">Workspace / Overview</p>
              <h2 className="text-lg font-bold">{activePage}</h2>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <div className="hidden items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 md:flex">
              <Search size={16} className="text-slate-400" />
              <input
                placeholder="Search anything..."
                className="w-36 bg-transparent text-xs outline-none"
              />
              <span className="rounded bg-white px-1.5 py-1 text-[10px] text-slate-400">
                Ctrl K
              </span>
            </div>

            <button className="relative rounded-xl border border-slate-200 p-2.5 text-slate-500 hover:bg-slate-50">
              <Bell size={19} />
              <span className="absolute right-2 top-2 h-2 w-2 rounded-full bg-red-500" />
            </button>

            <div className="hidden h-10 w-10 items-center justify-center rounded-full bg-violet-100 font-semibold text-violet-700 sm:flex">
              M
            </div>
          </div>
        </header>

        {/* Dashboard */}
        <div className="mx-auto max-w-[1500px] space-y-8 p-5 md:p-8">

          {/* Welcome section */}
          <section className="flex flex-col justify-between gap-5 sm:flex-row sm:items-center">
            <div>
              <p className="mb-2 text-sm font-medium text-violet-600">
                THURSDAY, NOVEMBER 12, 2026
              </p>
              <h1 className="text-3xl font-bold tracking-tight md:text-4xl">
                Good afternoon, Mohit!
              </h1>
              <p className="mt-2 text-sm text-slate-500">
                Let's make today productive. Your goals are within reach.
              </p>
            </div>

            <button className="flex items-center justify-center gap-2 rounded-xl bg-violet-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-violet-200 transition hover:bg-violet-700">
              <Plus size={18} />
              Create New Goal
            </button>
          </section>

          {/* Stats */}
          <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">

            {[
              {
                title: "Active Goals",
                value: "04",
                change: "2 on track",
                icon: Target,
                color: "bg-violet-50 text-violet-600",
              },
              {
                title: "Total Tasks",
                value: "24",
                change: "This week",
                icon: CheckSquare,
                color: "bg-blue-50 text-blue-600",
              },
              {
                title: "Completed Tasks",
                value: `${completedCount + 12}`,
                change: "Great progress",
                icon: CircleCheck,
                color: "bg-emerald-50 text-emerald-600",
              },
              {
                title: "Productivity Streak",
                value: "07 Days",
                change: "Keep it going!",
                icon: Flame,
                color: "bg-orange-50 text-orange-600",
              },
            ].map((stat) => {
              const Icon = stat.icon;

              return (
                <div
                  key={stat.title}
                  className="rounded-2xl border border-slate-200 bg-white p-5 transition hover:-translate-y-1 hover:shadow-lg hover:shadow-slate-100"
                >
                  <div className="flex items-center justify-between">
                    <p className="text-sm font-medium text-slate-500">
                      {stat.title}
                    </p>
                    <div className={`rounded-xl p-2.5 ${stat.color}`}>
                      <Icon size={19} />
                    </div>
                  </div>

                  <h3 className="mt-5 text-3xl font-bold">{stat.value}</h3>
                  <p className="mt-2 text-xs text-slate-400">{stat.change}</p>
                </div>
              );
            })}
          </section>

          {/* Main grid */}
          <section className="grid grid-cols-1 gap-6 xl:grid-cols-3">

            {/* Tasks */}
            <div className="rounded-2xl border border-slate-200 bg-white p-6 xl:col-span-2">

              <div className="flex items-center justify-between">
                <div>
                  <h2 className="text-lg font-bold">Today's Tasks</h2>
                  <p className="mt-1 text-xs text-slate-400">
                    Your daily execution plan
                  </p>
                </div>

                <button className="flex items-center gap-1 text-xs font-semibold text-violet-600 hover:text-violet-800">
                  View all <ChevronRight size={15} />
                </button>
              </div>

              <div className="mt-6 space-y-3">
                {tasks.map((task, index) => {
                  const done = completedTasks[index];

                  return (
                    <div
                      key={task.title}
                      className="flex items-center gap-3 rounded-xl border border-slate-100 p-4 transition hover:border-violet-200 hover:bg-violet-50/30"
                    >
                      <button
                        onClick={() => toggleTask(index)}
                        className="shrink-0"
                      >
                        {done ? (
                          <CircleCheck
                            size={21}
                            className="text-emerald-500"
                          />
                        ) : (
                          <Circle
                            size={21}
                            className="text-slate-300"
                          />
                        )}
                      </button>

                      <div className="min-w-0 flex-1">
                        <p
                          className={`truncate text-sm font-semibold ${
                            done
                              ? "text-slate-400 line-through"
                              : "text-slate-700"
                          }`}
                        >
                          {task.title}
                        </p>
                        <p className="mt-1 text-xs text-slate-400">
                          {task.category}
                        </p>
                      </div>

                      <div className="hidden items-center gap-2 sm:flex">
                        <span
                          className={`rounded-lg px-2.5 py-1 text-[10px] font-semibold ${
                            task.priority === "High"
                              ? "bg-red-50 text-red-500"
                              : task.priority === "Medium"
                              ? "bg-orange-50 text-orange-500"
                              : "bg-blue-50 text-blue-500"
                          }`}
                        >
                          {task.priority}
                        </span>

                        <span className="flex items-center gap-1 text-xs text-slate-400">
                          <Clock size={13} />
                          {task.time}
                        </span>
                      </div>
                    </div>
                  );
                })}
              </div>

              <button className="mt-5 flex w-full items-center justify-center gap-2 rounded-xl border border-dashed border-slate-300 py-3 text-xs font-semibold text-slate-500 transition hover:border-violet-400 hover:text-violet-600">
                <Plus size={15} />
                Add New Task
              </button>
            </div>

            {/* AI Insights */}
            <div className="rounded-2xl border border-slate-200 bg-white p-6">
              <div className="flex items-center gap-2">
                <div className="rounded-lg bg-violet-100 p-2 text-violet-600">
                  <Sparkles size={18} />
                </div>
                <h2 className="text-lg font-bold">AURA Insights</h2>
              </div>

              <div className="mt-6 rounded-xl bg-gradient-to-br from-violet-50 to-indigo-50 p-4">
                <div className="flex items-center gap-2 text-violet-700">
                  <Zap size={16} />
                  <span className="text-xs font-bold">AI RECOMMENDATION</span>
                </div>

                <p className="mt-3 text-sm font-semibold leading-6 text-slate-800">
                  Focus on your Machine Learning revision today.
                </p>

                <p className="mt-2 text-xs leading-5 text-slate-500">
                  Based on your current goals and task priorities, completing
                  this task could improve your preparation.
                </p>
              </div>

              <div className="mt-5 space-y-4">
                <div>
                  <div className="mb-2 flex justify-between text-xs">
                    <span className="font-medium text-slate-500">
                      Daily Progress
                    </span>
                    <span className="font-bold text-violet-600">65%</span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                    <div className="h-full w-[65%] rounded-full bg-violet-600" />
                  </div>
                </div>

                <div>
                  <div className="mb-2 flex justify-between text-xs">
                    <span className="font-medium text-slate-500">
                      Weekly Progress
                    </span>
                    <span className="font-bold text-emerald-600">78%</span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                    <div className="h-full w-[78%] rounded-full bg-emerald-500" />
                  </div>
                </div>
              </div>

              <button className="mt-6 flex w-full items-center justify-center gap-2 rounded-xl bg-slate-900 py-3 text-xs font-semibold text-white transition hover:bg-violet-700">
                <Bot size={16} />
                Talk to AURA
              </button>
            </div>
          </section>

          {/* Goals */}
          <section>
            <div className="mb-5 flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold">Your Active Goals</h2>
                <p className="mt-1 text-xs text-slate-400">
                  Stay focused on what matters
                </p>
              </div>

              <button className="text-xs font-semibold text-violet-600">
                View all goals →
              </button>
            </div>

            <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">

              {[
                {
                  title: "Master Machine Learning",
                  category: "Education",
                  progress: 72,
                  deadline: "30 Nov 2026",
                  color: "bg-violet-600",
                },
                {
                  title: "Improve DSA Skills",
                  category: "Development",
                  progress: 55,
                  deadline: "15 Dec 2026",
                  color: "bg-blue-600",
                },
                {
                  title: "Complete AURA Project",
                  category: "Major Project",
                  progress: 80,
                  deadline: "20 Dec 2026",
                  color: "bg-emerald-600",
                },
              ].map((goal) => (
                <div
                  key={goal.title}
                  className="rounded-2xl border border-slate-200 bg-white p-5 transition hover:shadow-lg hover:shadow-slate-100"
                >
                  <div className="flex items-center justify-between">
                    <span className="rounded-lg bg-slate-100 px-3 py-1.5 text-[10px] font-semibold text-slate-500">
                      {goal.category}
                    </span>
                    <MoreHorizontal size={19} className="text-slate-400" />
                  </div>

                  <h3 className="mt-5 text-base font-bold">{goal.title}</h3>

                  <div className="mt-5 flex items-center justify-between text-xs">
                    <span className="text-slate-400">Progress</span>
                    <span className="font-bold text-slate-700">
                      {goal.progress}%
                    </span>
                  </div>

                  <div className="mt-2 h-2 overflow-hidden rounded-full bg-slate-100">
                    <div
                      className={`h-full rounded-full ${goal.color}`}
                      style={{ width: `${goal.progress}%` }}
                    />
                  </div>

                  <div className="mt-5 flex items-center justify-between border-t border-slate-100 pt-4">
                    <span className="flex items-center gap-1.5 text-xs text-slate-400">
                      <CalendarDays size={14} />
                      {goal.deadline}
                    </span>
                    <ArrowUpRight size={17} className="text-slate-400" />
                  </div>
                </div>
              ))}
            </div>
          </section>

          {/* Footer */}
          <footer className="border-t border-slate-200 py-6 text-center text-xs text-slate-400">
            AURA — Autonomous Reinforcement Learning-Based Personal AI Agent
            <p className="mt-1">Your goals. Your journey. Your intelligence.</p>
          </footer>

        </div>
      </main>
    </div>
  );
}