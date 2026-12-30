
import sqlglot


def analyze_sql(state: dict) -> dict:

    oracle_sql = state["oracle_sql"]

    try:
        expressions = sqlglot.parse(
            oracle_sql,
            read="oracle"
        )

        statements = [
            expression
            for expression in expressions
            if expression is not None
        ]

        return {
            "parsed_sql": "\n".join(
                str(expression) for expression in statements
            ),
            "warnings": [],
            "status": "ANALYZED"
        }

    except Exception as error:

        return {
            "parsed_sql": "",
            "warnings": [str(error)],
            "status": "ANALYSIS_FAILED"
        }
