
import json

from backend.ai.analyst import get_groq_client, GROQ_MODEL
from backend.agent.tools import TOOL_CATALOG


def plan_agent_actions(
    question: str,
    parameters: dict | None = None,
    conversation_history: list[dict] | None = None,
) -> dict:
    """
    Classify user intent and select appropriate tools.

    Supports:
    - New dataset analysis
    - Conversational follow-ups
    - Follow-ups requiring additional analysis
    """

    if not question or not question.strip():
        raise ValueError("Please enter a business question.")

    if parameters is None:
        parameters = {}

    if not isinstance(parameters, dict):
        raise ValueError("Parameters must be a dictionary.")

    if conversation_history is None:
        conversation_history = []

    client = get_groq_client()

    available_tools = json.dumps(TOOL_CATALOG, indent=2)

    recent_history = conversation_history[-20:]

    system_prompt = """
You are the intelligent planning engine of a Decision Intelligence Platform.

Your responsibility is to understand the user's intent and decide
whether existing dataset tools are required.

FIRST: CLASSIFY THE USER'S INTENT.

Choose exactly one:

1. "analysis"
   The user requests new calculations, dataset exploration,
   predictions, visualizations, cleaning, optimization,
   or other operations requiring platform tools.

2. "conversation"
   The user asks for an explanation, clarification, summary,
   or reference to something already discussed.
   No new dataset calculation is required.

3. "combined"
   The user refers to previous discussion AND requests new
   calculations or analysis.

TOOL SELECTION RULES:

1. Select tools ONLY from the provided catalogue.
2. Never invent tools.
3. Select only tools relevant to the current request.
4. Use multiple tools when genuinely necessary.
5. Respect tool dependencies.
6. Never invent profits, resource limits, resource changes,
   target columns, dates or other business inputs.
7. Never fabricate tool arguments.
8. Python will validate required parameters.
9. Do not select SQL simply because a question mentions
   a dataset column.
10. Questions about previous answers do not automatically
    require SQL or other dataset tools.
11. For combined requests, select tools only for the new
    analysis being requested.

TOOL GUIDANCE:

- Dataset overview -> profile
- Dataset cleaning -> clean
- Dataset quality -> data_quality
- Statistical exploration -> eda
- Chart requests -> visualizations
- New natural-language dataset questions -> sql_analyst
- Numerical prediction -> regression
- Category prediction -> classification
- Record segmentation -> clustering
- Future value prediction over time -> forecasting
- Unusual records -> anomaly_detection
- Production planning -> optimization
- Resource scenario comparison -> what_if
- Business recommendations -> recommendations

IMPORTANT:

The conversation history provides context, not permission to
invent previous findings.

If the user refers to an earlier finding, use the history
to understand what they mean.

Return ONLY valid JSON in this exact structure:

{
    "intent": "analysis",
    "selected_tools": [],
    "reasoning": ""
}
"""

    user_prompt = f"""
AVAILABLE TOOLS:

{available_tools}

PREVIOUS CONVERSATION HISTORY:

{json.dumps(recent_history, default=str, indent=2)}

CURRENT USER QUESTION:

{question}

USER-SUPPLIED PARAMETERS:

{json.dumps(parameters, default=str, indent=2)}

Classify the intent and select appropriate tools.
Do not generate tool arguments.
"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],
        temperature=0,
        max_completion_tokens=1000,
        reasoning_effort="low",
    )

    content = response.choices[0].message.content

    if not content:
        raise RuntimeError(
            "The AI planner returned an empty response."
        )

    content = content.strip()

    if content.startswith("```"):
        content = (
            content.replace("```json", "")
            .replace("```", "")
            .strip()
        )

    try:
        plan = json.loads(content)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "The AI planner returned invalid JSON."
        ) from exc

    if not isinstance(plan, dict):
        raise ValueError("The AI planner returned an invalid plan.")

    intent = plan.get("intent", "analysis")

    if intent not in {"analysis", "conversation", "combined"}:
        intent = "analysis"

    selected_tools = plan.get("selected_tools", [])

    if not isinstance(selected_tools, list):
        raise ValueError("Invalid tool selection.")

    allowed_tools = {
        tool["name"]: tool
        for tool in TOOL_CATALOG
    }

    selected_tools = list(dict.fromkeys(
        tool
        for tool in selected_tools
        if isinstance(tool, str) and tool in allowed_tools
    ))

    # A purely conversational request must not execute tools.
    if intent == "conversation":
        selected_tools = []

    tool_arguments = {}
    missing_parameters = []

    for tool_name in selected_tools:

        supplied_arguments = {}

        required_parameters = allowed_tools[
            tool_name
        ].get("required_parameters", [])

        for parameter in required_parameters:

            if tool_name == "sql_analyst" and parameter == "question":
                supplied_arguments[parameter] = question
                continue

            if (
                tool_name == "recommendations"
                and parameter == "optimization_result"
            ):
                continue

            value = parameters.get(parameter)

            if value is None or value == "":
                missing_parameters.append(
                    f"{tool_name}: {parameter}"
                )
            else:
                supplied_arguments[parameter] = value

        tool_arguments[tool_name] = supplied_arguments

    if (
        "what_if" in selected_tools
        and "optimization" not in selected_tools
        and not parameters.get("optimization_result")
    ):
        missing_parameters.append(
            "what_if: optimization_result or an optimization baseline"
        )

    if (
        "recommendations" in selected_tools
        and "optimization" not in selected_tools
        and not parameters.get("optimization_result")
    ):
        missing_parameters.append(
            "recommendations: optimization_result or an optimization baseline"
        )

    return {
        "intent": intent,
        "selected_tools": selected_tools,
        "reasoning": str(plan.get("reasoning", "")),
        "missing_parameters": list(dict.fromkeys(missing_parameters)),
        "tool_arguments": tool_arguments,
    }
