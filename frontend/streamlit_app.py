
import uuid
import streamlit as st

from agents.orchestrator import (
    start_conversion,
    submit_review
)

st.set_page_config(
    page_title="Oracle to Snowflake AI Converter",
    layout="wide"
)

st.title("Oracle to Snowflake AI Converter")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = None

if "pending" not in st.session_state:
    st.session_state.pending = False

if "result" not in st.session_state:
    st.session_state.result = None


uploaded_file = st.file_uploader(
    "Upload Oracle SQL",
    type=["sql"]
)

sql_text = st.text_area(
    "Oracle SQL",
    height=220
)

if uploaded_file:
    sql_text = uploaded_file.getvalue().decode("utf-8")


if st.button("Start Conversion"):

    if not sql_text.strip():
        st.error("Enter SQL first.")

    else:
        thread_id = str(uuid.uuid4())

        st.session_state.thread_id = thread_id

        with st.spinner("AI agents processing SQL..."):

            result = start_conversion(
                sql_text,
                thread_id
            )

        st.session_state.result = result

        st.session_state.pending = (
            "__interrupt__" in result
        )

        st.rerun()


if st.session_state.result:

    result = st.session_state.result

    st.subheader("Conversion Result")

    st.code(
        result.get("converted_sql", ""),
        language="sql"
    )

    st.write(
        "Validation:",
        result.get("validation_status")
    )

    for warning in result.get("warnings", []):
        st.warning(warning)

    if st.session_state.pending:

        st.subheader("Human Approval")

        decision = st.radio(
            "Choose your action",
            ["Approve", "Request Revision", "Reject"]
        )

        comments = st.text_area(
            "Reviewer comments"
        )

        if st.button("Submit Decision"):

            action_map = {
                "Approve": "approve",
                "Request Revision": "revise",
                "Reject": "reject"
            }

            with st.spinner("Resuming agent workflow..."):

                result = submit_review(
                    st.session_state.thread_id,
                    action_map[decision],
                    comments
                )

            st.session_state.result = result

            st.session_state.pending = (
                "__interrupt__" in result
            )

            st.rerun()

    else:

        status = result.get("status")

        if status == "APPROVED":

            st.success("SQL conversion approved.")

            st.download_button(
                "Download approved SQL",
                result["converted_sql"],
                file_name="approved_snowflake.sql"
            )

        elif status == "REJECTED":

            st.error("SQL conversion rejected.")
