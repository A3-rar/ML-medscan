import streamlit as st


HERO_HTML = """
<div class="project-hero">
    <div class="project-kicker">portfolio project · Machine learning</div>
    <h1>MedScan</h1>
    <p>A small symptom-matching demo built with Python, scikit-learn and Streamlit. Composed with docker containers.</p>
</div>
"""

PAGE_STYLES = """
<style>
.block-container {max-width: 1180px; padding-top: 2rem; padding-bottom: 3rem;}
.project-hero {
    padding: 2rem 2.2rem;
    margin-bottom: 1.2rem;
    border: 1px solid color-mix(in srgb, CanvasText 15%, Canvas);
    border-radius: 18px;
    color: CanvasText;
    background: linear-gradient(
        120deg,
        color-mix(in srgb, Canvas 90%, #bfdbfe 10%) 0%,
        Canvas 55%,
        color-mix(in srgb, Canvas 90%, #a7f3d0 10%) 100%
    );
}
.project-kicker {
    color: color-mix(in srgb, CanvasText 50%, #287a72 50%);
    font-size: .78rem;
    font-weight: 700;
    letter-spacing: .12rem;
    text-transform: uppercase;
}
.project-hero h1 {margin: .4rem 0 .25rem; color: CanvasText;}
.project-hero p {
    margin: 0;
    color: color-mix(in srgb, CanvasText 75%, Canvas 25%);
    font-size: 1.05rem;
}
[data-testid="stMetric"] {
    padding: 1rem;
    border: 1px solid color-mix(in srgb, CanvasText 15%, Canvas);
    border-radius: 12px;
    background: color-mix(in srgb, CanvasText 3%, Canvas);
}
</style>
"""


def configure_page():
    st.set_page_config(
        page_title="MedScan | Portfolio Project",
        page_icon="🧬",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.markdown(PAGE_STYLES, unsafe_allow_html=True)


def render_hero():
    st.markdown(HERO_HTML, unsafe_allow_html=True)


def symptom_selector(symptoms_list):
    return st.multiselect(
        "Search and choose one or more symptoms",
        options=symptoms_list,
        placeholder="Start typing a symptom...",
        key="symptom_selector",
        format_func=lambda name: name.replace("_", " ").strip().capitalize(),
    )


def display_results(results):
    st.subheader("Possible matches")
    if not results:
        st.info("No conditions could be matched.")
        return

    st.caption("These are information-only suggestions, not a diagnosis.")
    columns = st.columns(2)
    for index, result in enumerate(results[:6]):
        with columns[index % 2]:
            with st.expander(
                f"{result['disease']} - {result['match_score']}% symptom match",
                expanded=index < 2,
            ):
                st.progress(result["match_score"] / 100)
                if result["matched_symptoms"]:
                    matching_text = ", ".join(result["matched_symptoms"])
                    st.caption(f"You mentioned: {matching_text}")
                if result["missing_symptoms"]:
                    missing_text = ", ".join(result["missing_symptoms"][:5])
                    st.caption(f"Other common symptoms: {missing_text}")

    st.warning(
        "Please consult a qualified healthcare professional. "
        "Seek urgent help if symptoms are severe or getting worse."
    )
