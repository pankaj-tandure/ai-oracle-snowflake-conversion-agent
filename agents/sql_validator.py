
import sqlglot


def validate_snowflake_sql(state: dict) -> dict:

    try:
        expressions = sqlglot.parse(
            state["converted_sql"],
            read="snowflake"
        )

        if not expressions or any(
            expression is None for expression in expressions
        ):
            raise ValueError("Empty or invalid SQL statement")

        return {
            "validation_status": "SYNTAX_VALID",
            "validation_errors": []
        }

    except Exception as error:

        return {
            "validation_status": "SYNTAX_INVALID",
            "validation_errors": [str(error)]
        }
