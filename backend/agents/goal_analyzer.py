from pydantic import BaseModel, Field
from backend.agents.llm import llm


class GoalInfo(BaseModel):

    goal: str = Field(
        description="The activity or objective the user wants to accomplish. Do not put the target score here."
    )

    deadline: str = Field(
        description="The time limit or deadline by which the goal should be completed. Example: 30 days."
    )

    available_time: str = Field(
        description="The amount of time the user has available to work on the goal. Example: 2 hours every day."
    )

    target: str = Field(
        description="The measurable result the user wants to achieve. Example: above 80%."
    )


structured_llm = llm.with_structured_output(
    GoalInfo,
    method="json_schema"
)


def analyze_goal(user_input: str) -> GoalInfo:

    prompt = f"""
You are AURA's Goal Analyzer.

Extract information from the user's request.

IMPORTANT:
- goal = WHAT the user wants to accomplish.
- deadline = WHEN the goal must be completed.
- available_time = HOW MUCH TIME the user can spend.
- target = WHAT RESULT the user wants.

Do NOT mix these fields.

Example:

User:
"I have an AI exam in 30 days. I can study 2 hours every day and I want to score above 80%."

Return:

goal = "Prepare for AI exam"
deadline = "30 days"
available_time = "2 hours every day"
target = "above 80%"

Now analyze this user request:

{user_input}
"""

    result = structured_llm.invoke(prompt)

    return result