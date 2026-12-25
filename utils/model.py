import pandas as pd
from sklearn.tree import DecisionTreeClassifier


LABEL_COLUMN = "label_dis"


def train_decision_tree(features: pd.DataFrame, labels: pd.DataFrame):
    model = DecisionTreeClassifier(random_state=42, class_weight="balanced")
    model.fit(features, labels[LABEL_COLUMN])
    return model


def predict_diseases(
    user_symptoms,
    model,
    combined_df: pd.DataFrame,
) -> list[dict]:
    symptom_columns = list(combined_df.columns[1:])
    selected_set = set(user_symptoms)
    unknown_symptoms = selected_set - set(symptom_columns)
    if unknown_symptoms:
        raise ValueError("One or more selected symptoms are not in the dataset.")

    sample = pd.DataFrame(
        [[1 if symptom in selected_set else 0 for symptom in symptom_columns]],
        columns=symptom_columns,
    )

    results = []
    profiles = combined_df.groupby(LABEL_COLUMN, sort=False)[symptom_columns].max()
    model_probabilities = dict(zip(model.classes_, model.predict_proba(sample)[0]))

    for disease in model.classes_:
        presence = profiles.loc[disease]
        disease_symptoms = set(presence[presence > 0].index)
        matched = selected_set & disease_symptoms

        user_count = len(selected_set)
        disease_count = len(disease_symptoms)
        dice_score = (
            (2 * len(matched) / (user_count + disease_count))
            if user_count and disease_count
            else 0.0
        )

        results.append(
            {
                "disease": disease,
                "match_score": round(dice_score * 100, 2),
                "matched_symptoms": sorted(matched),
                "missing_symptoms": sorted(disease_symptoms - matched),
                "_model_score": float(model_probabilities[disease]),
            }
        )

    ranked = sorted(
        results,
        key=lambda item: (item["match_score"], item["_model_score"]),
        reverse=True,
    )
    for item in ranked:
        item.pop("_model_score")
    return ranked[:10]
