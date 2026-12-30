
from agents.sql_converter import convert_sql
from agents.orchestrator import run_conversion

oracle_sql = """
SELECT
    EMPLOYEE_ID,
    NVL(FIRST_NAME, 'UNKNOWN') AS FIRST_NAME,
    ADD_MONTHS(HIRE_DATE, 6) AS NEXT_REVIEW_DATE
FROM EMPLOYEES
WHERE DEPARTMENT_ID = 10
"""

#result = convert_sql(oracle_sql)

#print("Status:", result["status"])

#print("\nConverted SQL:")
#print(result["converted_sql"])

#print("\nChanges:")
#for change in result["changes"]:
#    print(change)

#print("\nWarnings:")
#for warning in result["warnings"]:
#    print(warning)

#print("\nConfidence:", result["confidence"])

result = run_conversion(oracle_sql)

print("Original SQL:")
print(result["oracle_sql"])

print("\nConverted SQL:")
print(result["converted_sql"])

print("\nValidation:")
print(result["validation_status"])

print("\nWarnings:")
print(result["warnings"])