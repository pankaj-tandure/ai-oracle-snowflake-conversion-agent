
import os
from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()


class SQLChange(BaseModel):
    oracle_expression: str
    snowflake_expression: str
    explanation: str


class ConversionResult(BaseModel):
    converted_sql: str
    changes: list[SQLChange] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    unresolved_issues: list[str] = Field(default_factory=list)
    confidence: float = Field(ge=0, le=1)


def create_llm():
    return ChatGoogleGenerativeAI(
    model=os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite"),
    temperature=0,
    max_retries=2
    )


def convert_with_llm(
    oracle_sql: str,
    baseline_sql: str,
    reviewer_comments: str = ""
) -> ConversionResult:

    llm = create_llm().with_structured_output(
        ConversionResult,
        method="json_schema"
    )

    prompt_path = Path("prompts/converter_prompt.txt")

    system_prompt = prompt_path.read_text(
        encoding="utf-8"
    )

    user_prompt = f"""
Original Oracle SQL:

<oracle_sql>
{oracle_sql}
</oracle_sql>

Initial SQLGlot conversion:

<baseline_sql>
{baseline_sql}
</baseline_sql>

Reviewer feedback from previous attempt:

{reviewer_comments or "None"}

Please review and improve the conversion.
"""

    result = llm.invoke([
        ("system", system_prompt),
        ("human", user_prompt)
    ])

    return result
