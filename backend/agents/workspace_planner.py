import os
import re
from collections import Counter
from datetime import datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

from backend.agents.planner import Task as PlannedTask, create_plan
from backend.models.task_outcome import TaskOutcome
from backend.schemas.workspace import GoalInput, ReflectionView

DOMAINS = {
    "Learning": r"\b(learn|study|exam|course|practice|revise|read|reading)\b",
    "Fitness": r"\b(run|running|workout|gym|fitness|walk|strength|yoga)\b",
    "Career": r"\b(job|interview|resume|career|portfolio|application)\b",
    "Project": r"\b(build|launch|design|code|website|app|prototype|project)\b",
    "Home & life": r"\b(home|organize|clean|meal|budget|move|habit)\b",
}

TEMPLATES = {
    "Learning": [
        ("Map out what to learn", "List the topics you need and pick the most important one."),
        ("Work through the basics", "Study the first topic and write the key ideas in your own words."),
        ("Practice without your notes", "Try a few short questions or explain the topic aloud from memory."),
        ("Revisit the hardest part", "Review what you missed and retry one challenging example."),
        ("Check what you can do now", "Test yourself and write down what still needs more practice."),
    ],
    "Fitness": [
        ("Choose a starting point", "Pick a comfortable routine and record what you can do today."),
        ("Try an easy session", "Keep it manageable and note how you feel afterward."),
        ("Repeat the routine", "Use the same routine to see what feels easier or harder."),
        ("Adjust the next session", "Change one thing based on your notes, such as pace or duration."),
        ("Review your progress", "Compare with your starting point and choose a sustainable next step."),
    ],
    "Career": [
        ("Define the opportunity", "Write down what you are aiming for and identify the main requirements."),
        ("Gather your examples", "Collect work samples or stories that show relevant skills."),
        ("Draft the first version", "Turn your strongest examples into a concrete draft or practice answer."),
        ("Ask for feedback", "Review your draft with someone you trust, or assess it against the requirements."),
        ("Make the final pass", "Apply the feedback and decide on the next action or submission date."),
    ],
    "Project": [
        ("Define what done looks like", "Write a success criterion and identify the smallest useful version."),
        ("Sketch the first version", "Break the work into parts and identify what you need to get started."),
        ("Build a small working piece", "Complete one part that you can try from start to finish."),
        ("Try it and make one improvement", "Check the work against your success criterion and fix the biggest gap."),
        ("Review and finish", "Check what is still open and capture the next action for later."),
    ],
    "General": [
        ("Define a clear outcome", "Write one sentence that describes how you will know you succeeded."),
        ("Prepare the first small step", "Gather what you need and choose one action you can finish in a session."),
        ("Take the first action", "Work on the chosen step and jot down what helped you get started."),
        ("Review and adjust", "Check what worked, then choose one change for the next session."),
        ("Check your progress", "Compare with your original outcome and decide what to carry forward."),
    ],
}


def planner_mode() -> str:
    mode = os.getenv("AURA_PLANNER") or ("groq" if os.getenv("GROQ_API_KEY") else "mock")
    if mode not in {"mock", "groq"}:
        raise RuntimeError("AURA_PLANNER must be mock or groq.")
    return mode


def analyze(goal: GoalInput, now: datetime) -> tuple[str, str]:
    text = f"{goal.title} {goal.details}".lower()
    domain = max(DOMAINS, key=lambda name: len(re.findall(DOMAINS[name], text)))
    if not re.search(DOMAINS[domain], text):
        domain = "General"
    days = (goal.deadline - now.astimezone(ZoneInfo(goal.time_zone)).date()).days
    difficulty = "medium"
    if days <= 2 or re.search(r"\b(advanced|complex|certification)\b", text):
        difficulty = "hard"
    elif re.search(r"\b(basic|basics|beginner|simple|intro)\b", text):
        difficulty = "easy"
    return domain, difficulty


