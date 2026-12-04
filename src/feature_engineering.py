import pandas as pd
import numpy as np

def create_date_features(df):
    """
    Generate date-based features from the date column.
    """

    df = df.copy()

    df["year"] = df["date"].dt.year
    df["month"] = df["date"].dt.month
    df["day"] = df["date"].dt.day
    df["day_of_week"] = df["date"].dt.day_of_week
    df["day_of_year"] = df["date"].dt.day_of_year
    df["week_of_year"] = df["date"].dt.isocalendar().week.astype("int16")

    df["is_weekend"] = df["date"].dt.day_of_week >= 5
    df["is_month_start"] = df["date"].dt.is_month_start
    df["is_month_end"] = df["date"].dt.is_month_end

    return df

def create_promotion_features(df):
    """
    Generate promotion-related features.
    """

    df = df.copy()

    df["has_promotion"] = (df["onpromotion"] > 0).astype("int8")

    return df

def create_oil_features(oil):
    """
    Generate daily oil-price features.

    Expected input:
        A DataFrame containing:
        - date
        - dcoilwtico
    """

    oil = oil.copy()

    oil = (
        oil.drop_duplicates(subset="date")
        .sort_values("date")
        .set_index("date")
    )

    # Restore missing calendar dates
    complete_dates = pd.date_range(
        start=oil.index.min(),
        end=oil.index.max(),
        freq="D"
    )

    oil = oil.reindex(complete_dates)
    oil.index.name = "date"

    # Fill missing oil prices
    oil["dcoilwtico"] = oil["dcoilwtico"].ffill().bfill()

    # Previous day's oil price
    oil["oil_lag_1"] = oil["dcoilwtico"].shift(1)

    # Daily oil-price change
    oil["oil_change_1d"] = (
        oil["dcoilwtico"] - oil["oil_lag_1"]
    )

    # Previous 7-day average
    oil["oil_rolling_mean_7"] = (
        oil["dcoilwtico"]
        .shift(1)
        .rolling(window=7, min_periods=7)
        .mean()
    )

    # Previous 30-day average
    oil["oil_rolling_mean_30"] = (
        oil["dcoilwtico"]
        .shift(1)
        .rolling(window=30, min_periods=30)
        .mean()
    )

    return oil.reset_index()

def _create_complete_sales_history(train, prediction_df=None):
    """
    Create a complete daily sales history for every
    actual store-family combination.
    """

    sales_daily = train[
        ["date", "store_nbr", "family", "sales"]
    ].copy()

    # Determine the complete date range
    start_date = sales_daily["date"].min()

    if prediction_df is not None:
        end_date = prediction_df["date"].max()
    else:
        end_date = sales_daily["date"].max()

    all_dates = pd.date_range(
        start=start_date,
        end=end_date,
        freq="D"
    )

    # Preserve all store-family combinations
    store_family = pd.concat(
        [
            train[["store_nbr", "family"]],
            prediction_df[["store_nbr", "family"]]
            if prediction_df is not None
            else pd.DataFrame(columns=["store_nbr", "family"])
        ],
        ignore_index=True
    ).drop_duplicates().reset_index(drop=True)

    # Build a complete date-store-family index
    complete_index = pd.MultiIndex.from_arrays(
        [
            np.repeat(all_dates, len(store_family)),
            np.tile(
                store_family["store_nbr"].to_numpy(),
                len(all_dates)
            ),
            np.tile(
                store_family["family"].to_numpy(),
                len(all_dates)
            )
        ],
        names=["date", "store_nbr", "family"]
    )

    sales_daily = (
        sales_daily
        .set_index(["date", "store_nbr", "family"])
        .reindex(complete_index)
        .reset_index()
    )

    return sales_daily.sort_values(
        ["store_nbr", "family", "date"]
    ).reset_index(drop=True)


def create_sales_history_features(train, prediction_df=None):
    """
    Generate sales lag and rolling features using
    historical sales only.
    """

    sales_daily = _create_complete_sales_history(
        train,
        prediction_df
    )

    grouped_sales = sales_daily.groupby(
        ["store_nbr", "family"]
    )["sales"]

    # Sales lag features
    lag_periods = [1, 7, 14, 28, 365]

    for lag in lag_periods:
        sales_daily[f"sales_lag_{lag}"] = (
            grouped_sales.shift(lag)
        )

    # Rolling mean features
    sales_daily["sales_rolling_mean_7"] = (
        grouped_sales.transform(
            lambda x: x.shift(1).rolling(
                window=7, min_periods=7
            ).mean()
        )
    )

    sales_daily["sales_rolling_mean_14"] = (
        grouped_sales.transform(
            lambda x: x.shift(1).rolling(
                window=14, min_periods=14
            ).mean()
        )
    )

    sales_daily["sales_rolling_mean_30"] = (
        grouped_sales.transform(
            lambda x: x.shift(1).rolling(
                window=30, min_periods=30
            ).mean()
        )
    )

    # Rolling standard deviation
    sales_daily["sales_rolling_std_7"] = (
        grouped_sales.transform(
            lambda x: x.shift(1).rolling(
                window=7, min_periods=7
            ).std()
        )
    )

    feature_columns = [
        "sales_lag_1",
        "sales_lag_7",
        "sales_lag_14",
        "sales_lag_28",
        "sales_lag_365",
        "sales_rolling_mean_7",
        "sales_rolling_mean_14",
        "sales_rolling_mean_30",
        "sales_rolling_std_7"
    ]

    return sales_daily[
        ["date", "store_nbr", "family"] + feature_columns
    ]

def _merge_features(df, features, keys, validation="one_to_one"):
    """
    Merge generated features while preserving row counts.
    """
    return df.merge(
        features,
        on=keys,
        how="left",
        validate=validation
    )

def build_features(train, test):
    """
    Build engineered features for training and test datasets.

    Returns:
        train_features, test_features
    """

    train = train.copy()
    test = test.copy()

    # 1. Date features
    train = create_date_features(train)
    test = create_date_features(test)

    # 2. Promotion features
    train = create_promotion_features(train)
    test = create_promotion_features(test)

    # 3. Oil-price features
    oil_data = pd.concat(
        [
            train[["date", "dcoilwtico"]],
            test[["date", "dcoilwtico"]]
        ],
        ignore_index=True
    )

    oil_features = create_oil_features(oil_data)

    oil_columns = [
        "date",
        "dcoilwtico",
        "oil_lag_1",
        "oil_change_1d",
        "oil_rolling_mean_7",
        "oil_rolling_mean_30"
    ]

    oil_features = oil_features[oil_columns]

    # Update original oil prices with the filled daily values
    oil_prices = oil_features.set_index("date")["dcoilwtico"]

    train["dcoilwtico"] = train["date"].map(oil_prices)
    test["dcoilwtico"] = test["date"].map(oil_prices)

    # Keep only engineered oil features for merging
    oil_features = oil_features.drop(columns=["dcoilwtico"])

    train = _merge_features(
        train,
        oil_features,
        ["date"],
        validation="many_to_one"
    )

    test = _merge_features(
        test,
        oil_features,
        ["date"],
        validation="many_to_one"
    )

    # 4. Sales lag and rolling features
    sales_history_features = create_sales_history_features(
        train,
        test
    )
    
    train = _merge_features(
        train,
        sales_history_features,
        ["date", "store_nbr", "family"]
    )

    test = _merge_features(
        test,
        sales_history_features,
        ["date", "store_nbr", "family"]
    )

    return train, test