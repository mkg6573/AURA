from pydantic import BaseModel, Field
from backend.agents.llm import llm


# Represents one smaller task
class Task(BaseModel):
    title: str = Field(
        description="A specific actionable task required to achieve the main goal"
    )

    description: str = Field(
        description="A short explanation of what the task involves"
    )

    difficulty: str = Field(
        description="Difficulty of the task: easy, medium, or hard"
    )

# Represents the complete plan
class Plan(BaseModel):
    tasks: list[Task] = Field(
        description="A list of 5 to 10 major tasks that decompose the user's goal"
    )


# Force the LLM to return the Plan structure
structured_llm = llm.with_structured_output(Plan)


def create_plan(
    goal: str,
    deadline: str,
    available_time: str,
    target: str
) -> Plan:

    prompt = f"""
You are AURA's Planner Agent.

Your responsibility is ONLY to decompose the user's main goal
into smaller actionable tasks.

USER INFORMATION
----------------
Goal:
{goal}

Deadline:
{deadline}

Available Time:
{available_time}

Target:
{target}


IMPORTANT RULES
---------------

1. Create 5 to 10 major tasks.

2. Every task must directly contribute to achieving the goal.

3. Focus ONLY on WHAT needs to be done.

4. Do NOT create a daily schedule.

5. Do NOT assign dates.

6. Do NOT assign specific times.

7. Do NOT divide tasks into weeks.

8. Do NOT create a detailed study timetable.

9. Do NOT recommend books, websites, videos, or resources.

10. Do NOT create an exam-day checklist.

11. Do NOT explain your reasoning.

12. Do NOT add unrelated tasks.

13. Keep each task practical and actionable.

14. Assign a difficulty level to every task.

15. Difficulty must be ONLY one of:
    - easy
    - medium
    - hard

16. Use "easy" for basic concepts or straightforward tasks.

17. Use "medium" for tasks requiring moderate understanding,
    practice, or multiple concepts.

18. Use "hard" for advanced concepts, complex problem solving,
    or tasks requiring significant effort.

19. The difficulty should reflect the actual complexity of the task,
    not the user's overall goal.

20. Return the difficulty for every task in the structured Plan object.


EXAMPLE
-------

Goal:
Prepare for an AI exam.

Good tasks:
- Study AI fundamentals
- Study Machine Learning
- Study Deep Learning
- Practice AI questions
- Solve previous exam questions
- Take mock tests
- Analyze mistakes
- Revise weak topics


Bad tasks:
- Study Machine Learning for 30 minutes every day
- Study Machine Learning during week 2
- Take a mock test on day 25
- Watch a specific YouTube video


Now decompose the user's goal into major actionable tasks.
"""

    result = structured_llm.invoke(prompt)

    return result