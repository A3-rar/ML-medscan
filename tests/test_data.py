import json
from pathlib import Path

import pytest
from utils.data import load_datasets


BASE_DIR = Path(__file__).resolve().parents[1]


def test_datasets_load_and_match():
    combined = load_datasets(BASE_DIR)

    assert not combined.empty
    assert combined["label_dis"].nunique() > 0
    assert set(combined.iloc[:, 1:].to_numpy().ravel()) <= {0, 1}


def test_configured_dataset_pairs_can_be_added_and_removed(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "first.csv").write_text(
        "label_dis,symptom_a,symptom_b\nDisease A,1,0\n",
        encoding="utf-8",
    )
    (data_dir / "second.csv").write_text(
        "label_dis,symptom_a,symptom_b\nDisease B,0,1\n",
        encoding="utf-8",
    )

    all_datasets = {
        "datasets": [
            {
                "name": "First source",
                "file": "data/first.csv",
            },
            {
                "name": "Second source",
                "file": "data/second.csv",
            },
        ]
    }
    combined = load_datasets(tmp_path, json.dumps(all_datasets))
    assert set(combined["label_dis"]) == {"Disease A", "Disease B"}

    all_datasets["datasets"].pop()
    combined = load_datasets(tmp_path, json.dumps(all_datasets))
    assert set(combined["label_dis"]) == {"Disease A"}


def test_empty_dataset_configuration_is_rejected(tmp_path):
    with pytest.raises(ValueError, match="at least one dataset"):
        load_datasets(tmp_path, '{"datasets": []}')


def test_dataset_requires_label_column_first(tmp_path):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "symptoms.csv").write_text(
        "symptom_a,label_dis\n1,Disease A\n",
        encoding="utf-8",
    )
    config = {
        "datasets": [
            {
                "name": "Misordered source",
                "file": "data/symptoms.csv",
            }
        ]
    }

    with pytest.raises(ValueError, match="first column"):
        load_datasets(tmp_path, json.dumps(config))


def test_dataset_paths_cannot_escape_project_directory(tmp_path):
    config = {
        "datasets": [
            {
                "name": "Outside source",
                "file": "../outside.csv",
            }
        ]
    }

    with pytest.raises(ValueError, match="stay in the project"):
        load_datasets(tmp_path, json.dumps(config))
