"""Nexus NeuroMorphSim - single launch entry point.
Run: streamlit run app.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

st.set_page_config(page_title="Nexus NeuroMorphSim", page_icon="🧭", layout="wide",
                   initial_sidebar_state="auto")

from components import sections

PAGES = {
    "Overview": sections.render_overview,
    "Course Finder": sections.render_finder,
    "Explore Courses": sections.render_explore,
    "Compare": sections.render_compare,
    "Eligibility and Exemptions": sections.render_eligibility,
    "Recommendation Lab": sections.render_recommendation,
    "Career Paths": sections.render_careers,
    "Fees and Planning": sections.render_fees,
    "Syllabus Explorer": sections.render_syllabus,
    "Study Planner": sections.render_planner,
    "Exams, Pass Rates and Jobs": sections.render_insights,
    "Articles and Web Search": sections.render_articles,
    "Saved Workspace": sections.render_saved,
    "Data Editor and Import": sections.render_data_editor,
    "Data Sources": sections.render_sources,
    "Settings": sections.render_settings,
}

for key in ["compare_ids", "shortlist_ids", "recent_ids", "saved_comparisons",
            "saved_plans", "verified_values", "my_calendar"]:
    st.session_state.setdefault(key, [])

theme = st.session_state.get("theme", "Dark")
css_path = Path(__file__).parent / "assets" / "styles.css"
css = css_path.read_text(encoding="utf-8") if css_path.exists() else ""
if theme == "Light":
    css += """
    .stApp { background: #f7f9fc; color: #17202a; }
    [data-testid="stSidebar"] { background: #eaf0f7; }
    .hero { background: linear-gradient(120deg,#dbeafe,#dcfce7,#fef9c3); color:#17202a; }
    """
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("## 🧭 Nexus")
    st.caption("NeuroMorphSim")
    st.radio("Theme", ["Dark", "Light"], key="theme", horizontal=True)
    choice = st.radio("Navigate", list(PAGES), key="nav")
    st.caption("100 courses. Editable CSV and Excel data. Verify official fees, dates and pass rates.")
    if st.session_state.get("compare_ids"):
        st.write(f"Compare: {len(st.session_state['compare_ids'])} selected")
    if st.session_state.get("shortlist_ids"):
        st.write(f"Shortlist: {len(st.session_state['shortlist_ids'])} saved")

PAGES[choice]()
