
from sql_engine.transpiler import convert_oracle_to_snowflake


def test_nvl_conversion():

    sql = """
    SELECT NVL(SALARY, 0)
    FROM EMPLOYEES
    """

    result = convert_oracle_to_snowflake(sql)

    assert result["status"] == "SUCCESS"
    assert "COALESCE" in result["converted_sql"].upper()


def test_empty_sql():

    result = convert_oracle_to_snowflake("")

    assert result["status"] == "ERROR"


def test_add_months_conversion():

    sql = """
    SELECT ADD_MONTHS(HIRE_DATE, 6)
    FROM EMPLOYEES
    """

    result = convert_oracle_to_snowflake(sql)

    assert result["status"] == "SUCCESS"


def test_snowflake_syntax():

    import sqlglot

    sql = """
    SELECT COALESCE(SALARY, 0)
    FROM EMPLOYEES
    LIMIT 10
    """

    parsed = sqlglot.parse(
        sql,
        read="snowflake"
    )

    assert len(parsed) == 1
