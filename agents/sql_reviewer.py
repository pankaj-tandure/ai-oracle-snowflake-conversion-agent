
from agents.llm_converter import create_llm
from pydantic import BaseModel, Field


class ReviewResult(BaseModel):
    issues: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    recommendation: str


def review_sql(state: dict) -> dict:

    llm = create_llm().with_structured_output(
        ReviewResult
    )

    prompt = f"""
You are a senior SQL migration reviewer.

Compare the original Oracle SQL with the converted
Snowflake SQL.

Look for:

1. Incorrect function conversions.
2. Changed business logic.
3. Date and timestamp differences.
4. Incorrect ROWNUM conversion.
5. NULL handling differences.
6. Unsupported Oracle syntax.
7. Missing conditions or joins.

Original SQL:
{state['oracle_sql']}

Converted SQL:
{state['converted_sql']}

Return issues, warnings and a recommendation.
Do not assume execution has occurred.
"""

    result = llm.invoke(prompt)

    return {
        "warnings": (
            state.get("warnings", [])
            + result.warnings
        ),
        "unresolved_issues": (
            state.get("unresolved_issues", [])
            + result.issues
        ),
        "review_recommendation": result.recommendation
    }
