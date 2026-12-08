import {
  ArrowRight, CalendarDays, Check, ChevronRight, CircleHelp, Clock3, Flag, Layers3,
  LayoutGrid, LogOut, NotebookPen, Plus, Sparkles, Target,
} from "lucide-react";
import { Brand } from "./auth";
import { goalDate, goalProgress, statuses, taskDate } from "./format";

export const navigation = [
  ["overview", "Overview", LayoutGrid],
  ["goals", "My goals", Target],
  ["reflection", "Reflection", Sparkles],
  ["calendar", "Calendar", CalendarDays],
];

export function Sidebar({ page, user, onNavigate, onSignOut }) {
  return (
    <aside className="sidebar">
      <Brand />
      <nav className="navigation" aria-label="Workspace">
        {navigation.map(([value, text, Icon]) => (
          <button type="button" key={value} aria-current={page === value ? "page" : undefined}
            className={page === value ? "nav-item selected" : "nav-item"} onClick={() => onNavigate(value)}>
            <Icon size={19} /><span>{text}</span>
          </button>
        ))}
      </nav>
      <div className="profile">
        <span className="avatar" aria-hidden="true">{user.name.slice(0, 1).toUpperCase()}</span>
        <span className="profile-name" title={user.email}>{user.name}</span>
        <button className="icon-button" type="button" onClick={onSignOut} title="Sign out" aria-label="Sign out">
          <LogOut size={18} />
        </button>
      </div>
    </aside>
  );
}

export function Empty({ onExample, onNew }) {
  return (
    <section className="empty panel">
      <span className="section-icon"><Target size={25} /></span>
      <h2>Start with one goal.</h2>
      <p>Your first plan will show up here with a schedule you can adjust as you go.</p>
      <div className="empty-actions">
        <button className="button primary" onClick={onNew}><Plus size={18} /> Create a goal</button>
        <button className="button secondary" onClick={onExample}>Try an example <ArrowRight size={16} /></button>
      </div>
    </section>
  );
}

export function GoalHero({ goal, onEdit }) {
  const progress = goalProgress(goal);
  return (
    <section className="goal-hero" aria-labelledby="active-goal">
      <div className="hero-content">
        <div className="hero-label"><span /> Active goal</div>
        <h2 id="active-goal">{goal.title}</h2>
        {goal.details && <p>{goal.details}</p>}
        <div className="hero-meta">
          <span><Flag size={16} /> Due {goalDate(goal.deadline)}</span>
          <span><Layers3 size={16} /> {goal.domain} · {goal.difficulty}</span>
        </div>
        <button className="button hero-button" onClick={onEdit}><NotebookPen size={16} /> Edit goal</button>
      </div>
      <div className="hero-progress">
        <div className="progress-orbit">
          <div className="progress-ring" style={{ "--progress": `${progress}%` }}>
            <strong>{progress}%</strong><span>complete</span>
          </div>
        </div>
        <span>{goal.completed_tasks} of {goal.task_count} tasks complete</span>
      </div>
    </section>
  );
}

export function TaskPlan({ goal, calendar, onTask, onCalendar, pendingCalendar }) {
  const next = goal.tasks.find((task) => ["planned", "rescheduled", "partial"].includes(task.status));
  return (
    <section className="panel task-panel" aria-labelledby="plan-heading">
      <div className="panel-heading">
        <div><h2 id="plan-heading">Your plan</h2><p>{goal.task_count} steps · {goal.time_zone.replaceAll("_", " ")}</p></div>
        <span className="section-icon"><Layers3 size={20} /></span>
      </div>
      <ul className="task-list">
        {goal.tasks.map((task) => {
          const open = ["planned", "rescheduled"].includes(task.status);
          const when = taskDate(task.scheduled_at, goal.time_zone);
          return (
            <li className={task.id === next?.id ? "task-row next-task" : "task-row"} key={task.id}>
              <span className={`task-marker ${task.status}`} aria-hidden="true">
                {task.status === "completed" ? <Check size={16} /> : <span />}
              </span>
              <div className="task-copy">
                <h3>{task.title}</h3>
                <p>{task.description}</p>
                <div className="task-meta">
                  <span><CalendarDays size={14} /> {when.day} · {when.time}</span>
                  <span><Clock3 size={14} /> {task.duration_minutes} min</span>
                  <span className={`status ${task.status}`}>{statuses[task.status]}</span>
                </div>
              </div>
              <div className="task-actions">
                {open && calendar.connected && (
                  <button className="icon-button calendar-task" type="button" aria-label={`Sync ${task.title} to Google Calendar`}
                    title="Sync to Google Calendar" disabled={pendingCalendar === task.id} onClick={() => onCalendar(task)}>
                    <CalendarDays size={18} />
                  </button>
                )}
                <button className={task.id === next?.id ? "button primary small" : "button secondary small"}
                  aria-label={`${open ? "Log outcome for" : "Update"} ${task.title}`} onClick={() => onTask(task)}>
                  {open ? "Log outcome" : "Update"} <ChevronRight size={16} />
                </button>
              </div>
            </li>
          );
        })}
      </ul>
    </section>
  );
}

