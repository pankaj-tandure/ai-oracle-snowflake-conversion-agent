
from typing import TypedDict


class SQLState(TypedDict, total=False):

    oracle_sql: str
    parsed_sql: str
    converted_sql: str

    changes: list
    warnings: list
    unresolved_issues: list

    review_comments: str
    review_recommendation: str

    confidence: float

    validation_status: str
    validation_errors: list

    review_decision: str
    revision_count: int

    status: str
