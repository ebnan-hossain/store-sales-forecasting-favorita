
from pathlib import Path

import pandas as pd


# The exact 37 features required by the trained model.
MODEL_FEATURES = [
    'store_nbr',
    'family',
    'onpromotion',
    'city',
    'state',
    'type',
    'cluster',
    'dcoilwtico',
    'holiday_count',
    'national_holiday',
    'regional_holiday',
    'local_holiday',
    'has_transferred_holiday',
    'holiday_types',
    'year',
    'month',
    'day',
    'day_of_week',
    'day_of_year',
    'week_of_year',
    'is_weekend',
    'is_month_start',
    'is_month_end',
    'has_promotion',
    'oil_lag_1',
    'oil_change_1d',
    'oil_rolling_mean_7',
    'oil_rolling_mean_30',
    'sales_lag_1',
    'sales_lag_7',
    'sales_lag_14',
    'sales_lag_28',
    'sales_lag_365',
    'sales_rolling_mean_7',
    'sales_rolling_mean_14',
    'sales_rolling_mean_30',
    'sales_rolling_std_7'
]


def load_feature_data():
    """
    Load the precomputed test feature dataset.
    """

    project_root = Path(__file__).resolve().parent.parent

    data_path = project_root / 'data' / 'processed' / 'test_features.parquet'

    if not data_path.exists():
        raise FileNotFoundError(
            f"Feature dataset not found: {data_path}"
        )

    df = pd.read_parquet(data_path)

    required_columns = ['id', 'date'] + MODEL_FEATURES

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    df['date'] = pd.to_datetime(df['date']).dt.normalize()

    if df.duplicated(
        subset=['date', 'store_nbr', 'family']
    ).any():
        raise ValueError(
            "Duplicate date-store-family combinations found."
        )

    return df


def get_input_options(df):
    """
    Get valid dashboard input options from the feature dataset.
    """

    return {
        'stores': sorted(df['store_nbr'].unique().tolist()),
        'families': sorted(df['family'].unique().tolist()),
        'dates': sorted(
            df['date'].dt.strftime('%Y-%m-%d').unique().tolist()
        ),
        'promotion_min': int(df['onpromotion'].min()),
        'promotion_max': int(df['onpromotion'].max())
    }


def build_features(df, store_nbr, family, forecast_date, onpromotion):
    """
    Build the 37 model features for one prediction request.
    """

    forecast_date = pd.to_datetime(forecast_date)

    if isinstance(onpromotion, bool) or not isinstance(
        onpromotion, (int, float)
    ) or not float(onpromotion).is_integer():
        raise ValueError(
        "Promotion quantity must be a whole number."
    )

    onpromotion = int(onpromotion)

    if not 0 <= onpromotion <= 646:
     raise ValueError(
        "Promotion quantity must be between 0 and 646."
    )

    matching_row = df[
        (df['store_nbr'] == store_nbr) &
        (df['family'] == family) &
        (df['date'] == forecast_date)
    ]

    if matching_row.empty:
        raise ValueError(
            "No matching feature record exists for the selected inputs."
        )

    if len(matching_row) > 1:
        raise ValueError(
            "Multiple matching feature records were found."
        )

    if len(MODEL_FEATURES) != 37:
        raise ValueError(
            f"Expected 37 model features, got {len(MODEL_FEATURES)}"
        )

    # Copy the matching historical feature record.
    features = matching_row[MODEL_FEATURES].copy()

    # Apply the user's promotion quantity.
    features.loc[:, 'onpromotion'] = onpromotion

    # Recalculate the promotion indicator.
    features.loc[:, 'has_promotion'] = int(onpromotion > 0)

    return features
