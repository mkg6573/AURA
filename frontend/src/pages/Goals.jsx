
import { useEffect, useState } from "react";
import {
  Target, Sparkles, LoaderCircle, Trash2,
  ChevronDown, CalendarDays
} from "lucide-react";
import toast from "react-hot-toast";
import api from "../api/axios";

export default function Goals() {
  const [input, setInput] = useState("");
  const [goals, setGoals] = useState([]);
  const [generating, setGenerating] = useState(false);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [progress, setProgress] = useState(null);

  async function loadGoals() {
    try {
      const response = await api.get("/goals");
      setGoals(response.data);
    } catch {
      toast.error("Unable to load goals");
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadGoals();
  }, []);

  async function generateGoal(e) {
    e.preventDefault();

    if (!input.trim()) return;

    setGenerating(true);

    try {
      await api.post("/goals", {
        user_input: input.trim(),
      });

      toast.success("AI plan generated successfully!");
      setInput("");
      await loadGoals();
    } catch (error) {
      const detail = error.response?.data?.detail;

      toast.error(
        typeof detail === "string"
          ? detail
          : "Unable to generate plan"
      );
    } finally {
      setGenerating(false);
    }
  }

  async function viewGoal(id) {
    if (selected === id) {
      setSelected(null);
      return;
    }

    try {
      const [t, p] = await Promise.all([
        api.get(`/goals/${id}/tasks`),
        api.get(`/goals/${id}/progress`),
      ]);

      setTasks(t.data);
      setProgress(p.data);
      setSelected(id);
    } catch {
      toast.error("Unable to load goal details");
    }
  }

  async function deleteGoal(id) {
    if (!window.confirm(
      "Delete this goal? Its existing tasks will be preserved."
    )) return;

    try {
      await api.delete(`/goals/${id}`);

      if (selected === id) setSelected(null);

      toast.success("Goal deleted");
      await loadGoals();
    } catch {
      toast.error("Unable to delete goal");
    }
  }

  return (
    <div className="aura-page">
      <div className="flex items-center gap-3 mb-3">
        <Target size={32} className="text-violet-400" />
        <h1 className="text-3xl font-bold">AI Goal Planner</h1>
      </div>

      <p className="text-slate-400 mb-8">
        Transform your ambitions into intelligent action plans.
      </p>

      <form
        onSubmit={generateGoal}
        className="aura-card mb-8"
      >
        <div className="flex items-center gap-3 mb-4">
          <Sparkles className="text-violet-400" />
          <h2 className="text-xl font-semibold">
            What do you want to achieve?
          </h2>
        </div>

        <textarea
          className="aura-input min-h-32 resize-y"
          placeholder="Example: I want to learn Python in 30 days. I can study 2 hours daily."
          value={input}
          onChange={(e) => setInput(e.target.value)}
          maxLength={5000}
          required
        />

        <div className="flex flex-wrap gap-2 my-4">
          {[
            "Learn Python in 30 days, 2 hours daily",
            "Prepare for placements in 60 days, 3 hours daily",
            "Learn React in 20 days, 1 hour daily",
          ].map((example) => (
            <button
              key={example}
              type="button"
              onClick={() => setInput(example)}
              className="aura-secondary text-xs"
            >
              {example}
            </button>
          ))}
        </div>

        <button
          disabled={generating}
          className="aura-button flex items-center gap-2"
        >
          {generating ? (
            <>
              <LoaderCircle className="animate-spin" size={20} />
              AURA is generating your plan...
            </>
          ) : (
            <>
              <Sparkles size={20} />
              Generate AI Plan
            </>
          )}
        </button>

        {generating && (
          <p className="text-sm text-slate-400 mt-4">
            Analyzing your goal, generating tasks and selecting
            suitable RL actions. Please wait.
          </p>
        )}
      </form>

      <h2 className="text-2xl font-bold mb-5">
        Your Goals ({goals.length})
      </h2>

      {loading && <p>Loading goals...</p>}

      {!loading && goals.length === 0 && (
        <div className="aura-card text-slate-400">
          Create your first goal using the AI planner above.
        </div>
      )}

      <div className="space-y-5">
        {goals.map((goal) => (
          <div key={goal.id} className="aura-card">
            <div className="flex justify-between items-start gap-4">
              <div>
                <span className="text-xs uppercase text-violet-400">
                  Goal #{goal.id} · {goal.status}
                </span>

                <h3 className="text-xl font-bold mt-2">
                  {goal.title}
                </h3>

                <p className="text-slate-400 mt-2">
                  {goal.description}
                </p>
              </div>

              <button
                className="aura-danger"
                onClick={() => deleteGoal(goal.id)}
                aria-label="Delete goal"
              >
                <Trash2 size={18} />
              </button>
            </div>

            <div className="flex flex-wrap gap-5 text-sm text-slate-400 mt-5">
              <span className="flex items-center gap-2">
                <CalendarDays size={16} />
                Deadline: {goal.deadline || "Not specified"}
              </span>

              <span>
                Daily time: {goal.available_time || "Not specified"}
              </span>
            </div>

            {goal.target && (
              <p className="mt-3 text-sm text-cyan-300">
                Target: {goal.target}
              </p>
            )}

            <button
              onClick={() => viewGoal(goal.id)}
              className="aura-secondary flex items-center gap-2 mt-5"
            >
              {selected === goal.id ? "Hide details" : "View tasks and progress"}
              <ChevronDown size={17} />
            </button>

            {selected === goal.id && (
              <div className="mt-6 border-t border-slate-700 pt-5">
                <div className="flex justify-between mb-3">
                  <span>Goal Progress</span>
                  <span className="text-emerald-400">
                    {progress?.progress ?? 0}%
                  </span>
                </div>

                <div className="h-3 bg-slate-800 rounded-full overflow-hidden">
                  <div
                    className="h-full bg-gradient-to-r from-violet-600 to-cyan-400"
                    style={{ width: `${progress?.progress ?? 0}%` }}
                  />
                </div>

                <p className="text-sm text-slate-400 mt-3">
                  {progress?.completed_tasks ?? 0} of{" "}
                  {progress?.total_tasks ?? 0} tasks completed
                </p>

                <div className="mt-5 space-y-3">
                  {tasks.map((task) => (
                    <div
                      key={task.id}
                      className="bg-[#0b1120] rounded-xl p-4"
                    >
                      <div className="flex justify-between gap-3">
                        <p className="font-medium">{task.title}</p>
                        <span className="text-xs text-violet-300">
                          {task.status}
                        </span>
                      </div>

                      <p className="text-sm text-slate-400 mt-2">
                        {task.description}
                      </p>

                      <div className="flex flex-wrap gap-3 text-xs text-cyan-300 mt-3">
                        <span>Difficulty: {task.difficulty}</span>
                        <span>Action: {task.rl_action || "Not assigned"}</span>
                        <span>
                          Duration: {task.duration_minutes ?? "—"} min
                        </span>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
