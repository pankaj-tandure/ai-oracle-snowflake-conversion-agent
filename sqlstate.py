from typing import TypedDict

class SQLState(TypedDict):
    oracle_sql: str
    parsed_sql: str
    converted_sql: str
    review_comments: str
    warnings: list
    validation_status: str