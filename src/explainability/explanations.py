
import numpy as np
import pandas as pd
import shap


def explain_prediction(model, property_data: dict) -> dict:
    """
    Explain an individual Random Forest prediction using SHAP.

    Groups transformed features back into their original
    input features and returns the strongest contributors.
    """

    # 1. Convert input into a DataFrame
    input_data = pd.DataFrame([property_data])

    # 2. Access fitted pipeline components
    preprocessor = model.named_steps["preprocessor"]
    regressor = model.named_steps["model"]

    # 3. Apply the fitted preprocessing
    transformed_data = preprocessor.transform(input_data)

    if hasattr(transformed_data, "toarray"):
        transformed_data = transformed_data.toarray()

    # 4. Get transformed feature names
    feature_names = preprocessor.get_feature_names_out()

    # 5. Calculate SHAP values
    explainer = shap.TreeExplainer(regressor)
    shap_values = explainer.shap_values(transformed_data)

    baseline = float(
        np.asarray(explainer.expected_value).squeeze()
    )

    contributions = np.asarray(shap_values)[0]

    # 6. Group transformed columns by original feature
    grouped_contributions = {}

    for feature, contribution in zip(
        feature_names, contributions
    ):
        original_feature = str(feature)

        # Remove numerical transformer prefix
        if original_feature.startswith("numerical__"):
            original_feature = original_feature.replace(
                "numerical__", "", 1
            )

        # Remove categorical transformer prefix
        elif original_feature.startswith("categorical__"):
            original_feature = original_feature.replace(
                "categorical__", "", 1
            )

            # Group all ZIP-code dummy variables
            if original_feature.startswith("zipcode_"):
                original_feature = "zipcode"

        grouped_contributions[original_feature] = (
            grouped_contributions.get(original_feature, 0.0)
            + float(contribution)
        )

    # 7. Build grouped contribution list
    feature_contributions = [
        {
            "feature": feature,
            "contribution_usd": round(value, 2)
        }
        for feature, value in grouped_contributions.items()
    ]

    # 8. Separate positive and negative contributions
    positive_contributions = [
        item for item in feature_contributions
        if item["contribution_usd"] > 0
    ]

    negative_contributions = [
        item for item in feature_contributions
        if item["contribution_usd"] < 0
    ]

    positive_contributions.sort(
        key=lambda item: item["contribution_usd"],
        reverse=True
    )

    negative_contributions.sort(
        key=lambda item: item["contribution_usd"]
    )

    # 9. Generate prediction using the complete pipeline
    prediction = float(model.predict(input_data)[0])

    # 10. Return explanation
    return {
        "predicted_price_usd": round(prediction, 2),
        "baseline_usd": round(baseline, 2),
        "top_positive_contributors": positive_contributions[:5],
        "top_negative_contributors": negative_contributions[:5]
    }
