
import json

from backend.ai.analyst import get_groq_client, GROQ_MODEL


def compact_value(value, budget, depth=0):
    """Reduce large tool outputs while preserving useful information."""

    if budget["remaining"] <= 0:
        return "[Additional data omitted to control request size]"

    if depth >= 5:
        return "[Nested details omitted]"

    if isinstance(value, dict):
        compact = {}

        for index, (key, item) in enumerate(value.items()):
            if index >= 20 or budget["remaining"] <= 0:
                compact["additional_fields"] = "Omitted"
                break

            budget["remaining"] -= len(str(key)) + 4
            compact[str(key)] = compact_value(
                item, budget, depth + 1
            )

        return compact

    if isinstance(value, (list, tuple)):
        compact = []

        for item in value[:5]:
            if budget["remaining"] <= 0:
                break

            compact.append(
                compact_value(item, budget, depth + 1)
            )

        if len(value) > 5:
            compact.append(
                f"{len(value) - 5} additional items omitted"
            )

        return compact

    if isinstance(value, str):
        shortened = value[:400]
        budget["remaining"] -= len(shortened)
        return shortened

    if value is None or isinstance(value, (int, float, bool)):
        budget["remaining"] -= 20
        return value

    shortened = str(value)[:300]
    budget["remaining"] -= len(shortened)
    return shortened


def generate_agent_response(
    question: str,
    reasoning: str,
    tool_results: dict,
    execution_errors: dict | None = None,
) -> str:

    try:
        client = get_groq_client()

        budget = {"remaining": 5500}

        compact_results = compact_value(
            tool_results, budget
        )

        compact_errors = compact_value(
            execution_errors or {}, budget
        )

        results_json = json.dumps(
            compact_results,
            default=str,
            separators=(",", ":"),
        )

        errors_json = json.dumps(
            compact_errors,
            default=str,
            separators=(",", ":"),
        )

        system_prompt = """
You are the analytical reasoning engine of a
Decision Intelligence Platform.

Your responsibility is to explain actual results
produced by the platform's analytics, machine learning
and optimization tools.

STRICT EVIDENCE RULES:

1. Use only information contained in the supplied tool results.
2. Never invent numerical values, statistics or business facts.
3. Never assume a relationship between variables without evidence.
4. Correlation does not establish causation.
5. A balanced classification target does not guarantee
   good model performance.
6. A high data-quality score does not guarantee
   statistical reliability.
7. Zero skewness does not prove a normal distribution.
8. Do not describe a dataset as representative without evidence.
9. Do not interpret an ID column as a meaningful business variable
   unless its meaning is established.
10. Small datasets must be described as limited evidence.
11. Model predictions are estimates, not guaranteed outcomes.
12. Do not claim that an operation succeeded if its tool failed.
13. Clearly identify missing, omitted or incomplete results.
14. Never treat omitted information as evidence that something
    does not exist.

ANALYTICAL RULES:

- Explain important numerical metrics in simple language.
- Separate observed findings from possible interpretations.
- Label hypotheses and recommendations as possibilities.
- Explain relevant model evaluation metrics and limitations.
- Highlight failed tools and their impact on the analysis.
- Do not recommend a machine learning model without considering
  whether the available data supports the task.
- Do not make recommendations that require unsupported assumptions.

RESPONSE FORMAT:

1. Key Findings
2. Important Patterns
3. Business Implications
4. Limitations
5. Recommended Next Steps

Only include sections that are relevant to the user's question.

Keep the response concise, accurate and practical.

Do not generate SQL, Python or executable code.
"""

        user_prompt = f"""
USER QUESTION:
{question}

PLANNER SUMMARY:
{reasoning}

ACTUAL TOOL RESULTS:
{results_json}

TOOL EXECUTION ERRORS:
{errors_json}

Prepare the final business intelligence response.

Prioritize verified findings.
Clearly distinguish facts from interpretations.
Do not fill gaps in the data with assumptions.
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
            max_completion_tokens=1200,
            reasoning_effort="low",
        )

        answer = response.choices[0].message.content

        if not answer:
            raise ValueError(
                "The AI could not generate a final response."
            )

        return answer.strip()

    except Exception as error:
        raise RuntimeError(
            f"Final response generation failed: {error}"
        ) from error
