import pandas as pd


def profile_dataset(df: pd.DataFrame) -> dict:
    """
    Analyse a dataset and return its basic profile.
    """

    profile = {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "columns": list(df.columns),
        "missing_values": df.isnull().sum().to_dict(),
        "duplicate_rows": int(df.duplicated().sum()),
        "data_types": df.dtypes.astype(str).to_dict()
    }

    return profile



    # Create sample sales data
    data = {
        "Product": ["Laptop", "Mouse", "Keyboard", "Laptop"],
        "Sales": [15, 40, None, 15],
        "Price": [50000, 500, 1200, 50000]
    }

    # Convert the data into a Pandas DataFrame
    df = pd.DataFrame(data)

    # Run our data profiler
    result = profile_dataset(df)

    # Display the result
    print(result)

