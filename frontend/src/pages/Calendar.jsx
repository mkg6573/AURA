
import { useEffect, useState } from "react";
import {
  CalendarDays, CalendarCheck, Link2,
  Unlink, RefreshCw, Clock, ExternalLink
} from "lucide-react";
import toast from "react-hot-toast";
import api from "../api/axios";

export default function Calendar() {
  const [connection, setConnection] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [syncing, setSyncing] = useState(null);
  const [synced, setSynced] = useState({});

  function showError(error) {
    const detail = error.response?.data?.detail;

    toast.error(
      typeof detail === "string"
        ? detail
        : "Calendar operation failed"
    );
  }

  async function loadCalendar() {
    setLoading(true);

    try {
      const [status, taskResponse] = await Promise.all([
        api.get("/auth/google/status"),
        api.get("/tasks"),
      ]);

      setConnection(status.data);

      setTasks(
        taskResponse.data
          .filter((task) => task.scheduled_at)
          .sort(
            (a, b) =>
              new Date(a.scheduled_at) -
              new Date(b.scheduled_at)
          )
      );
    } catch (error) {
      showError(error);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadCalendar();
  }, []);

  async function connectGoogle() {
    setBusy(true);

    const popup = window.open("about:blank", "_blank");

    try {
      const response = await api.get("/auth/google/connect");
      const url = response.data.authorization_url;

      if (popup) {
        popup.opener = null;
        popup.location.href = url;
        toast.success("Authorize Google, then refresh connection status.");
      } else {
        window.location.href = url;
      }
    } catch (error) {
      popup?.close();
      showError(error);
    } finally {
      setBusy(false);
    }
  }

  async function disconnectGoogle() {
    if (!window.confirm("Disconnect your Google Calendar?")) return;

    setBusy(true);

    try {
      await api.delete("/auth/google/disconnect");
      setSynced({});
      toast.success("Google Calendar disconnected");
      await loadCalendar();
    } catch (error) {
      showError(error);
    } finally {
      setBusy(false);
    }
  }

  async function syncTask(id) {
    setSyncing(id);

    try {
      const response = await api.post(`/auth/google/sync/${id}`);

      setSynced((previous) => ({
        ...previous,
        [id]: response.data,
      }));

      toast.success(
        `Calendar event ${response.data.sync_status || "synced"}`
      );
    } catch (error) {
      showError(error);
    } finally {
      setSyncing(null);
    }
  }

  function formatDate(value) {
    return new Date(value).toLocaleString("en-IN", {
      timeZone: "Asia/Kolkata",
      dateStyle: "medium",
      timeStyle: "short",
    });
  }

  return (
    <div className="aura-page">
      <div className="flex items-center gap-3 mb-3">
        <CalendarDays size={32} className="text-cyan-400" />
        <h1 className="text-3xl font-bold">Google Calendar</h1>
      </div>

      <p className="text-slate-400 mb-8">
        Synchronize your AI-generated schedule with Google Calendar.
      </p>

      <div className="aura-card">
        <div className="flex flex-wrap items-center justify-between gap-5">
          <div className="flex items-center gap-4">
            <div className="bg-blue-500/10 p-4 rounded-2xl">
              <CalendarCheck size={36} className="text-blue-400" />
            </div>

            <div>
              <h2 className="text-xl font-bold">
                Google Calendar Integration
              </h2>

              <p className={`text-sm mt-2 ${
                connection?.connected
                  ? "text-emerald-400"
                  : "text-slate-400"
              }`}>
                {loading
                  ? "Checking connection..."
                  : connection === null
                    ? "Connection status unavailable"
                    : connection.connected
                      ? "● Connected"
                      : "● Not connected"}
              </p>

              {connection?.connected && (
                <p className="text-xs text-slate-400 mt-1">
                  Calendar: {connection.calendar_id}
                </p>
              )}
            </div>
          </div>

          {connection?.connected ? (
            <button
              onClick={disconnectGoogle}
              disabled={busy || loading}
              className="aura-danger flex items-center gap-2"
            >
              <Unlink size={18} />
              Disconnect
            </button>
          ) : (
            <button
              onClick={connectGoogle}
              disabled={busy || loading}
              className="aura-button flex items-center gap-2"
            >
              <Link2 size={18} />
              Connect Google Calendar
            </button>
          )}
        </div>

        <div className="flex flex-wrap gap-3 mt-6">
          <button
            onClick={loadCalendar}
            disabled={loading}
            className="aura-secondary flex items-center gap-2"
          >
            <RefreshCw size={16} />
            Refresh Connection
          </button>

          <a
            href="https://calendar.google.com/"
            target="_blank"
            rel="noreferrer"
            className="aura-secondary flex items-center gap-2"
          >
            Open Google Calendar
            <ExternalLink size={16} />
          </a>
        </div>

        <p className="text-xs text-slate-400 mt-5">
          Time zone: Asia/Kolkata (IST)
        </p>
      </div>

      <h2 className="text-2xl font-bold mt-8 mb-5">
        Scheduled Tasks ({tasks.length})
      </h2>

      {!loading && tasks.length === 0 && (
        <div className="aura-card text-slate-400">
          No scheduled tasks. Generate a goal to create an AI schedule.
        </div>
      )}

      <div className="grid xl:grid-cols-2 gap-5">
        {tasks.map((task) => {
          const eligible =
            ["pending", "in_progress"].includes(task.status) &&
            task.duration_minutes > 0;

          return (
            <div className="aura-card" key={task.id}>
              <p className="text-xs text-violet-400 mb-2">
                TASK #{task.id} · {task.status}
              </p>

              <h3 className="text-lg font-bold">
                {task.title}
              </h3>

              <div className="space-y-3 mt-4 text-sm text-slate-400">
                <p className="flex items-center gap-2">
                  <CalendarDays size={17} />
                  {formatDate(task.scheduled_at)}
                </p>

                <p className="flex items-center gap-2">
                  <Clock size={17} />
                  {task.duration_minutes ?? "—"} minutes
                </p>

                <p>RL Action: {task.rl_action || "Not assigned"}</p>
              </div>

              <button
                disabled={
                  !connection?.connected ||
                  syncing !== null ||
                  !eligible
                }
                onClick={() => syncTask(task.id)}
                className="aura-button w-full mt-5"
              >
                {syncing === task.id
                  ? "Synchronizing..."
                  : synced[task.id]
                    ? "Sync Again"
                    : "Sync to Google Calendar"}
              </button>

              {!eligible && (
                <p className="text-xs text-slate-400 mt-3">
                  Sync requires an active task with a valid duration.
                </p>
              )}

              {synced[task.id] && (
                <div className="mt-4 text-sm text-emerald-400">
                  ✓ Event synchronized

                  {synced[task.id].event_link && (
                    <a
                      href={synced[task.id].event_link}
                      target="_blank"
                      rel="noreferrer"
                      className="flex items-center gap-2 mt-3 text-cyan-400"
                    >
                      View Calendar Event
                      <ExternalLink size={15} />
                    </a>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
}