export function ReflectionCard({ reflection, planNote, onOpen }) {
  return (
    <section className="panel reflection-card">
      <span className="section-icon"><Sparkles size={22} /></span>
      <h2>What AURA learned</h2>
      <p>{reflection?.recommendation || "Log your first outcome to see how AURA adapts."}</p>
      {planNote && <div className="plan-note">{planNote}</div>}
      <button className="text-button" onClick={onOpen}>View reflection <ArrowRight size={16} /></button>
    </section>
  );
}

export function GoalList({ goals, onSelect, onNew, onExample }) {
  if (!goals.length) return <Empty onExample={onExample} onNew={onNew} />;
  return (
    <section className="goal-grid" aria-label="Saved goals">
      {goals.map((goal) => (
        <button className="panel goal-card" onClick={() => onSelect(goal.id)} key={goal.id}>
          <div className="goal-card-top"><span className="section-icon"><Target size={20} /></span><ArrowRight size={19} /></div>
          <h2>{goal.title}</h2>
          <p>{goal.domain} · Due {goalDate(goal.deadline)}</p>
          <progress value={goal.completed_tasks} max={goal.task_count || 1}>{goalProgress(goal)}%</progress>
          <span>{goal.completed_tasks} of {goal.task_count} tasks complete</span>
        </button>
      ))}
    </section>
  );
}

export function ReflectionPage({ reflection, goal }) {
  if (!reflection) return null;
  const counts = [
    ["Completed", reflection.completed], ["Partial", reflection.partial],
    ["Skipped", reflection.skipped], ["Rescheduled", reflection.rescheduled],
  ];
  return (
    <div className="reflection-page">
      <section className="panel reflection-summary">
        <span className="section-icon"><Sparkles size={24} /></span>
        <h2>From outcomes to better plans</h2>
        <p>{reflection.summary}</p>
        <strong>{reflection.recommendation}</strong>
        {goal && <div className="plan-note"><strong>Current plan</strong> {goal.plan_note}</div>}
      </section>
      <section className="panel reflection-summary">
        <h2>Recent outcomes</h2>
        <p>AURA uses up to 12 of your latest task outcomes. Session-length feedback takes priority for each task.</p>
        <dl className="reflection-stats">
          {counts.map(([label, count]) => <div key={label}><dt>{label}</dt><dd>{count}</dd></div>)}
        </dl>
      </section>
    </div>
  );
}

export function CalendarPage({ config, calendar, busy, onConnect, onDisconnect }) {
  return (
    <section className="panel calendar-page">
      <span className="section-icon"><CalendarDays size={24} /></span>
      <h2>Google Calendar</h2>
      {config?.calendar_enabled ? (
        <>
          <p>{calendar.connected
            ? "Connected to your primary calendar. Use the calendar icon next to a task to add it or update its time."
            : "Connect your primary calendar to add scheduled tasks directly from your plan."}</p>
          {calendar.connected ? (
            <button className="button secondary" onClick={onDisconnect} disabled={busy}>Disconnect</button>
          ) : (
            <button className="button primary" onClick={onConnect} disabled={busy}>Connect Google Calendar <ArrowRight size={17} /></button>
          )}
        </>
      ) : (
        <div className="plan-note"><CircleHelp size={17} /> Calendar setup is needed. Add the Google OAuth settings from the project README.</div>
      )}
    </section>
  );
}
