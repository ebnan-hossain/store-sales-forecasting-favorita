
from pathlib import Path
import pandas as pd


#approach: Define project directories

PROJECT_DIR = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT_DIR / "data" / "raw"
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

PROCESSED_DIR.mkdir(parents=True, exist_ok=True)


#approach: Load raw datasets

train = pd.read_csv(RAW_DIR / "train.csv")
test = pd.read_csv(RAW_DIR / "test.csv")
stores = pd.read_csv(RAW_DIR / "stores.csv")
oil = pd.read_csv(RAW_DIR / "oil.csv")
holidays = pd.read_csv(RAW_DIR / "holidays_events.csv")


#approach: Convert date columns to datetime

for dataframe in [train, test, oil, holidays]:
    dataframe["date"] = pd.to_datetime(dataframe["date"])


#approach: Validate supporting dataset keys

if stores["store_nbr"].duplicated().any():
    raise ValueError("Duplicate store_nbr values found in stores.csv")

if oil["date"].duplicated().any():
    raise ValueError("Duplicate dates found in oil.csv")


#approach: Prepare daily oil dataset

oil_daily = (
    oil.sort_values("date")
    .set_index("date")
    .reindex(
        pd.date_range(
            start=oil["date"].min(),
            end=oil["date"].max(),
            freq="D"
        )
    )
)

oil_daily = oil_daily.rename_axis("date").reset_index()

# Forward fill using previous available observations only
oil_daily["dcoilwtico"] = oil_daily["dcoilwtico"].ffill()


#approach: Aggregate holiday records by date

holiday_aggregated = holidays.groupby("date").agg(
    holiday_count=("type", "count"),
    national_holiday=(
        "locale",
        lambda x: (x == "National").any()
    ),
    regional_holiday=(
        "locale",
        lambda x: (x == "Regional").any()
    ),
    local_holiday=(
        "locale",
        lambda x: (x == "Local").any()
    ),
    has_transferred_holiday=(
        "transferred",
        "any"
    ),
    holiday_types=(
        "type",
        lambda x: ", ".join(sorted(x.unique()))
    )
).reset_index()


#approach: Merge store information

train_merged = train.merge(
    stores,
    on="store_nbr",
    how="left",
    validate="many_to_one"
)

test_merged = test.merge(
    stores,
    on="store_nbr",
    how="left",
    validate="many_to_one"
)


#approach: Merge daily oil information

train_merged = train_merged.merge(
    oil_daily,
    on="date",
    how="left",
    validate="many_to_one"
)

test_merged = test_merged.merge(
    oil_daily,
    on="date",
    how="left",
    validate="many_to_one"
)


#approach: Merge aggregated holiday information

train_merged = train_merged.merge(
    holiday_aggregated,
    on="date",
    how="left",
    validate="many_to_one"
)

test_merged = test_merged.merge(
    holiday_aggregated,
    on="date",
    how="left",
    validate="many_to_one"
)


#approach: Handle missing holiday values

holiday_boolean_columns = [
    "national_holiday",
    "regional_holiday",
    "local_holiday",
    "has_transferred_holiday"
]

for dataframe in [train_merged, test_merged]:

    dataframe["holiday_count"] = (
        dataframe["holiday_count"]
        .fillna(0)
        .astype("int64")
    )

    for column in holiday_boolean_columns:
        dataframe[column] = (
            dataframe[column]
            .fillna(False)
            .astype(bool)
        )

    dataframe["holiday_types"] = (
        dataframe["holiday_types"]
        .fillna("No recorded holiday")
    )


#approach: Create model-preparation datasets

# Transactions are intentionally excluded:
# - They are unavailable throughout the test period.
# - Same-day transaction values may cause data leakage.

train_processed = train_merged.copy()
test_processed = test_merged.copy()


#approach: Validate dataset structure

expected_train_rows = len(train)
expected_test_rows = len(test)

if len(train_processed) != expected_train_rows:
    raise ValueError("Training row count changed during preprocessing")

if len(test_processed) != expected_test_rows:
    raise ValueError("Test row count changed during preprocessing")

key_columns = ["date", "store_nbr", "family"]

if train_processed.duplicated(subset=key_columns).any():
    raise ValueError("Duplicate training keys found")

if test_processed.duplicated(subset=key_columns).any():
    raise ValueError("Duplicate test keys found")

if train_processed.isnull().all(axis=1).any():
    raise ValueError("Entirely missing training rows found")

if test_processed.isnull().all(axis=1).any():
    raise ValueError("Entirely missing test rows found")


#approach: Validate target and feature columns

if "sales" not in train_processed.columns:
    raise ValueError("Training target sales is missing")

if "sales" in test_processed.columns:
    raise ValueError("Unexpected sales column in test dataset")

if train_processed.drop(columns=["sales"]).columns.tolist() != (
    test_processed.columns.tolist()
):
    raise ValueError("Training and test feature columns do not match")


#approach: Save processed datasets

train_processed.to_parquet(
    PROCESSED_DIR / "train_cleaned.parquet",
    index=False
)

test_processed.to_parquet(
    PROCESSED_DIR / "test_cleaned.parquet",
    index=False
)


#approach: Report preprocessing results

print("PREPROCESSING COMPLETED SUCCESSFULLY")

print("\nTraining shape:", train_processed.shape)
print("Test shape:", test_processed.shape)

print("\nMissing oil prices:")
print("Training:", train_processed["dcoilwtico"].isnull().sum())
print("Test:", test_processed["dcoilwtico"].isnull().sum())

print("\nMissing holiday values:")
holiday_columns = [
    "holiday_count",
    "national_holiday",
    "regional_holiday",
    "local_holiday",
    "has_transferred_holiday",
    "holiday_types"
]

print(
    "Training:",
    train_processed[holiday_columns].isnull().sum().sum()
)

print(
    "Test:",
    test_processed[holiday_columns].isnull().sum().sum()
)

print("\nSaved files:")
print(PROCESSED_DIR / "train_cleaned.parquet")
print(PROCESSED_DIR / "test_cleaned.parquet")
