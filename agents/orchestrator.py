
import sqlite3

from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt

from langgraph.checkpoint.sqlite import SqliteSaver

from agents.state import SQLState
from agents.sql_analyzer import analyze_sql
from agents.sql_converter import convert_sql
from agents.sql_reviewer import review_sql
from agents.sql_validator import validate_snowflake_sql


def conversion_node(state: dict) -> dict:

    result = convert_sql(
        state["oracle_sql"],
        state.get("review_comments", "")
    )

    return {
        "converted_sql": result.get("converted_sql") or "",
        "changes": result.get("changes", []),
        "warnings": (
            state.get("warnings", [])
            + result.get("warnings", [])
        ),
        "unresolved_issues": result.get(
            "unresolved_issues", []
        ),
        "confidence": result.get("confidence", 0),
        "status": result["status"]
    }


def human_review(state: dict) -> dict:

    decision = interrupt({
        "oracle_sql": state["oracle_sql"],
        "converted_sql": state["converted_sql"],
        "warnings": state.get("warnings", []),
        "validation_status": state.get(
            "validation_status"
        ),
        "review_recommendation": state.get(
            "review_recommendation"
        ),
        "revision_count": state.get("revision_count", 0)
    })

    return {
        "review_decision": decision["decision"],
        "review_comments": decision.get("comments", ""),
        "revision_count": (
            state.get("revision_count", 0)
            + (1 if decision["decision"] == "revise" else 0)
        )
    }


def route_after_review(state: dict):

    decision = state.get("review_decision")

    if decision == "approve":
        return "approved"

    if decision == "revise":
        if state.get("revision_count", 0) <= 2:
            return "revise"

    return "rejected"


def approved_node(state: dict) -> dict:

    return {"status": "APPROVED"}


def rejected_node(state: dict) -> dict:

    return {"status": "REJECTED"}


def build_graph():

    workflow = StateGraph(SQLState)

    workflow.add_node("analyzer", analyze_sql)
    workflow.add_node("converter", conversion_node)
    workflow.add_node("reviewer", review_sql)
    workflow.add_node("validator", validate_snowflake_sql)
    workflow.add_node("human_review", human_review)

    workflow.add_node("approved", approved_node)
    workflow.add_node("rejected", rejected_node)

    workflow.add_edge(START, "analyzer")
    workflow.add_edge("analyzer", "converter")
    workflow.add_edge("converter", "reviewer")
    workflow.add_edge("reviewer", "validator")
    workflow.add_edge("validator", "human_review")

    workflow.add_conditional_edges(
        "human_review",
        route_after_review,
        {
            "approved": "approved",
            "revise": "converter",
            "rejected": "rejected"
        }
    )

    workflow.add_edge("approved", END)
    workflow.add_edge("rejected", END)

    connection = sqlite3.connect(
        "checkpoints.sqlite",
        check_same_thread=False
    )

    checkpointer = SqliteSaver(connection)
    checkpointer.setup()

    return workflow.compile(
        checkpointer=checkpointer
    )


sql_agent = build_graph()


def start_conversion(oracle_sql: str, thread_id: str):

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    initial_state = {
        "oracle_sql": oracle_sql,
        "warnings": [],
        "unresolved_issues": [],
        "review_comments": "",
        "revision_count": 0
    }

    return sql_agent.invoke(initial_state, config)


def submit_review(
    thread_id: str,
    decision: str,
    comments: str = ""
):

    from langgraph.types import Command

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    return sql_agent.invoke(
        Command(
            resume={
                "decision": decision,
                "comments": comments
            }
        ),
        config
    )
