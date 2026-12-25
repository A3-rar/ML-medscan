from pathlib import Path

import pandas as pd

from utils.data import load_datasets
from utils.model import predict_diseases, train_decision_tree


BASE_DIR = Path(__file__).resolve().parents[1]


def test_prediction_returns_ranked_results():
    combined = load_datasets(BASE_DIR)
    features = combined.iloc[:, 1:]
    labels = combined.iloc[:, :1]
    model = train_decision_tree(features, labels)
    symptom = features.columns[0]

    results = predict_diseases([symptom], model, combined)

    assert 0 < len(results) <= 10
    assert all("disease" in result for result in results)
    assert all(0 <= result["match_score"] <= 100 for result in results)
    assert all(
        results[index]["match_score"] >= results[index + 1]["match_score"]
        for index in range(len(results) - 1)
    )


def test_predictions_build_profiles_from_all_combined_rows():
    combined = pd.DataFrame(
        [
            {"label_dis": "Disease A", "fever": 1, "cough": 0},
            {"label_dis": "Disease A", "fever": 0, "cough": 1},
            {"label_dis": "Disease B", "fever": 1, "cough": 0},
        ]
    )
    model = train_decision_tree(combined.iloc[:, 1:], combined.iloc[:, :1])

    results = predict_diseases(["fever", "cough"], model, combined)

    assert results[0]["disease"] == "Disease A"
    assert results[0]["match_score"] == 100
    assert results[0]["matched_symptoms"] == ["cough", "fever"]
    assert results[0]["missing_symptoms"] == []
