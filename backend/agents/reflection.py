from pydantic import BaseModel, Field
from backend.agents.llm import llm


class Reflection(BaseModel):
    summary: str = Field(
        description="Short summary of the user's recent task performance"
    )

    strengths: list[str] = Field(
        description="Things the user performed well at"
    )

    weaknesses: list[str] = Field(
        description="Areas where the user struggled"
    )

    recommendation: str = Field(
        description="One practical recommendation for improving future task planning"
    )


structured_llm = llm.with_structured_output(Reflection)


def reflect_on_outcomes(outcomes: list[dict]) -> Reflection:

    prompt = f"""
You are AURA's Reflection Agent.

Analyze the user's recent task outcomes.

OUTCOMES:
{outcomes}

Identify:

1. A short summary of performance.
2. Strengths.
3. Weaknesses.
4. One practical recommendation for future planning.

IMPORTANT:
- Do not invent information.
- Base your reflection only on the provided outcomes.
- Do not modify the rewards.
- Do not create new tasks.
- Keep the recommendation practical and concise.

Return only the structured Reflection object.
"""

    result = structured_llm.invoke(prompt)

    return result