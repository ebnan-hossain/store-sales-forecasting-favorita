
import pandas as pd


def split_time_series(
    df,
    target_column="sales",
    date_column="date",
    train_ratio=0.70,
    validation_ratio=0.15
):
    """
    Split a time-series dataset chronologically
    into training, validation, and historical test sets.

    All records belonging to the same date remain
    in the same split.
    """

    # 1. Validate input
    if target_column not in df.columns:
        raise ValueError(
            f"Target column '{target_column}' not found."
        )

    if date_column not in df.columns:
        raise ValueError(
            f"Date column '{date_column}' not found."
        )

    if not 0 < train_ratio < 1:
        raise ValueError("Invalid training ratio.")

    if not 0 < validation_ratio < 1:
        raise ValueError("Invalid validation ratio.")

    if train_ratio + validation_ratio >= 1:
        raise ValueError(
            "Training and validation ratios must sum to less than 1."
        )

    # 2. Work with a copy
    data = df.copy()

    data[date_column] = pd.to_datetime(
        data[date_column]
    )

    if data[date_column].isna().any():
        raise ValueError("Missing dates detected.")

    if data[target_column].isna().any():
        raise ValueError("Missing target values detected.")

    # 3. Sort unique dates chronologically
    unique_dates = (
        data[date_column]
        .drop_duplicates()
        .sort_values()
        .reset_index(drop=True)
    )

    total_dates = len(unique_dates)

    if total_dates < 3:
        raise ValueError(
            "At least three unique dates are required."
        )

    # 4. Calculate split boundaries
    train_end = int(total_dates * train_ratio)

    validation_end = train_end + int(
        total_dates * validation_ratio
    )

    train_dates = unique_dates.iloc[:train_end]
    validation_dates = unique_dates.iloc[
        train_end:validation_end
    ]
    test_dates = unique_dates.iloc[validation_end:]

    # 5. Assign rows using their dates
    train_data = data[
        data[date_column].isin(train_dates)
    ].copy()

    validation_data = data[
        data[date_column].isin(validation_dates)
    ].copy()

    test_data = data[
        data[date_column].isin(test_dates)
    ].copy()

    # 6. Separate features and target
    excluded_columns = [
        target_column,
        date_column,
        "id"
    ]

    feature_columns = [
        column for column in data.columns
        if column not in excluded_columns
    ]

    X_train = train_data[feature_columns]
    y_train = train_data[target_column]

    X_validation = validation_data[feature_columns]
    y_validation = validation_data[target_column]

    X_test = test_data[feature_columns]
    y_test = test_data[target_column]

    # 7. Store split information
    split_dates = {
        "train": (
            train_dates.min(),
            train_dates.max()
        ),
        "validation": (
            validation_dates.min(),
            validation_dates.max()
        ),
        "test": (
            test_dates.min(),
            test_dates.max()
        )
    }

    return (
        X_train,
        y_train,
        X_validation,
        y_validation,
        X_test,
        y_test,
        split_dates
    )
