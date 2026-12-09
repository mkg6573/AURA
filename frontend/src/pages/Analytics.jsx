
import { useEffect, useState } from "react";
import {
  BrainCircuit, TrendingUp, Award, Activity, RefreshCw
} from "lucide-react";
import {
  AreaChart, Area, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer
} from "recharts";
import toast from "react-hot-toast";
import api from "../api/axios";

export default function Analytics() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  async function loadAnalytics() {
    setLoading(true);

    try {
      const response = await api.get("/analytics/rl");
      setData(response.data);
    } catch {
      toast.error("Unable to load analytics");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadAnalytics();
  }, []);

  const history = (data?.reward_history || []).map(
    (item, index) => ({
      ...item,
      step: index + 1,
    })
  );

  const distribution = data?.action_distribution || {};

  const actions = Array.isArray(distribution)
    ? distribution.map((item) => ({
        name: item.action || item.rl_action || item.name,
        count: item.count,
      }))
    : Object.entries(distribution).map(([name, count]) => ({
        name: name.replaceAll("_", " "),
        count,
      }));

  const cards = [
    {
      title: "Total Reward",
      value: data?.total_reward,
      icon: Award,
      color: "text-emerald-400",
    },
    {
      title: "Average Reward",
      value: data?.average_reward,
      icon: Activity,
      color: "text-violet-400",
    },
    {
      title: "Success Rate",
      value: data?.success_rate != null
        ? `${data.success_rate}%`
        : "—",
      icon: TrendingUp,
      color: "text-cyan-400",
    },
    {
      title: "Recorded Outcomes",
      value: data ? history.length : null,
      icon: BrainCircuit,
      color: "text-amber-400",
    },
  ];

  const tooltipStyle = {
    backgroundColor: "#111827",
    border: "1px solid #334155",
    borderRadius: "12px",
    color: "#ffffff",
  };

  return (
    <div className="aura-page">
      <div className="flex justify-between items-center gap-4 mb-3">
        <div className="flex items-center gap-3">
          <BrainCircuit size={32} className="text-violet-400" />
          <h1 className="text-3xl font-bold">RL Analytics</h1>
        </div>

        <button
          onClick={loadAnalytics}
          disabled={loading}
          className="aura-secondary flex items-center gap-2"
        >
          <RefreshCw size={17} />
          Refresh
        </button>
      </div>

      <p className="text-slate-400 mb-8">
        Monitor how AURA learns from your task outcomes.
      </p>

      {loading && (
        <p className="text-violet-400 mb-5">
          Loading learning analytics...
        </p>
      )}

      <div className="grid sm:grid-cols-2 xl:grid-cols-4 gap-5">
        {cards.map(({ title, value, icon: Icon, color }) => (
          <div className="aura-card" key={title}>
            <Icon size={28} className={color} />
            <p className="text-slate-400 mt-4">{title}</p>
            <h2 className="text-3xl font-bold mt-2">
              {typeof value === "number"
                ? Number(value.toFixed(3))
                : value ?? "—"}
            </h2>
          </div>
        ))}
      </div>

      <div className="aura-card mt-7">
        <h2 className="text-xl font-bold mb-2">
          Cumulative Reward
        </h2>

        <p className="text-sm text-slate-400 mb-6">
          Total accumulated reward across recorded experiences.
        </p>

        {history.length > 0 ? (
          <ResponsiveContainer width="100%" height={320}>
            <AreaChart data={history}>
              <defs>
                <linearGradient
                  id="rewardGradient"
                  x1="0" y1="0" x2="0" y2="1"
                >
                  <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.6} />
                  <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0} />
                </linearGradient>
              </defs>

              <CartesianGrid stroke="#263246" strokeDasharray="3 3" />
              <XAxis dataKey="step" stroke="#94a3b8" />
              <YAxis stroke="#94a3b8" />
              <Tooltip contentStyle={tooltipStyle} />

              <Area
                type="monotone"
                dataKey="cumulative_reward"
                name="Cumulative Reward"
                stroke="#a78bfa"
                strokeWidth={3}
                fill="url(#rewardGradient)"
              />
            </AreaChart>
          </ResponsiveContainer>
        ) : (
          <p className="text-slate-400">
            No reward history available yet.
          </p>
        )}
      </div>

      <div className="aura-card mt-7">
        <h2 className="text-xl font-bold mb-6">
          RL Action Distribution
        </h2>

        {actions.length > 0 ? (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart
              data={actions}
              layout="vertical"
              margin={{ left: 45, right: 20 }}
            >
              <CartesianGrid stroke="#263246" strokeDasharray="3 3" />
              <XAxis type="number" stroke="#94a3b8" />
              <YAxis
                type="category"
                dataKey="name"
                width={125}
                stroke="#94a3b8"
                tick={{ fontSize: 11 }}
              />
              <Tooltip contentStyle={tooltipStyle} />
              <Bar
                dataKey="count"
                name="Tasks"
                fill="#8b5cf6"
                radius={[0, 6, 6, 0]}
              />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <p className="text-slate-400">
            No RL actions recorded.
          </p>
        )}
      </div>

      <div className="aura-card mt-7">
        <h2 className="text-xl font-bold mb-5">
          Recent Learning Experiences
        </h2>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">
            <thead className="text-slate-400">
              <tr>
                <th className="p-3">Task ID</th>
                <th className="p-3">Outcome</th>
                <th className="p-3">Reward</th>
                <th className="p-3">Cumulative</th>
              </tr>
            </thead>

            <tbody>
              {history.slice(-10).reverse().map((item) => (
                <tr
                  key={item.outcome_id || item.step}
                  className="border-t border-slate-800"
                >
                  <td className="p-3">#{item.task_id}</td>
                  <td className="p-3">{item.result}</td>
                  <td className={`p-3 ${
                    item.reward > 0
                      ? "text-emerald-400"
                      : "text-red-400"
                  }`}>
                    {item.reward > 0 ? "+" : ""}
                    {item.reward}
                  </td>
                  <td className="p-3">{item.cumulative_reward}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {history.length === 0 && (
          <p className="text-slate-400 mt-4">
            Submit task feedback to generate learning experiences.
          </p>
        )}
      </div>
    </div>
  );
}
