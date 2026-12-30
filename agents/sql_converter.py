
from sql_engine.transpiler import convert_oracle_to_snowflake
from agents.llm_converter import convert_with_llm


def convert_sql(
    oracle_sql: str,
    reviewer_comments: str = ""
) -> dict:

    baseline = convert_oracle_to_snowflake(oracle_sql)

    if baseline["status"] == "ERROR":
        baseline_sql = ""
        initial_warnings = baseline["warnings"]
    else:
        baseline_sql = baseline["converted_sql"]
        initial_warnings = baseline["warnings"]

    try:
        result = convert_with_llm(
            oracle_sql=oracle_sql,
            baseline_sql=baseline_sql,
            reviewer_comments=reviewer_comments
        )

        return {
            "status": "SUCCESS",
            "converted_sql": result.converted_sql,
            "changes": [
                change.model_dump()
                for change in result.changes
            ],
            "warnings": initial_warnings + result.warnings,
            "unresolved_issues": result.unresolved_issues,
            "confidence": result.confidence
        }

    except Exception as error:
        return {
            "status": "ERROR",
            "converted_sql": baseline_sql or None,
            "changes": [],
            "warnings": initial_warnings + [
                f"LLM conversion failed: {str(error)}"
            ],
            "unresolved_issues": [
                "LLM review could not be completed"
            ],
            "confidence": 0.0
        }
