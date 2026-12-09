
import { useEffect, useState } from "react";
import {
  ListTodo, Plus, Trash2, Clock,
  BrainCircuit, Search, LoaderCircle
} from "lucide-react";
import toast from "react-hot-toast";
import api from "../api/axios";

export default function Tasks() {
  const [tasks, setTasks] = useState([]);
  const [outcomes, setOutcomes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("all");
  const [selected, setSelected] = useState(null);
  const [result, setResult] = useState("completed");
  const [feedback, setFeedback] = useState("");
  const [limit, setLimit] = useState(12);

  function showError(error) {
    const detail = error.response?.data?.detail;
    toast.error(
      typeof detail === "string"
        ? detail
        : "Operation failed. Check your backend."
    );
  }

  async function loadTasks() {
    try {
      const [t, o] = await Promise.all([
        api.get("/tasks"),
        api.get("/outcomes"),
      ]);

      setTasks(t.data);
      setOutcomes(o.data);
    } catch (error) {
      showError(error);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadTasks();
  }, []);

  async function createTask(e) {
    e.preventDefault();

    if (!title.trim()) return;

    setBusy(true);

    try {
      await api.post("/tasks", {
        title: title.trim(),
        description,
      });

      setTitle("");
      setDescription("");
      toast.success("Task created successfully");
      await loadTasks();
    } catch (error) {
      showError(error);
    } finally {
      setBusy(false);
    }
  }

  async function updateStatus(id, value) {
    setBusy(true);

    try {
      await api.patch(`/tasks/${id}`, null, {
        params: { status: value },
      });

      toast.success("Status updated");
      await loadTasks();
    } catch (error) {
      showError(error);
    } finally {
      setBusy(false);
    }
  }

  async function deleteTask(id) {
    if (!window.confirm("Delete this task?")) return;

    setBusy(true);

    try {
      await api.delete(`/tasks/${id}`);
      toast.success("Task deleted");
      await loadTasks();
    } catch (error) {
      showError(error);
    } finally {
      setBusy(false);
    }
  }

  async function submitOutcome(e) {
    e.preventDefault();
    setBusy(true);

    try {
      const response = await api.post(
        `/tasks/${selected.id}/outcome`,
        {
          result,
          feedback: feedback || null,
        }
      );

      toast.success(
        `Feedback saved! Reward: ${response.data.reward}`
      );

      setSelected(null);
      setFeedback("");
      await loadTasks();
    } catch (error) {
      showError(error);
    } finally {
      setBusy(false);
    }
  }

  const recorded = new Set(
    outcomes.map((outcome) => outcome.task_id)
  );

  const filtered = tasks.filter((task) => {
    return (
      task.title.toLowerCase().includes(search.toLowerCase()) &&
      (status === "all" || task.status === status)
    );
  });

  return (
    <div className="aura-page">
      <div className="flex items-center gap-3 mb-3">
        <ListTodo size={32} className="text-cyan-400" />
        <h1 className="text-3xl font-bold">
          Task Management
        </h1>
      </div>

      <p className="text-slate-400 mb-8">
        Manage your tasks and help AURA learn from your feedback.
      </p>

      <form onSubmit={createTask} className="aura-card mb-6">
        <h2 className="text-xl font-bold mb-4">
          Create New Task
        </h2>

        <div className="grid md:grid-cols-2 gap-4">
          <input
            className="aura-input"
            placeholder="Task title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            maxLength={255}
            required
          />

          <input
            className="aura-input"
            placeholder="Task description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
          />
        </div>

        <button
          disabled={busy}
          className="aura-button flex items-center gap-2 mt-4"
        >
          <Plus size={18} />
          Add Task
        </button>
      </form>

      <div className="aura-card mb-6">
        <div className="grid md:grid-cols-2 gap-4">
          <div className="flex items-center gap-3">
            <Search className="text-slate-400" />

            <input
              className="aura-input"
              placeholder="Search tasks..."
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setLimit(12);
              }}
            />
          </div>

          <select
            className="aura-input"
            value={status}
            onChange={(e) => {
              setStatus(e.target.value);
              setLimit(12);
            }}
          >
            <option value="all">All statuses</option>
            <option value="pending">Pending</option>
            <option value="in_progress">In Progress</option>
            <option value="completed">Completed</option>
            <option value="cancelled">Cancelled</option>
          </select>
        </div>
      </div>

      <p className="text-slate-400 mb-5">
        {filtered.length} matching tasks
      </p>

      {loading && (
        <div className="flex items-center gap-3 text-violet-400">
          <LoaderCircle className="animate-spin" />
          Loading tasks...
        </div>
      )}

      {!loading && filtered.length === 0 && (
        <div className="aura-card">
          No matching tasks found.
        </div>
      )}

      <div className="grid xl:grid-cols-2 gap-5">
        {filtered.slice(0, limit).map((task) => (
          <div className="aura-card" key={task.id}>
            <div className="flex justify-between gap-4">
              <div>
                <p className="text-xs text-slate-400">
                  Task #{task.id}
                  {task.goal_id ? ` · Goal #${task.goal_id}` : ""}
                </p>

                <h3 className="text-lg font-bold mt-2">
                  {task.title}
                </h3>
              </div>

              <button
                type="button"
                disabled={busy}
                onClick={() => deleteTask(task.id)}
                className="text-red-400 self-start"
                aria-label="Delete task"
              >
                <Trash2 size={18} />
              </button>
            </div>

            <p className="text-slate-400 text-sm mt-3">
              {task.description}
            </p>

            <div className="flex flex-wrap gap-3 my-4">
              <span className="text-xs bg-violet-500/10 text-violet-300 px-3 py-1 rounded-full">
                {task.priority || "medium"} priority
              </span>

              <span className="text-xs bg-cyan-500/10 text-cyan-300 px-3 py-1 rounded-full">
                {task.difficulty || "medium"} difficulty
              </span>
            </div>

            <div className="space-y-3 text-sm text-slate-400">
              <p className="flex items-center gap-2">
                <BrainCircuit size={18} />
                RL Action: {task.rl_action || "Not assigned"}
              </p>

              <p className="flex items-center gap-2">
                <Clock size={18} />
                Duration: {task.duration_minutes ?? "—"} minutes
              </p>

              <p>
                Scheduled:{" "}
                {task.scheduled_at
                  ? new Date(task.scheduled_at).toLocaleString(
                      "en-IN",
                      { timeZone: "Asia/Kolkata" }
                    )
                  : "Not scheduled"}
              </p>
            </div>

            <div className="border-t border-slate-800 mt-5 pt-5">
              <label className="text-sm text-slate-400">
                Task Status
              </label>

              <select
                className="aura-input mt-2"
                value={task.status}
                disabled={busy}
                onChange={(e) =>
                  updateStatus(task.id, e.target.value)
                }
              >
                <option value="pending">Pending</option>
                <option value="in_progress">In Progress</option>
                <option value="completed">Completed</option>
                <option value="cancelled">Cancelled</option>
              </select>

              {recorded.has(task.id) ? (
                <p className="text-emerald-400 text-sm mt-4">
                  ✓ RL feedback already recorded
                </p>
              ) : task.rl_action ? (
                <button
                  disabled={busy}
                  onClick={() => {
                    setSelected(task);
                    setResult("completed");
                    setFeedback("");
                  }}
                  className="aura-button w-full mt-4"
                >
                  Submit RL Feedback
                </button>
              ) : (
                <p className="text-xs text-slate-400 mt-4">
                  No RL action assigned to this task.
                </p>
              )}
            </div>
          </div>
        ))}
      </div>

      {filtered.length > limit && (
        <button
          className="aura-secondary mt-6"
          onClick={() => setLimit(limit + 12)}
        >
          Load More Tasks
        </button>
      )}

      {selected && (
        <div className="fixed inset-0 bg-black/80 z-50 flex items-center justify-center p-4">
          <form
            onSubmit={submitOutcome}
            className="aura-card w-full max-w-lg"
          >
            <h2 className="text-2xl font-bold mb-3">
              RL Feedback
            </h2>

            <p className="text-slate-400 mb-5">
              {selected.title}
            </p>

            <label className="text-sm">
              Task Outcome
            </label>

            <select
              className="aura-input mt-2 mb-4"
              value={result}
              onChange={(e) => setResult(e.target.value)}
            >
              <option value="completed">
                Completed (+1 reward)
              </option>
              <option value="failed">
                Failed (-1 reward)
              </option>
              <option value="skipped">
                Skipped (-0.5 reward)
              </option>
            </select>

            <label className="text-sm">
              Your Feedback
            </label>

            <textarea
              className="aura-input mt-2 min-h-28"
              placeholder="Tell AURA about your experience..."
              value={feedback}
              onChange={(e) => setFeedback(e.target.value)}
            />

            <div className="flex justify-end gap-3 mt-5">
              <button
                type="button"
                disabled={busy}
                onClick={() => setSelected(null)}
                className="aura-secondary"
              >
                Cancel
              </button>

              <button
                disabled={busy}
                className="aura-button"
              >
                {busy ? "Saving..." : "Submit Feedback"}
              </button>
            </div>
          </form>
        </div>
      )}
    </div>
  );
}
