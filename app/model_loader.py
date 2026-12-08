from pathlib import Path

import joblib


def load_model():
    """
    Load the previously trained XGBoost pipeline.
    """

    project_root = Path(__file__).resolve().parent.parent

    model_path = project_root / 'models' / 'phase_10' / 'final_xgboost_pipeline.pkl'

    if not model_path.exists():
        raise FileNotFoundError(
            f"Trained model not found: {model_path}"
        )

    pipeline = joblib.load(model_path)

    if pipeline.n_features_in_ != 37:
        raise ValueError(
            f"Expected 37 model features, got {pipeline.n_features_in_}"
        )

    if not hasattr(pipeline, 'feature_names_in_'):
        raise ValueError(
            "The loaded model does not contain feature names."
        )

    return pipeline