
from typing import Any

import pandas as pd

from backend.agent.tools import (
    TOOL_CATALOG,
    execute_tool,
)


EXECUTION_ORDER = {
    "optimization": 1,
    "what_if": 2,
    "recommendations": 3,
}


def execute_agent_tools(
    df: pd.DataFrame,
    selected_tools: list[str],
    tool_arguments: dict[str, dict],
) -> dict[str, Any]:
    """
    Execute approved tools in dependency-aware order.

    Successful tool results are shared with subsequent tools.
    Individual tool failures do not stop other executions.
    """

    if not isinstance(df, pd.DataFrame) or df.empty:
        raise ValueError("A valid, non-empty dataset is required.")

    if not isinstance(selected_tools, list):
        raise ValueError("Selected tools must be provided as a list.")

    if not isinstance(tool_arguments, dict):
        raise ValueError("Tool arguments must be provided as a dictionary.")

    if not selected_tools:
        return {
            "tool_results": {},
            "execution_errors": {},
        }

    allowed_tools = {
        tool["name"]: tool
        for tool in TOOL_CATALOG
    }

    previous_results = {}
    execution_errors = {}

    # Remove duplicates and reject invalid tool names.
    unique_tools = list(dict.fromkeys(selected_tools))

    approved_tools = []

    for tool_name in unique_tools:
        if not isinstance(tool_name, str) or tool_name not in allowed_tools:
            execution_errors[str(tool_name)] = "Tool is not approved."
            continue

        approved_tools.append(tool_name)

    # Execute tools in dependency-aware order.
    approved_tools.sort(
        key=lambda name: EXECUTION_ORDER.get(name, 0)
    )

    for tool_name in approved_tools:

        arguments = tool_arguments.get(tool_name, {})

        if not isinstance(arguments, dict):
            execution_errors[tool_name] = (
                "Invalid tool arguments. Expected a dictionary."
            )
            continue

        required_parameters = allowed_tools[
            tool_name
        ].get("required_parameters", [])

        missing = []

        for parameter in required_parameters:

            # Recommendations can consume an earlier
            # optimization result automatically.
            if (
                tool_name == "recommendations"
                and parameter == "optimization_result"
                and previous_results.get("optimization") is not None
            ):
                continue

            value = arguments.get(parameter)

            if value is None or value == "":
                missing.append(parameter)

        if missing:
            execution_errors[tool_name] = (
                "Missing required parameters: "
                + ", ".join(missing)
            )
            continue

        # What-if requires an optimization baseline.
        if tool_name == "what_if":
            has_baseline = (
                previous_results.get("optimization") is not None
                or arguments.get("optimization_result") is not None
            )

            if not has_baseline:
                execution_errors[tool_name] = (
                    "What-if analysis requires an optimization "
                    "baseline. Run optimization first or supply "
                    "an optimization result."
                )
                continue

        # Recommendations require an optimization baseline.
        if tool_name == "recommendations":
            has_baseline = (
                previous_results.get("optimization") is not None
                or arguments.get("optimization_result") is not None
            )

            if not has_baseline:
                execution_errors[tool_name] = (
                    "Recommendations require an optimization "
                    "result. Run optimization first or supply "
                    "an optimization result."
                )
                continue

        try:
            result = execute_tool(
                tool_name=tool_name,
                df=df,
                arguments=arguments,
                previous_results=previous_results,
            )

            previous_results[tool_name] = result

        except Exception as error:
            execution_errors[tool_name] = (
                f"Execution failed: {str(error)}"
            )

    return {
        "tool_results": previous_results,
        "execution_errors": execution_errors,
    }
