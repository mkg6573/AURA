import { useEffect, useState } from "react";
import { createRoot } from "react-dom/client";
import { ArrowUpRight, CalendarDays, LoaderCircle, Plus } from "lucide-react";
import { request, workspace } from "./api";
import { SignIn } from "./auth";
import {
  CalendarPage, Empty, GoalHero, GoalList, ReflectionCard, ReflectionPage, Sidebar, TaskPlan, navigation,
} from "./dashboard";
import { ErrorMessage, GoalForm, TaskForm } from "./forms";
import "./styles.css";

const sessionKey = "aura.session";
const today = new Intl.DateTimeFormat(undefined, { weekday: "long", month: "long", day: "numeric" });

function readSession() {
  try {
    const saved = JSON.parse(sessionStorage.getItem(sessionKey));
    return saved?.token && saved?.name ? saved : null;
  } catch {
    return null;
  }
}

function App() {
  const [user, setUser] = useState(readSession);
  const [notice, setNotice] = useState("");

  function signIn(session) {
    sessionStorage.setItem(sessionKey, JSON.stringify(session));
    setNotice("");
    setUser(session);
  }

  function signOut(message = "") {
    sessionStorage.removeItem(sessionKey);
    setNotice(message);
    setUser(null);
  }

  return user
    ? <Workspace user={user} signOut={signOut} />
    : <SignIn onSignIn={signIn} initialNotice={notice} />;
}

