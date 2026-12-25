import json
from pathlib import Path

import numpy as np
import pandas as pd


LABEL_COLUMN = "label_dis"
CONFIG_FILE = "datasets.json"


def load_datasets(
    base_dir: Path,
    config_json: str | None = None,
) -> pd.DataFrame:
    base_dir = base_dir.resolve()
    config_path = base_dir / CONFIG_FILE

    if config_json is None:
        if not config_path.is_file():
            raise FileNotFoundError(f"Missing dataset configuration: {CONFIG_FILE}")
        config_json = config_path.read_text(encoding="utf-8")

    try:
        config = json.loads(config_json)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Dataset configuration is invalid JSON: {error.msg} "
            f"(line {error.lineno})"
        ) from error

    if not isinstance(config, dict) or not isinstance(config.get("datasets"), list):
        raise ValueError("Dataset configuration must contain a 'datasets' array.")
    if not config["datasets"]:
        raise ValueError("Dataset configuration must list at least one dataset.")

    combined_frames: list[pd.DataFrame] = []
    expected_columns: pd.Index | None = None

    for index, entry in enumerate(config["datasets"], start=1):
        if not isinstance(entry, dict):
            raise ValueError(f"Dataset entry {index} must be an object.")

        name = entry.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Dataset entry {index} must have a non-empty name.")
        name = name.strip()

        dataset_path = _resolve_dataset_path(base_dir, entry.get("file"), name)
        dataset_df = pd.read_csv(dataset_path).dropna()
        dataset_df = _validate_dataset(name, dataset_df)

        if expected_columns is not None and not expected_columns.equals(
            dataset_df.columns
        ):
            raise ValueError(
                f"Dataset '{name}' does not use the same symptom columns as "
                "the other configured datasets."
            )
        expected_columns = dataset_df.columns
        combined_frames.append(dataset_df)

    combined_df = pd.concat(combined_frames, ignore_index=True)
    combined_df = combined_df.drop_duplicates().reset_index(drop=True)
    return combined_df


def _resolve_dataset_path(
    base_dir: Path,
    file_name: object,
    dataset_name: str,
) -> Path:
    if not isinstance(file_name, str) or not file_name.strip():
        raise ValueError(
            f"Dataset '{dataset_name}' must specify a non-empty file path."
        )

    relative_path = Path(file_name)
    if relative_path.is_absolute():
        raise ValueError(f"Dataset '{dataset_name}' file paths must be relative.")

    resolved_path = (base_dir / relative_path).resolve()
    if not resolved_path.is_relative_to(base_dir):
        raise ValueError(f"Dataset '{dataset_name}' file paths must stay in the project.")
    if not resolved_path.is_file():
        raise FileNotFoundError(
            f"Dataset '{dataset_name}' file was not found: {file_name}"
        )
    return resolved_path


def _validate_dataset(
    name: str,
    dataset_df: pd.DataFrame,
) -> pd.DataFrame:
    if LABEL_COLUMN not in dataset_df:
        raise ValueError(f"Dataset '{name}' must contain a 'label_dis' column.")
    if dataset_df.columns[0] != LABEL_COLUMN:
        raise ValueError(f"Dataset '{name}' must put 'label_dis' in the first column.")
    if dataset_df.shape[1] < 2:
        raise ValueError(f"Dataset '{name}' must contain at least one symptom column.")
    if dataset_df.empty:
        raise ValueError(f"Dataset '{name}' must contain at least one complete record.")

    dataset_df = dataset_df.loc[:, ~dataset_df.columns.duplicated()]
    dataset_df = dataset_df.drop_duplicates().reset_index(drop=True)
    symptom_values = dataset_df.iloc[:, 1:].to_numpy()
    if symptom_values.size and set(np.unique(symptom_values)) - {0, 1}:
        raise ValueError(
            f"Dataset '{name}' must contain binary 0/1 symptom values."
        )

    return dataset_df
