
import re
import time
import threading

import duckdb
import pandas as pd


MAX_RESULT_ROWS = 1000
MAX_QUERY_LENGTH = 10000
QUERY_TIMEOUT_SECONDS = 10
MAX_MEMORY_LIMIT = "256MB"


ALLOWED_QUERY_START = re.compile(
    r"^(SELECT|WITH)\b",
    re.IGNORECASE
)

BLOCKED_KEYWORDS = {
    "INSERT", "UPDATE", "DELETE", "CREATE", "DROP",
    "ALTER", "TRUNCATE", "ATTACH", "DETACH", "COPY",
    "EXPORT", "IMPORT", "INSTALL", "LOAD", "PRAGMA",
    "CALL", "SET", "RESET", "VACUUM", "EXECUTE",
    "PREPARE", "DEALLOCATE", "TRANSACTION", "COMMIT",
    "ROLLBACK", "BEGIN"
}


def validate_query(query: str) -> str:
    """Validate a SQL query before execution."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("SQL query cannot be empty.")

    query = query.strip()

    if len(query) > MAX_QUERY_LENGTH:
        raise ValueError(
            f"SQL query cannot exceed {MAX_QUERY_LENGTH} characters."
        )

    # Remove SQL comments for validation.
    validation_query = re.sub(
        r"/\*.*?\*/|--[^\n]*",
        " ",
        query,
        flags=re.DOTALL
    ).strip()

    if not validation_query:
        raise ValueError("SQL query cannot be empty.")

    # Allow at most one optional trailing semicolon.
    if validation_query.endswith(";"):
        validation_query = validation_query[:-1].strip()

    if ";" in validation_query:
        raise ValueError("Multiple SQL statements are not allowed.")

    if not ALLOWED_QUERY_START.match(validation_query):
        raise ValueError("Only SELECT and WITH queries are allowed.")

    # Reject potentially unsafe SQL operations.
    tokens = re.findall(
        r"\b[A-Za-z_][A-Za-z0-9_]*\b",
        validation_query
    )

    for token in tokens:
        if token.upper() in BLOCKED_KEYWORDS:
            raise ValueError(
                f"The SQL operation '{token.upper()}' is not allowed."
            )

    return validation_query


def execute_sql_query(
    df: pd.DataFrame,
    query: str,
    max_rows: int = MAX_RESULT_ROWS
) -> dict:
    """
    Execute a restricted read-only SQL query on an uploaded DataFrame.

    The DataFrame is registered as a temporary table named 'dataset'.
    Query execution and result fetching are subject to a time limit.
    """

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Invalid dataset. Expected a Pandas DataFrame.")

    if df.empty or len(df.columns) == 0:
        raise ValueError("Cannot query an empty dataset.")

    if not isinstance(max_rows, int) or isinstance(max_rows, bool):
        raise ValueError("max_rows must be an integer.")

    if not 1 <= max_rows <= MAX_RESULT_ROWS:
        raise ValueError(
            f"max_rows must be between 1 and {MAX_RESULT_ROWS}."
        )

    query = validate_query(query)

    connection = None
    timeout_timer = None

    try:
        connection = duckdb.connect(
            database=":memory:",
            config={
                "enable_external_access": "false",
                "memory_limit": MAX_MEMORY_LIMIT,
                "threads": "2"
            }
        )

        connection.register("dataset", df)

        # Interrupt the query if execution exceeds the time limit.
        timeout_timer = threading.Timer(
            QUERY_TIMEOUT_SECONDS,
            connection.interrupt
        )
        timeout_timer.daemon = True
        timeout_timer.start()

        start_time = time.perf_counter()

        result = connection.execute(query)

        columns = [
            column[0]
            for column in result.description
        ]

        rows = result.fetchmany(max_rows + 1)

        execution_time = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        truncated = len(rows) > max_rows
        rows = rows[:max_rows]

        converted_rows = []

        for row in rows:
            converted_row = []

            for value in row:
                if value is None:
                    converted_row.append(None)

                elif hasattr(value, "isoformat"):
                    converted_row.append(value.isoformat())

                elif isinstance(value, bytes):
                    converted_row.append(
                        value.decode("utf-8", errors="replace")
                    )

                elif isinstance(value, float):
                    if not pd.notna(value):
                        converted_row.append(None)
                    else:
                        converted_row.append(value)

                elif hasattr(value, "item"):
                    converted_row.append(value.item())

                else:
                    converted_row.append(value)

            converted_rows.append(converted_row)

        return {
            "status": "completed",
            "columns": columns,
            "rows": converted_rows,
            "returned_rows": len(converted_rows),
            "truncated": truncated,
            "execution_time_ms": execution_time
        }

    except ValueError:
        raise

    except Exception as error:
        error_message = str(error).lower()

        if (
            "interrupt" in error_message
            or "interrupted" in error_message
            or "timeout" in error_message
        ):
            raise ValueError(
                "SQL query exceeded the allowed execution time."
            ) from error

        raise ValueError(
            "SQL execution failed. Check your query and column names."
        ) from error

    finally:
        if timeout_timer is not None:
            timeout_timer.cancel()

        if connection is not None:
            connection.close()
