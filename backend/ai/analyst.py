
import json
import os
import re
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


# Load environment variables from the project root.
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env", override=True)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-20b"
)


def get_groq_client():
    """Create and return a Groq API client."""

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing from the project root .env file."
        )

    return Groq(api_key=GROQ_API_KEY)


def generate_sql_query(question: str, df) -> str:
    """
    Convert a user's natural-language question into a
    read-only SQL query for the uploaded dataset.
    """

    if not question or not question.strip():
        raise ValueError("Please enter a question.")

    if df.empty or len(df.columns) == 0:
        raise ValueError("The dataset is empty.")

    # Share column names and data types, not the full dataset.
    schema = [
        {
            "column": str(column),
            "data_type": str(df[column].dtype)
        }
        for column in df.columns
    ]

    client = get_groq_client()

    system_prompt = """
You are an expert data analyst who converts natural-language
questions into DuckDB SQL queries.

Rules:
1. The uploaded dataset is available as a table named dataset.
2. Use only column names provided in the schema.
3. Generate exactly one SQL query.
4. Only generate SELECT queries.
5. Never generate data-changing statements.
6. Do not invent columns or data.
7. Use DuckDB-compatible SQL syntax.
8. Return only the SQL query without explanations,
   markdown formatting, or code fences.
9. If the question cannot be answered using the schema,
   return: CANNOT_ANSWER
"""

    user_prompt = f"""
Dataset schema:
{json.dumps(schema, indent=2)}

User question:
{question}

Generate the SQL query.
"""

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=0,
            max_completion_tokens=1000,
            reasoning_effort="low"
        )

        generated_sql = response.choices[0].message.content

        if not generated_sql:
            raise ValueError(
                "The AI did not generate a SQL query."
            )

        generated_sql = generated_sql.strip()

        # Remove markdown code fences if present.
        generated_sql = re.sub(
            r"^```(?:sql)?\s*|\s*```$",
            "",
            generated_sql,
            flags=re.IGNORECASE
        ).strip()

        if generated_sql == "CANNOT_ANSWER":
            raise ValueError(
                "This question cannot be answered using the dataset columns."
            )

        # Basic first-layer validation.
        if not re.match(
            r"^(SELECT|WITH)\b",
            generated_sql,
            re.IGNORECASE
        ):
            raise ValueError(
                "The AI generated an invalid SQL query."
            )

        return generated_sql

    except ValueError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"Groq SQL generation failed: {str(error)}"
        ) from error


def generate_result_explanation(
    question: str,
    sql_result: dict
) -> str:
    """
    Generate a natural-language explanation from SQL results.

    Only the query results are sent to Groq, not the full dataset.
    """

    client = get_groq_client()

    # Limit the information sent to the AI.
    result_summary = {
        "columns": sql_result.get("columns", []),
        "rows": sql_result.get("rows", [])[:20],
        "returned_rows": sql_result.get("returned_rows", 0),
        "truncated": sql_result.get("truncated", False)
    }

    system_prompt = """
You are an experienced data analyst.

Explain SQL query results in simple, clear English.

Rules:
1. Answer the user's original question directly.
2. Use only the information provided in the SQL results.
3. Never invent numbers, facts, or conclusions.
4. If the results are empty, clearly say that no matching
   records were found.
5. If results are truncated, mention that only a portion
   of the results is being shown.
6. Keep the explanation concise and understandable.
7. Do not generate SQL.
"""

    user_prompt = f"""
User question:
{question}

SQL query results:
{json.dumps(result_summary, default=str, indent=2)}

Explain what these results tell us.
"""

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=0,
            max_completion_tokens=500,
            reasoning_effort="low"
        )

        explanation = response.choices[0].message.content

        if not explanation:
            raise ValueError(
                "The AI could not generate a result explanation."
            )

        return explanation.strip()

    except ValueError:
        raise

    except Exception as error:
        raise RuntimeError(
            f"Groq result explanation failed: {str(error)}"
        ) from error
