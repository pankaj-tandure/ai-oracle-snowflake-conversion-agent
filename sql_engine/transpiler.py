
import sqlglot
from sqlglot.errors import ParseError, UnsupportedError


def convert_oracle_to_snowflake(oracle_sql: str) -> dict:
    """
    Converts Oracle SQL to Snowflake SQL using SQLGlot.
    """

    if not oracle_sql or not oracle_sql.strip():
        return {
            "status": "ERROR",
            "converted_sql": None,
            "warnings": ["SQL input is empty"]
        }

    try:
        converted_statements = sqlglot.transpile(
            oracle_sql,
            read="oracle",
            write="snowflake",
            pretty=True,
            unsupported_level=sqlglot.ErrorLevel.WARN
        )

        return {
            "status": "SUCCESS",
            "converted_sql": "\n;\n".join(
                converted_statements
            ),
            "warnings": []
        }

    except (ParseError, UnsupportedError) as error:
        return {
            "status": "ERROR",
            "converted_sql": None,
            "warnings": [str(error)]
        }

    except Exception as error:
        return {
            "status": "ERROR",
            "converted_sql": None,
            "warnings": [str(error)]
        }
