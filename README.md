# Store Sales Forecasting — Favorita

## Table of Contents

- [Project Overview](#project-overview)
- [Key Features](#key-features)
- [How the Application Works](#how-the-application-works)
- [Data and Model Artifacts](#data-and-model-artifacts)
- [Important Notes and Limitations](#important-notes-and-limitations)

---

## Project Overview

This project focuses on forecasting store sales using the **Corporación Favorita Store Sales - Time Series Forecasting** dataset from Kaggle.

The dataset contains daily sales information for different product families across multiple Favorita stores. It also includes related information such as promotions, store characteristics, holidays, and oil prices.

The main goal of this project is to predict the expected sales quantity of a selected product family at a particular store and date. A trained XGBoost model is used to generate predictions based on historical sales patterns and other relevant features.

Along with the machine learning model, we developed a Flask-based web application where users can select a store, product family, forecast date, and promotion quantity. The application then displays the predicted sales and provides several charts to explore the results.

## Key Features

The application includes the following features:

- **Sales Prediction:** Generate predicted sales by selecting a store, product family, forecast date, and promotion quantity.

- **Prediction History:** View previous predictions along with their input details. Users can also delete individual records or clear the entire history.

- **Product Family Comparison:** Compare the average predicted sales of different product families based on the predictions saved in the history.

- **Store-wise Sales Comparison:** Compare predicted sales across different stores for the selected product family and date.

- **Promotion Analysis for All Families:** Compare the predicted sales of different product families with no promotion and with the selected promotion quantity.

- **Promotion Analysis for an Individual Family:** Explore how predicted sales change with different promotion quantities for a selected product family.

- **Dark Mode:** Switch between light and dark themes while using the dashboard.

## How the Application Works

The application uses a previously trained XGBoost pipeline and a prepared feature dataset to generate sales predictions.

The process is as follows:

1. **Load the Model and Data:** When the Flask application starts, it loads the saved XGBoost pipeline and the prepared test feature dataset.

2. **Select Input Values:** The user selects a store, product family, forecast date, and promotion quantity from the dashboard.

3. **Prepare Model Features:** The application finds the matching record in the prepared dataset using the selected store, product family, and date. It then prepares the 37 features required by the model and updates the promotion-related values according to the user's input.

4. **Generate Prediction:** The prepared features are passed to the trained XGBoost pipeline, which generates a sales prediction. The predicted value is converted back to the original sales scale before being displayed.

5. **Display Results:** The predicted sales appear on the dashboard. The application also updates the charts to show prediction history, product family comparisons, store comparisons, and promotion analysis.

Prediction history is stored in the browser's local storage, so previously generated predictions can be viewed again in the same browser.

## Data and Model Artifacts

This project is based on the Kaggle **[Store Sales - Time Series Forecasting](https://www.kaggle.com/competitions/store-sales-time-series-forecasting)** dataset by Corporación Favorita.

The repository includes the following prepared data and model files used by the web application.

### Prepared Test Features

**File:** `data/processed/test_features.parquet`

This file contains the prepared input features used by the application to generate predictions.

- Total records: 28,512
- Total columns: 39
- Includes the record ID, forecast date, and 37 model features.
- Contains information related to stores, product families, promotions, holidays, oil prices, and historical sales patterns.

### Trained Model

**File:** `models/phase_10/final_xgboost_pipeline.pkl`

This is the saved XGBoost pipeline used to generate sales predictions.

- The model uses 37 input features.
- It was trained using a log-transformed sales target.
- The saved pipeline is loaded by the Flask application when it starts.

The raw CSV files and most intermediate training datasets are not included in the Git repository. The repository keeps the prepared test features and final model required for the web application.

## Important Notes and Limitations

- **Historical Forecast Period:** The dashboard currently supports forecast dates from August 16 to August 31, 2017. These dates come from the prepared test feature dataset.

- **Promotion Quantity:** The promotion quantity must be a whole number between 0 and 646.

- **No Actual Sales in the Test Features:** The prepared test feature dataset does not contain actual sales values for the forecast period. Therefore, the application generates predictions without displaying or comparing them against actual sales for those dates.

- **Precomputed Features:** The application uses an existing prepared feature dataset. It does not collect new sales information or automatically update its features with current data.

- **Prediction Results:** The displayed sales values are model-generated estimates, not actual recorded sales. Predictions may contain decimal values and should be interpreted as estimates.

- **Saved Model:** The application uses the previously trained XGBoost pipeline. Generating a prediction through the dashboard does not train the model again.
