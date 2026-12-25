from pathlib import Path

import streamlit as st

from components.ui import (
    configure_page,
    display_results,
    render_hero,
    symptom_selector,
)
from utils.data import LABEL_COLUMN, load_datasets
from utils.model import predict_diseases, train_decision_tree


BASE_DIR = Path(__file__).resolve().parent


@st.cache_data
def load_data(config_json: str):
    return load_datasets(BASE_DIR, config_json)


@st.cache_resource
def train_model(feature_frame, labels):
    return train_decision_tree(feature_frame, labels)


configure_page()
render_hero()

try:
    dataset_config = (BASE_DIR / "datasets.json").read_text(encoding="utf-8")
    combined_df = load_data(dataset_config)
    features = combined_df.iloc[:, 1:]
    labels = combined_df.iloc[:, :1]
    model = train_model(features, labels)
except Exception as error:
    st.error(f"Unable to initialize the app: {error}")
    st.stop()

metric_columns = st.columns(3)
metric_columns[0].metric("Conditions", combined_df[LABEL_COLUMN].nunique())
metric_columns[1].metric("Symptoms", features.shape[1])
metric_columns[2].metric("Training examples", len(combined_df))

input_column, project_column = st.columns([1.6, 1])
with input_column:
    st.subheader("Start with what you notice")
    selected_symptoms = symptom_selector(list(features.columns))
    analyze = st.button(
        "Find possible matches",
        type="primary",
        width="stretch",
    )

with project_column:
    st.subheader("About this demo")
    st.write(
        "MedScan compares your selections with symptom profiles in the "
        "included dataset, then shows the closest matches."
    )

if analyze:
    if not selected_symptoms:
        st.warning("Please select at least one symptom.")
    else:
        with st.spinner("Analyzing symptom patterns..."):
            results = predict_diseases(
                selected_symptoms,
                model,
                combined_df,
            )
        display_results(results)

with st.expander("How to read the results"):
    st.write(
        "A higher match score means more symptom overlap with a dataset profile. "
        "It is not a diagnosis or a probability that you have that condition. "
        "The dataset and model have not been clinically validated."
    )
