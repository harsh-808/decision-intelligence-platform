
import re
import time

import duckdb
import pandas as pd


MAX_RESULT_ROWS = 1000


def execute_sql_query(
    df: pd.DataFrame,
    query: str,
    max_rows: int = MAX_RESULT_ROWS
) -> dict:
    """
    Execute a read-only SQL query on an uploaded Pandas DataFrame.
    The DataFrame is available as a temporary table named 'dataset'.
    """

    if not isinstance(df, pd.DataFrame):
        raise ValueError("Invalid dataset. Expected a Pandas DataFrame.")

    if df.empty or len(df.columns) == 0:
        raise ValueError("Cannot query an empty dataset.")

    if not isinstance(query, str) or not query.strip():
        raise ValueError("SQL query cannot be empty.")

    query = query.strip()

    # Allow one optional trailing semicolon.
    query = query.rstrip(";").strip()

    # Reject remaining semicolons (multiple SQL statements).
    if ";" in query:
        raise ValueError("Multiple SQL statements are not allowed.")

    # Only allow SELECT and WITH queries.
    if not re.match(r"^(SELECT|WITH)\b", query, re.IGNORECASE):
        raise ValueError("Only SELECT and WITH queries are allowed.")

    # Block potentially unsafe SQL operations.
    blocked_keywords = [
        "INSERT", "UPDATE", "DELETE", "CREATE", "DROP",
        "ALTER", "TRUNCATE", "ATTACH", "DETACH", "COPY",
        "EXPORT", "IMPORT", "INSTALL", "LOAD", "PRAGMA",
        "CALL", "SET", "RESET", "VACUUM"
    ]

    for keyword in blocked_keywords:
        pattern = rf"\b{keyword}\b"

        if re.search(pattern, query, re.IGNORECASE):
            raise ValueError(
                f"The SQL operation '{keyword}' is not allowed."
            )

    if not isinstance(max_rows, int) or not 1 <= max_rows <= MAX_RESULT_ROWS:
        raise ValueError(
            f"max_rows must be between 1 and {MAX_RESULT_ROWS}."
        )

    connection = None

    try:
        # Create an isolated in-memory DuckDB connection.
        connection = duckdb.connect(
            database=":memory:",
            config={"enable_external_access": "false"}
        )

        # Register the uploaded DataFrame as a temporary SQL table.
        connection.register("dataset", df)

        start_time = time.perf_counter()

        # Execute the SQL query.
        result = connection.execute(query)

        columns = [column[0] for column in result.description]

        # Fetch one extra row to determine whether results were truncated.
        rows = result.fetchmany(max_rows + 1)

        execution_time = round(
            (time.perf_counter() - start_time) * 1000,
            2
        )

        truncated = len(rows) > max_rows
        rows = rows[:max_rows]

        # Convert database values into JSON-friendly values.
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
        raise ValueError(
            f"SQL execution failed: {str(error)}"
        ) from error

    finally:
        if connection is not None:
            connection.close()
