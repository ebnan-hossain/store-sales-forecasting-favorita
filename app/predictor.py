
import numpy as np

from app.feature_builder import build_features


def make_prediction(
    model,
    feature_data,
    store_nbr,
    family,
    forecast_date,
    onpromotion
):
    """
    Generate a sales prediction using the trained model.
    """

    # Build the 37 model features.
    features = build_features(
        feature_data,
        store_nbr,
        family,
        forecast_date,
        onpromotion
    )

    # Generate prediction in log1p scale.
    prediction_log = model.predict(features)

    # Convert prediction back to the original sales scale.
    prediction = np.maximum(
        0,
        np.expm1(prediction_log)
    )

    return float(prediction[0])
