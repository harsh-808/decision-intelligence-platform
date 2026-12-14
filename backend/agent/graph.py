
from typing import Any, TypedDict

import pandas as pd

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from backend.agent.planner import plan_agent_actions
from backend.agent.executor import execute_agent_tools
from backend.agent.response import generate_agent_response


class AgentState(TypedDict):
    """
    Shared state passed between LangGraph nodes.
    """

    dataset_id: str
    session_id: str
    question: str
    parameters: dict

    intent: str
    selected_tools: list[str]
    reasoning: str
    missing_parameters: list[str]
    tool_arguments: dict

    tool_results: dict[str, Any]
    execution_errors: dict[str, Any]

    conversation_history: list[dict[str, str]]

    final_answer: str
    error: str


def build_conversation_context(
    history: list[dict[str, str]],
    current_question: str,
) -> str:
    """
    Combine previous conversation messages with
    the current user question.
    """

    context_parts = []

    for message in history[-20:]:
        role = message.get("role", "user").upper()
        content = message.get("content", "")

        context_parts.append(f"{role}: {content}")

    context_parts.append(f"USER: {current_question}")

    return "\n\n".join(context_parts)


def planner_node(state: AgentState) -> dict:
    """
    Classify intent and plan tool execution using
    the current question and previous conversation.
    """

    plan = plan_agent_actions(
        question=state["question"],
        parameters=state.get("parameters", {}),
        conversation_history=state.get(
            "conversation_history", []
        ),
    )

    return {
        "intent": plan.get("intent", "analysis"),
        "selected_tools": plan.get("selected_tools", []),
        "reasoning": plan.get("reasoning", ""),
        "missing_parameters": plan.get("missing_parameters", []),
        "tool_arguments": plan.get("tool_arguments", {}),
    }


def route_after_planner(state: AgentState) -> str:
    """
    Route the request based on the planner's decision.
    """

    if state.get("missing_parameters"):
        return "response"

    if not state.get("selected_tools"):
        return "response"

    return "execute"


def execution_node(
    state: AgentState,
    config: RunnableConfig,
) -> dict:
    """
    Execute selected tools.

    DataFrame is supplied through runtime configuration,
    never stored inside checkpointed AgentState.
    """

    configurable = config.get("configurable", {})
    dataframe = configurable.get("dataframe")

    if not isinstance(dataframe, pd.DataFrame):
        return {
            "tool_results": {},
            "execution_errors": {
                "dataframe": "Dataset could not be loaded for tool execution."
            },
        }

    try:
        result = execute_agent_tools(
            df=dataframe,
            selected_tools=state["selected_tools"],
            tool_arguments=state.get("tool_arguments", {}),
        )

        return {
            "tool_results": result.get("tool_results", {}),
            "execution_errors": result.get("execution_errors", {}),
        }

    except Exception as exc:
        return {
            "tool_results": {},
            "execution_errors": {
                "execution": str(exc)
            },
        }


def response_node(state: AgentState) -> dict:
    """
    Generate a grounded response using conversation
    history, planner reasoning and tool results.
    """

    context = build_conversation_context(
        state.get("conversation_history", []),
        state["question"],
    )

    missing_parameters = state.get("missing_parameters", [])

    if missing_parameters:
        final_answer = (
            "I need a few more details before I can perform "
            "this analysis:\n\n"
            + "\n".join(
                f"- {parameter}"
                for parameter in missing_parameters
            )
        )

    else:
        try:
            final_answer = generate_agent_response(
                question=context,
                reasoning=state.get("reasoning", ""),
                tool_results=state.get("tool_results", {}),
                execution_errors=state.get("execution_errors", {}),
            )

        except Exception as exc:
            print(f"Response generation error: {exc}")

            final_answer = (
                "I understood your question, but encountered "
                "an error while generating the response. "
                "Please try again."
            )

    updated_history = list(
        state.get("conversation_history", [])
    )

    updated_history.append({
        "role": "user",
        "content": state["question"],
    })

    updated_history.append({
        "role": "assistant",
        "content": final_answer,
    })

    updated_history = updated_history[-20:]

    return {
        "final_answer": final_answer,
        "conversation_history": updated_history,
        "error": "",
    }


def build_agent_graph():
    """
    Build and compile the LangGraph workflow.
    """

    workflow = StateGraph(AgentState)

    workflow.add_node("planner", planner_node)
    workflow.add_node("executor", execution_node)
    workflow.add_node("response", response_node)

    workflow.add_edge(START, "planner")

    workflow.add_conditional_edges(
        "planner",
        route_after_planner,
        {
            "execute": "executor",
            "response": "response",
        },
    )

    workflow.add_edge("executor", "response")
    workflow.add_edge("response", END)

    memory = MemorySaver()

    return workflow.compile(checkpointer=memory)


agent_graph = build_agent_graph()


def run_agent(
    dataset_id: str,
    session_id: str,
    question: str,
    dataframe: pd.DataFrame,
    parameters: dict | None = None,
) -> dict:
    """
    Run the agent with session-based conversation memory.
    """

    if not isinstance(dataframe, pd.DataFrame):
        raise ValueError("A valid pandas DataFrame is required.")

    if dataframe.empty:
        raise ValueError("The uploaded dataset is empty.")

    if not session_id or not session_id.strip():
        raise ValueError("A valid session ID is required.")

    if not question or not question.strip():
        raise ValueError("Please enter a question.")

    thread_id = f"{dataset_id}:{session_id}"

    checkpoint_config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    previous_state = agent_graph.get_state(checkpoint_config)

    conversation_history = []

    if previous_state and previous_state.values:
        conversation_history = previous_state.values.get(
            "conversation_history",
            [],
        )

    initial_state: AgentState = {
        "dataset_id": dataset_id,
        "session_id": session_id,
        "question": question.strip(),
        "parameters": parameters or {},

        "intent": "analysis",
        "selected_tools": [],
        "reasoning": "",
        "missing_parameters": [],
        "tool_arguments": {},

        "tool_results": {},
        "execution_errors": {},

        "conversation_history": conversation_history,

        "final_answer": "",
        "error": "",
    }

    runtime_config = {
        "configurable": {
            "thread_id": thread_id,
            "dataframe": dataframe,
        }
    }

    result = agent_graph.invoke(
        initial_state,
        config=runtime_config,
    )

    return result
