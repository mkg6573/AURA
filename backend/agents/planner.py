from typing import Literal

from pydantic import BaseModel, Field
from backend.agents.llm import invoke_structured


# Represents one smaller task
class Task(BaseModel):
    title: str = Field(
        min_length=1, max_length=255,
        description="A specific actionable task required to achieve the main goal"
    )

    description: str = Field(
        description="A short explanation of what the task involves"
    )

    difficulty: Literal["easy", "medium", "hard"] = Field(
        description="Difficulty of the task: easy, medium, or hard"
    )


# Represents the complete plan
class Plan(BaseModel):
    tasks: list[Task] = Field(
        min_length=5, max_length=10,
        description="A list of 5 to 10 major tasks that decompose the user's goal"
    )


def create_plan(
    goal: str,
    deadline: str,
    available_time: str,
    target: str,
    reflection: str = ""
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


PREVIOUS REFLECTION
-------------------
{reflection}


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


REFLECTION RULES
---------------

21. Use the previous reflection only when it is relevant
    to improving the new plan.

22. If the reflection identifies that the user struggles
    with large or complex tasks, make the tasks more manageable.

23. If the reflection recommends breaking large topics
    into smaller tasks, follow that recommendation.

24. Do NOT blindly follow the reflection if it is unrelated
    to the current goal.

25. Do NOT invent user behavior that is not present
    in the previous reflection.


EXAMPLE
-------

Goal:
Prepare for an AI exam.

Previous Reflection:
The user struggles with large tasks.
Break large topics into smaller manageable tasks.

Good tasks:
- Review AI fundamentals
- Study Machine Learning fundamentals
- Practice basic Machine Learning problems
- Study Deep Learning concepts
- Practice Deep Learning problems
- Solve previous exam questions
- Analyze mistakes
- Revise weak topics


Bad tasks:
- Study Machine Learning for 30 minutes every day
- Study Machine Learning during week 2
- Take a mock test on day 25
- Watch a specific YouTube video


Now decompose the user's goal into major actionable tasks
while appropriately using the previous reflection.
"""

    return invoke_structured(Plan, prompt)
