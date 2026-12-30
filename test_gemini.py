from agents.llm_converter import create_llm

response = create_llm().invoke(
    "Convert Oracle SQL SYSDATE to Snowflake SQL."
)

print(response.content)