function Workspace({ user, signOut }) {
  const [page, setPage] = useState("overview");
  const [goalId, setGoalId] = useState(null);
  const [goals, setGoals] = useState([]);
  const [goal, setGoal] = useState(null);
  const [reflection, setReflection] = useState(null);
  const [config, setConfig] = useState(null);
  const [calendar, setCalendar] = useState({ connected: false });
  const [modal, setModal] = useState(null);
  const [busy, setBusy] = useState(false);
  const [loading, setLoading] = useState(true);
  const [refresh, setRefresh] = useState(0);
  const [failure, setFailure] = useState("");
  const [confirmation, setConfirmation] = useState(null);
  const [pendingCalendar, setPendingCalendar] = useState(null);

  async function call(path, options = {}) {
    try {
      return await request(path, { ...options, token: user.token });
    } catch (error) {
      if (error.status === 401) signOut("Your session expired. Sign in to continue.");
      throw error;
    }
  }

  useEffect(() => {
    const controller = new AbortController();
    const options = { signal: controller.signal };
    setLoading(true);
    setFailure("");
    async function load() {
      try {
        const [savedGoals, learned, settings, connection] = await Promise.all([
          call(`${workspace}/goals`, options), call(`${workspace}/reflection`, options),
          call(`${workspace}/config`, options), call("/auth/google/status", options),
        ]);
        const selected = savedGoals.find((saved) => saved.id === goalId)
          || savedGoals.find((saved) => saved.completed_tasks < saved.task_count) || savedGoals[0];
        const selectedGoal = selected ? await call(`${workspace}/goals/${selected.id}`, options) : null;
        if (controller.signal.aborted) return;
        setGoals(savedGoals);
        setGoal(selectedGoal);
        setReflection(learned);
        setConfig(settings);
        setCalendar(connection);
      } catch (error) {
        if (!controller.signal.aborted) setFailure(error.message);
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }
    load();
    return () => controller.abort();
  }, [goalId, refresh, user.token]);

  useEffect(() => {
    const params = new URLSearchParams(window.location.hash.slice(1));
    const calendarAction = params.get("calendar");
    if (!calendarAction) return;
    history.replaceState(null, "", window.location.pathname + window.location.search);
    setPage("calendar");
    if (calendarAction !== "finish") {
      setConfirmation({ text: "Google Calendar authorization was cancelled." });
      return;
    }
    setBusy(true);
    call("/auth/google/finish", {
      method: "POST", body: { code: params.get("code"), state: params.get("state") },
    }).then((connection) => {
      setCalendar(connection);
      setRefresh((value) => value + 1);
      setConfirmation({ text: "Google Calendar connected." });
    }).catch((error) => setFailure(error.message)).finally(() => setBusy(false));
  }, [user.token]);

  function navigate(nextPage) {
    setPage(nextPage);
    setConfirmation(null);
  }

  function newGoal(example = false) {
    setModal({ type: "goal", example, requestId: crypto.randomUUID() });
  }

  async function saveGoal(values) {
    setBusy(true);
    try {
      const saved = await call(`${workspace}/goals${modal.goal ? `/${modal.goal.id}` : ""}`, {
        method: modal.goal ? "PUT" : "POST",
        body: modal.goal ? values : { ...values, request_id: modal.requestId },
      });
      setGoal(saved);
      setGoalId(saved.id);
      setModal(null);
      setPage("overview");
      setRefresh((value) => value + 1);
      setConfirmation({ text: modal.goal ? "Goal updated." : "Your plan is ready." });
    } finally {
      setBusy(false);
    }
  }

  async function saveTask(values) {
    setBusy(true);
    try {
      await call(`${workspace}/goals/${goal.id}/tasks/${modal.task.id}`, { method: "PATCH", body: values });
      setModal(null);
      setRefresh((value) => value + 1);
      setConfirmation({ text: values.status === "rescheduled" ? "Task rescheduled." : "Outcome saved." });
    } finally {
      setBusy(false);
    }
  }

  async function changeCalendar(connect) {
    setBusy(true);
    setFailure("");
    try {
      if (connect) {
        const result = await call("/auth/google/connect");
        window.location.assign(result.authorization_url);
      } else {
        setCalendar(await call("/auth/google/disconnect", { method: "DELETE" }));
        setConfirmation({ text: "Google Calendar disconnected." });
      }
    } catch (error) {
      setFailure(error.message);
    } finally {
      setBusy(false);
    }
  }

  async function sync(task) {
    setPendingCalendar(task.id);
    setFailure("");
    try {
      const result = await call(`${workspace}/goals/${goal.id}/tasks/${task.id}/calendar`, { method: "POST" });
      setConfirmation({ text: "Task synced to Google Calendar.", url: result.url });
    } catch (error) {
      setFailure(error.message);
    } finally {
      setPendingCalendar(null);
    }
  }

  const title = navigation.find(([value]) => value === page)[1];
  return (
    <div className="app-shell">
      <Sidebar page={page} user={user} onNavigate={navigate} onSignOut={() => signOut()} />
      <main className="workspace">
        <header className="page-header">
          <div>
            <p className="page-date"><CalendarDays size={16} /> {today.format(new Date())}</p>
            <h1>{title}</h1>
          </div>
          <button className="button primary" onClick={() => newGoal()}><Plus size={18} /> New goal</button>
        </header>
        {confirmation && <div className="notice" role="status">
          {confirmation.text}
          {confirmation.url && <a href={confirmation.url} target="_blank" rel="noreferrer">Open event <ArrowUpRight size={15} /></a>}
        </div>}
        {failure && <div className="failure"><ErrorMessage message={failure} />
          <button className="button secondary small" onClick={() => setRefresh((value) => value + 1)}>Retry</button>
        </div>}
        {loading && !goal && !config && <div className="panel loading" role="status"><LoaderCircle className="spin" size={22} /> Loading your workspace…</div>}
        {page === "overview" && goal && (
          <>
            <GoalHero goal={goal} onEdit={() => setModal({ type: "goal", goal })} />
            <div className="overview-grid">
              <TaskPlan goal={goal} calendar={calendar} pendingCalendar={pendingCalendar} onCalendar={sync}
                onTask={(task) => setModal({ type: "task", task, firstStatus: task.status === "planned" ? "completed" : task.status })} />
              <ReflectionCard reflection={reflection} planNote={goal.plan_note} onOpen={() => navigate("reflection")} />
            </div>
          </>
        )}
        {page === "overview" && !goal && !loading && !failure && <Empty onNew={() => newGoal()} onExample={() => newGoal(true)} />}
        {page === "goals" && (config || !loading && !failure) && (
          <GoalList goals={goals} onNew={() => newGoal()} onExample={() => newGoal(true)}
            onSelect={(id) => { setGoalId(id); navigate("overview"); }} />
        )}
        {page === "reflection" && <ReflectionPage reflection={reflection} goal={goal} />}
        {page === "calendar" && config && <CalendarPage config={config} calendar={calendar} busy={busy}
          onConnect={() => changeCalendar(true)} onDisconnect={() => changeCalendar(false)} />}
      </main>
      {modal?.type === "goal" && <GoalForm goal={modal.goal} example={modal.example} onSave={saveGoal} onClose={() => setModal(null)} busy={busy} />}
      {modal?.type === "task" && <TaskForm task={modal.task} firstStatus={modal.firstStatus}
        onSave={saveTask} onClose={() => setModal(null)} busy={busy} />}
    </div>
  );
}

createRoot(document.getElementById("root")).render(<App />);