def reflect(outcomes: list[TaskOutcome]) -> ReflectionView:
    counts = Counter(outcome.result for outcome in outcomes)
    common = {
        "observed_tasks": len(outcomes),
        "completed": counts["completed"],
        "partial": counts["partial"],
        "skipped": counts["skipped"],
        "rescheduled": counts["rescheduled"],
    }
    if not outcomes:
        return ReflectionView(
            **common, suggested_minutes=None,
            summary="Your first recorded outcome will appear here.",
            recommendation="Log how a task went and use the session feedback to shape future plans.",
        )

    shorter = sum(
        row.session_feedback == "too_long"
        or (row.session_feedback is None and row.result in {"partial", "skipped"})
        for row in outcomes
    )
    longer = sum(row.session_feedback == "more_time" for row in outcomes)
    summary = (
        f"Across your latest {len(outcomes)} logged tasks, {counts['completed']} were completed, "
        f"{counts['partial']} were partial, {counts['skipped']} were skipped, "
        f"and {counts['rescheduled']} were rescheduled."
    )
    if shorter and shorter >= longer:
        minutes = 25
        recommendation = "Future plans will aim for 25-minute sessions when feedback or unfinished work suggests shorter sessions."
    elif longer:
        minutes = 60
        recommendation = "Future plans will aim for up to 60 minutes when your session preference allows it."
    else:
        minutes = None
        recommendation = "Future plans will keep your preferred session length."
    return ReflectionView(**common, suggested_minutes=minutes, summary=summary,
                          recommendation=recommendation)


def plan_steps(goal: GoalInput, domain: str, minutes: int, reflection: ReflectionView) -> list[PlannedTask]:
    if planner_mode() == "groq":
        plan = create_plan(
            goal=f"{goal.title}\n{goal.details}".strip(),
            deadline=goal.deadline.isoformat(),
            available_time=f"{minutes} minutes per session",
            target=goal.details or goal.title,
            reflection=reflection.recommendation if reflection.observed_tasks else "",
        )
        return plan.tasks[:5]

    templates = TEMPLATES.get(domain, TEMPLATES["General"])
    return [
        PlannedTask(title=title, description=description, difficulty=difficulty)
        for (title, description), difficulty in zip(
            templates, ("easy", "easy", "medium", "medium", "easy"), strict=True
        )
    ]


def session_schedule(
    goal: GoalInput,
    count: int,
    minutes: int,
    now: datetime,
    reserved: list[tuple[datetime, int]],
) -> list[tuple[datetime, int]]:
    if count == 0:
        return []
    zone = ZoneInfo(goal.time_zone)
    local_now = now.astimezone(zone)
    earliest = (local_now + timedelta(minutes=1)).replace(second=0, microsecond=0)
    first = local_now.date()
    if goal.deadline > first and earliest.time() > goal.preferred_time:
        first += timedelta(days=1)
    span = (goal.deadline - first).days
    if span < 0:
        raise ValueError("Choose a deadline with time for the remaining tasks.")

    dates = [
        first + timedelta(days=round(span * index / max(1, count - 1)))
        for index in range(count)
    ]
    if count == 1:
        dates[0] = first
    daily_count = Counter(dates)
    reservations = sorted(
        (start.astimezone(timezone.utc), start.astimezone(timezone.utc) + timedelta(minutes=length))
        for start, length in reserved
    )
    schedule = []
    for day, sessions in daily_count.items():
        start = datetime.combine(day, goal.preferred_time, tzinfo=zone).astimezone(timezone.utc)
        midnight = datetime.combine(day + timedelta(days=1), time.min, tzinfo=zone)
        end = midnight.astimezone(timezone.utc)
        # A late preference can move earlier to fit several sessions on the same day.
        start = max(start if start + timedelta(minutes=sessions * minutes) <= end
                    else end - timedelta(minutes=sessions * minutes),
                    earliest.astimezone(timezone.utc),
                    datetime.combine(day, time.min, tzinfo=zone).astimezone(timezone.utc))
        for remaining in range(sessions, 0, -1):
            duration = min(minutes, int((end - start).total_seconds() // 60) // remaining)
            if duration < 5:
                raise ValueError("There is too little time left. Move the deadline or reschedule other tasks.")
            for blocked_start, blocked_end in reservations:
                if start < blocked_end and start + timedelta(minutes=duration) > blocked_start:
                    start = blocked_end
                    duration = min(minutes, int((end - start).total_seconds() // 60) // remaining)
            if duration < 5:
                raise ValueError("There is too little time left. Move the deadline or reschedule other tasks.")
            schedule.append((start, duration))
            start += timedelta(minutes=duration)
    return schedule
