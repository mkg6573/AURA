import { useEffect, useRef, useState } from "react";
import { ArrowRight, CalendarDays, LoaderCircle, Sparkles, X } from "lucide-react";
import { inputDate, inputDateTime, statuses, timeZone } from "./format";

export function ErrorMessage({ message }) {
  return message && <p className="error" role="alert">{message}</p>;
}

export function SubmitButton({ busy, children, icon: Icon = ArrowRight }) {
  return <button className="button primary" type="submit" disabled={busy}>
    {children} {busy ? <LoaderCircle className="spin" size={17} /> : <Icon size={17} />}
  </button>;
}

export function Dialog({ title, children, onClose, busy }) {
  const ref = useRef(null);
  useEffect(() => {
    const modal = ref.current;
    modal.showModal();
    return () => modal.close();
  }, []);
  return (
    <dialog ref={ref} className="dialog" aria-labelledby="dialog-title"
      onCancel={(event) => { event.preventDefault(); if (!busy) onClose(); }}>
      <div className="dialog-header">
        <h2 id="dialog-title">{title}</h2>
        <button className="icon-button" type="button" aria-label="Close dialog" disabled={busy} onClick={onClose}>
          <X size={21} />
        </button>
      </div>
      {children}
    </dialog>
  );
}

function dateInTwoWeeks() {
  const date = new Date();
  date.setDate(date.getDate() + 14);
  return inputDate(date);
}

export const sample = {
  title: "Learn the basics of Python",
  details: "Write a simple command-line habit tracker. Practice variables, loops, functions, and reading a file.",
  preferred_time: "18:00",
  session_minutes: 45,
};

export function GoalForm({ goal, example, onSave, onClose, busy }) {
  const initial = goal || (example ? sample : null);
  const [values, setValues] = useState({
    title: initial?.title || "",
    details: initial?.details || "",
    deadline: initial?.deadline || dateInTwoWeeks(),
    time_zone: initial?.time_zone || timeZone,
    preferred_time: initial?.preferred_time.slice(0, 5) || "18:00",
    session_minutes: initial?.session_minutes || 45,
  });
  const [error, setError] = useState("");
  const update = ({ target }) => setValues({ ...values, [target.name]: target.value });

  async function submit(event) {
    event.preventDefault();
    setError("");
    try {
      await onSave({ ...values, session_minutes: Number(values.session_minutes) });
    } catch (failure) {
      setError(failure.message);
    }
  }

  return (
    <Dialog title={goal ? "Edit goal" : "Create a goal"} onClose={onClose} busy={busy}>
      <p className="muted form-intro">
        {goal ? "Saving refreshes the planned tasks and keeps recorded outcomes." : "Tell AURA what you’re working toward and when you’d like to finish."}
      </p>
      <form className="form-stack" onSubmit={submit}>
        <label>Goal name<input name="title" value={values.title} onChange={update}
          placeholder="For example, learn the basics of Python" required minLength={3} maxLength={140} autoFocus /></label>
        <label>What would success look like? <span>Optional</span>
          <textarea name="details" value={values.details} onChange={update} rows={3} maxLength={2000}
            placeholder="Add a little context or a specific result you want." />
        </label>
        <div className="form-grid">
          <label>Deadline<input type="date" name="deadline" value={values.deadline} onChange={update}
            min={goal && goal.deadline < inputDate() ? goal.deadline : inputDate()} required /></label>
          <label>Preferred start time<input type="time" name="preferred_time" value={values.preferred_time}
            onChange={update} required /></label>
        </div>
        <div className="form-grid">
          <label>Session limit (minutes)<input type="number" name="session_minutes" value={values.session_minutes}
            onChange={update} required min={10} max={120} /></label>
          <div className="form-time-zone"><span>Time zone</span><strong>{values.time_zone.replaceAll("_", " ")}</strong></div>
        </div>
        <ErrorMessage message={error} />
        <div className="form-actions">
          <button type="button" className="button secondary" onClick={onClose} disabled={busy}>Cancel</button>
          <SubmitButton busy={busy} icon={Sparkles}>
            {busy ? (goal ? "Saving…" : "Building your plan…") : (goal ? "Save changes" : "Generate plan")}
          </SubmitButton>
        </div>
      </form>
    </Dialog>
  );
}

export function TaskForm({ task, firstStatus, onSave, onClose, busy }) {
  const currentDate = new Date(task.scheduled_at);
  const future = currentDate > new Date() ? currentDate : new Date(Date.now() + 3600000);
  const [status, setStatus] = useState(firstStatus);
  const [scheduled, setScheduled] = useState(inputDateTime(future));
  const [pace, setPace] = useState(task.outcome?.session_feedback || "");
  const [notes, setNotes] = useState(task.outcome?.feedback || "");
  const [minutes, setMinutes] = useState(task.outcome?.actual_minutes ?? "");
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    setError("");
    try {
      await onSave({
        status, feedback: notes || null, session_feedback: pace || null,
        actual_minutes: minutes === "" ? null : Number(minutes),
        ...(status === "rescheduled" ? { scheduled_at: new Date(scheduled).toISOString() } : {}),
      });
    } catch (failure) {
      setError(failure.message);
    }
  }

  return (
    <Dialog title={task.title} onClose={onClose} busy={busy}>
      <p className="muted form-intro">Log what happened. Rate the session length to help AURA adjust your next plan.</p>
      <form className="form-stack" onSubmit={submit}>
        <div className="form-grid">
          <label>Status<select value={status} onChange={(event) => setStatus(event.target.value)}>
            {Object.entries(statuses).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
          </select></label>
          <label>Actual minutes <span>Optional</span>
            <input type="number" min={0} max={1440} value={minutes} onChange={(event) => setMinutes(event.target.value)} />
          </label>
        </div>
        {status === "rescheduled" && <label><span className="field-icon"><CalendarDays size={16} /> New time ({timeZone})</span>
          <input type="datetime-local" value={scheduled} required onChange={(event) => setScheduled(event.target.value)} />
        </label>}
        <label>How did the session length feel? <span>Optional</span>
          <select value={pace} onChange={(event) => setPace(event.target.value)}>
            <option value="">Choose an option</option>
            <option value="too_long">Too long</option>
            <option value="about_right">About right</option>
            <option value="more_time">I could use more time</option>
          </select>
        </label>
        <label>Notes <span>Optional</span>
          <textarea value={notes} maxLength={1000} rows={3} onChange={(event) => setNotes(event.target.value)}
            placeholder="What helped? What would you change?" />
        </label>
        <ErrorMessage message={error} />
        <div className="form-actions">
          <button type="button" className="button secondary" onClick={onClose} disabled={busy}>Cancel</button>
          <SubmitButton busy={busy}>{busy ? "Saving…" : "Save outcome"}</SubmitButton>
        </div>
      </form>
    </Dialog>
  );
}
