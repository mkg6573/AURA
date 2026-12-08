export const timeZone = Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";

export const statuses = {
  planned: "Planned",
  completed: "Completed",
  partial: "Partial",
  skipped: "Skipped",
  rescheduled: "Rescheduled",
};

export function inputDate(date = new Date()) {
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

export function inputDateTime(date) {
  const local = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 16);
}

export function goalDate(day) {
  return new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric", year: "numeric" })
    .format(new Date(`${day}T12:00:00`));
}

export function taskDate(value, timeZone) {
  const date = new Date(value);
  return {
    day: new Intl.DateTimeFormat(undefined, { weekday: "short", month: "short", day: "numeric", timeZone }).format(date),
    time: new Intl.DateTimeFormat(undefined, { hour: "numeric", minute: "2-digit", timeZone }).format(date),
  };
}

export function goalProgress(goal) {
  return goal.task_count ? Math.round(100 * goal.completed_tasks / goal.task_count) : 0;
}
