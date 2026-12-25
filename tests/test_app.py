from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import medscan_app


DATASET_CONFIG = (
    Path(__file__).resolve().parents[1] / "datasets.json"
).read_text(encoding="utf-8")


def test_data_loading():
    combined = medscan_app.load_data(DATASET_CONFIG)

    assert not combined.empty
    assert combined[medscan_app.LABEL_COLUMN].nunique() > 0
    assert set(combined.iloc[:, 1:].to_numpy().ravel()) <= {0, 1}


def test_training_and_prediction():
    combined = medscan_app.load_data(DATASET_CONFIG)
    features = combined.iloc[:, 1:]
    model = medscan_app.train_model(features, combined.iloc[:, :1])

    symptom = features.columns[0]
    results = medscan_app.predict_diseases([symptom], model, combined)

    assert 0 < len(results) <= 10
    assert all(0 <= result["match_score"] <= 100 for result in results)
    assert all(result["disease"] for result in results)


def test_unknown_symptom_is_rejected():
    combined = medscan_app.load_data(DATASET_CONFIG)
    features = combined.iloc[:, 1:]
    model = medscan_app.train_model(features, combined.iloc[:, :1])

    with pytest.raises(ValueError, match="not in the dataset"):
        medscan_app.predict_diseases(["not_a_real_symptom"], model, combined)


def test_app_initial_state_and_no_selection():
    app_path = Path(__file__).resolve().parents[1] / "medscan_app.py"
    at = AppTest.from_file(app_path, default_timeout=20).run()

    assert not at.exception
    assert len(at.metric) == 3
    assert len(at.multiselect) == 1

    at.button[0].click().run()

    assert not at.exception
    assert at.warning[0].value == "Please select at least one symptom."


def test_app_with_symptom_selection():
    app_path = Path(__file__).resolve().parents[1] / "medscan_app.py"
    at = AppTest.from_file(app_path, default_timeout=20).run()
    symptom = at.multiselect[0].options[0]

    at.multiselect[0].select(symptom).run()
    at.button[0].click().run()

    assert not at.exception
    assert len(at.expander) >= 1
