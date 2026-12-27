
from pathlib import Path

import joblib


# Locate the project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Locate the tuned model
MODEL_PATH = (
    PROJECT_ROOT
    / "src"
    / "models"
    / "best_random_forest.joblib"
)


def load_model():
    """Load the tuned Random Forest pipeline."""

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model artifact not found: {MODEL_PATH}"
        )

    return joblib.load(MODEL_PATH)


def predict_price(model, property_data: dict) -> float:
    """Predict the house price in USD."""

    import pandas as pd

    input_data = pd.DataFrame([property_data])

    prediction = model.predict(input_data)

    return float(prediction[0])
