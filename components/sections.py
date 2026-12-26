"""All Streamlit screens for Nexus NeuroMorphSim.

Data is editable CSV in data/. Exact fees, exam dates, pass rates and salaries
are not invented: screens provide official and search links plus user-verified
entry forms.
"""
import io
import json
from datetime import date
from pathlib import Path
from urllib.parse import quote_plus

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core.eligibility import check_eligibility, registration_checklist
from core.scoring import rank_courses
from core.validation import data_summary, validate_courses
from services.catalogue import load_all
from services.fees import convert, monthly_saving, total_cost
from services.planner import allocate_hours, make_ics, weekly_plan
from services.search_links import search_links

BASE = Path(__file__).resolve().parents[1]
INTENSITY = [
    ("accounting_intensity_1_5", "Accounting"),
    ("finance_intensity_1_5", "Finance"),
    ("audit_intensity_1_5", "Audit"),
    ("tax_intensity_1_5", "Tax"),
    ("law_intensity_1_5", "Law"),
    ("maths_intensity_1_5", "Maths"),
    ("data_intensity_1_5", "Data"),
    ("communication_intensity_1_5", "Communication"),
]

@st.cache_data(show_spinner=False)
def cached_data():
    return load_all()

def get_data():
    data = dict(cached_data())
    if "courses_override" in st.session_state:
        data["courses"] = st.session_state["courses_override"]
    return data

def courses_df():
    return get_data()["courses"].copy()

def course_label(row):
    return f"{row['short_name']} — {row['name']}"

def label_map(df):
    return {course_label(r): r["id"] for _, r in df.iterrows()}

def row_by_id(df, course_id):
    rows = df[df["id"] == course_id]
    return rows.iloc[0].to_dict() if len(rows) else None

def add_compare(course_id):
    ids = st.session_state.setdefault("compare_ids", [])
    if course_id not in ids and len(ids) < 6:
        ids.append(course_id)
    st.session_state["compare_ids"] = ids
    if "compare_select" in st.session_state:
        df = courses_df()
        labels = [course_label(row_by_id(df, i)) for i in ids if row_by_id(df, i)]
        st.session_state["compare_select"] = labels

def add_shortlist(course_id):
    ids = st.session_state.setdefault("shortlist_ids", [])
    if course_id not in ids:
        ids.append(course_id)
    st.session_state["shortlist_ids"] = ids

def mark_viewed(course_id):
    ids = st.session_state.setdefault("recent_ids", [])
    if course_id in ids:
        ids.remove(course_id)
    ids.insert(0, course_id)
    st.session_state["recent_ids"] = ids[:8]

def go_to(page):
    st.session_state["nav"] = page

def excel_bytes(df, sheet="Data"):
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet[:31])
    return buf.getvalue()

def download_df(df, label, filename):
    if df is None or len(df) == 0:
        st.info("Nothing to download for this filter.")
        return
    c1, c2 = st.columns(2)
    c1.download_button(label + " CSV", df.to_csv(index=False).encode("utf-8"), filename + ".csv", "text/csv")
    c2.download_button(label + " Excel", excel_bytes(df), filename + ".xlsx",
                       "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

def link_list(links):
    cols = st.columns(3)
    for i, (label, url) in enumerate(links.items()):
        if url:
            cols[i % 3].markdown(f"- [{label}]({url})")

def select_course(df, label="Select course", key="course_select", default_id=None):
    labels = [course_label(r) for _, r in df.iterrows()]
    mapping = label_map(df)
    index = 0
    if default_id:
        for i, lab in enumerate(labels):
            if mapping[lab] == default_id:
                index = i
                break
    chosen = st.selectbox(label, labels, index=index, key=key)
    return row_by_id(df, mapping[chosen])

def select_courses(df, label="Select courses", key="compare_select", default_ids=None, max_n=6):
    labels = [course_label(r) for _, r in df.iterrows()]
    mapping = label_map(df)
    defaults = []
    for cid in (default_ids or []):
        row = row_by_id(df, cid)
        if row:
            defaults.append(course_label(row))
    chosen = st.multiselect(label, labels, default=defaults[:max_n], max_selections=max_n, key=key)
    ids = [mapping[c] for c in chosen]
    return df[df["id"].isin(ids)].copy(), ids

def course_card(row, key_prefix):
    st.markdown(f"### {row['short_name']}")
    st.caption(f"{row['name']} | {row['category']}")
    st.write(f"**Body:** {row['awarding_body']}  \n**Where:** {row['jurisdiction']}  \n"
             f"**Level:** {row['level']}  \n**Cost band:** {row['cost_band']}  \n"
             f"**Duration:** {row['duration_estimate']}")
    b1, b2, b3 = st.columns(3)
    def open_profile(row=row):
        st.session_state["profile_id"] = row["id"]
        st.session_state["profile_select"] = course_label(row)
        mark_viewed(row["id"])
        st.session_state["nav"] = "Explore Courses"
    b1.button("Profile", key=f"{key_prefix}_p_{row['id']}", on_click=open_profile)
    if b2.button("Compare", key=f"{key_prefix}_c_{row['id']}"):
        add_compare(row["id"])
        st.success("Added to compare")
    if b3.button("Shortlist", key=f"{key_prefix}_s_{row['id']}"):
        add_shortlist(row["id"])
        st.success("Added to shortlist")

# 1 Overview
def render_overview():
    data = get_data(); df = data["courses"]
    st.markdown('<div class="hero"><h1>🧭 Nexus NeuroMorphSim</h1>'
                '<p>Compare 100 accounting and finance courses with subjects, topics, careers, '
                'cost planning, study planning and clickable official search links.</p></div>',
                unsafe_allow_html=True)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Courses", len(df))
    c2.metric("Categories", df["category"].nunique())
    c3.metric("Unique topics", len(data["topics"]))
    c4.metric("Subject rows", len(data["subjects"]))
    c5.metric("Search links", len(data["articles"]))
    st.info("Exact fees, exam dates, pass rates and salaries are not invented here. "
            "Use official links and search links, then save verified values in Exams, Pass Rates and Jobs.")
    left, right = st.columns(2)
    with left:
        fig = px.bar(df["category"].value_counts().reset_index(), x="count", y="category",
                     orientation="h", title="Courses by category")
        st.plotly_chart(fig, use_container_width=True)
        fig = px.bar(df["level"].value_counts().reset_index(), x="level", y="count", title="Courses by level")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        fig = px.bar(df["jurisdiction"].value_counts().head(12).reset_index(), x="count", y="jurisdiction",
                     orientation="h", title="Top jurisdictions")
        st.plotly_chart(fig, use_container_width=True)
        fig = px.pie(df["cost_band"].value_counts().reset_index(), names="cost_band", values="count",
                     title="Relative cost band")
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Featured courses")
    featured_ids = ["ca-india", "acca", "us-cpa", "cfa", "us-cma", "cia"]
    cols = st.columns(3)
    for i, cid in enumerate(featured_ids):
        row = row_by_id(df, cid)
        if row:
            with cols[i % 3]:
                course_card(row, "featured")
    recent = st.session_state.get("recent_ids", [])
    if recent:
        st.subheader("Recently viewed")
        rows = [row_by_id(df, i) for i in recent]
        rows = [r for r in rows if r]
        st.dataframe(pd.DataFrame(rows)[["short_name", "name", "category", "jurisdiction", "level", "cost_band"]],
                     use_container_width=True, hide_index=True)
    st.subheader("Start here")
    cols = st.columns(4)
    for i, page in enumerate(["Course Finder", "Explore Courses", "Compare", "Articles and Web Search"]):
        cols[i].button(page, key=f"home_go_{i}", on_click=go_to, args=(page,))

# 2 Course Finder
def render_finder():
    df = courses_df()
    st.header("🧭 Guided Course Finder")
    st.write("Answer simple questions. The result is a shortlist to verify, not a final admission decision.")
    c1, c2 = st.columns(2)
    education = c1.selectbox("Your education", ["School", "Undergraduate", "Graduate", "Professional"], key="finder_edu")
    category = c2.selectbox("Interested area", ["Any"] + sorted(df["category"].unique()), key="finder_cat")
    role = c1.selectbox("Target role", ["Any"] + sorted({r.strip() for roles in df["target_roles"] for r in str(roles).split(";")}), key="finder_role")
    place = c2.selectbox("Where do you want to work?", ["India", "Global", "Both"], key="finder_place")
    budget = c1.slider("Budget importance", 0, 5, 3, key="finder_budget")
    maths = c2.selectbox("Maths comfort", ["Low", "Medium", "High"], key="finder_maths")
    weights = {"budget": budget, "india": 5 if place == "India" else 2 if place == "Global" else 3,
               "global": 5 if place == "Global" else 2 if place == "India" else 3,
               "ease": 4 if maths == "Low" else 2, "category": 5, "role": 5}
    pool = df.copy()
    if maths == "Low":
        pool = pool[pool["maths_intensity_1_5"] <= 3]
    if education == "School":
        pool = pool[pool["min_education"].str.contains("School|Any", case=False)]
    ranked = rank_courses(pool.to_dict("records"), weights,
                          "" if category == "Any" else category,
                          "" if role == "Any" else role, top_n=12)
    out = pd.DataFrame(ranked)
    if len(out):
        st.dataframe(out[["short_name", "name", "category", "jurisdiction", "level", "cost_band",
                          "duration_estimate", "score", "reasons"]],
                     use_container_width=True, hide_index=True)
        download_df(out, "Download finder result", "course_finder_result")
        chosen = st.selectbox("Add one result to compare", out["short_name"].tolist(), key="finder_add")
        if st.button("Add selected to compare", key="finder_add_btn"):
            add_compare(out[out["short_name"] == chosen].iloc[0]["id"])
            st.success("Added. Open Compare from sidebar.")

# 3 Explore
def render_explore():
    df = courses_df()
    st.header("🔎 Explore 100 Courses")
    search = st.text_input("Search short name, course, body, subject, role or skill", key="explore_search",
                           placeholder="Example: CA, CPA, ACCA, audit, GST, valuation, Power BI")
    c1, c2, c3, c4 = st.columns(4)
    cats = c1.multiselect("Category", sorted(df["category"].unique()), key="f_cat")
    juris = c2.multiselect("Jurisdiction", sorted(df["jurisdiction"].unique()), key="f_jur")
    bodies = c3.multiselect("Awarding body", sorted(df["awarding_body"].unique()), key="f_body")
    levels = c4.multiselect("Level", sorted(df["level"].unique()), key="f_level")
    c1, c2, c3, c4 = st.columns(4)
    edu = c1.multiselect("Education", sorted(df["min_education"].unique()), key="f_edu")
    costs = c2.multiselect("Cost band", sorted(df["cost_band"].unique()), key="f_cost")
    roles = c3.multiselect("Target role", sorted({r.strip() for x in df["target_roles"] for r in str(x).split(";")}), key="f_role")
    maths = c4.multiselect("Maths requirement", sorted(df["maths_requirement"].unique()), key="f_maths")
    out = df.copy()
    if search:
        text = out.astype(str).agg(" ".join, axis=1).str.lower()
        out = out[text.str.contains(search.lower(), regex=False)]
    if cats: out = out[out["category"].isin(cats)]
    if juris: out = out[out["jurisdiction"].isin(juris)]
    if bodies: out = out[out["awarding_body"].isin(bodies)]
    if levels: out = out[out["level"].isin(levels)]
    if edu: out = out[out["min_education"].isin(edu)]
    if costs: out = out[out["cost_band"].isin(costs)]
    if roles: out = out[out["target_roles"].apply(lambda x: any(r in str(x) for r in roles))]
    if maths: out = out[out["maths_requirement"].isin(maths)]
    st.write(f"**{len(out)} course(s) found**")
    view = st.radio("View", ["Grid", "List"], horizontal=True, key="explore_view")
    if view == "List":
        cols = ["short_name", "name", "category", "awarding_body", "jurisdiction", "level",
                "min_education", "cost_band", "duration_estimate", "difficulty_1_5",
                "india_relevance_1_5", "global_mobility_1_5", "official_url"]
        st.dataframe(out[cols], use_container_width=True, hide_index=True,
                     column_config={"official_url": st.column_config.LinkColumn("Official")})
        download_df(out, "Download filtered courses", "filtered_courses")
    else:
        records = out.to_dict("records")
        for start in range(0, min(len(records), 60), 3):
            cols = st.columns(3)
            for i, row in enumerate(records[start:start + 3]):
                with cols[i]:
                    course_card(row, "explore")
        if len(records) > 60:
            st.info("Showing first 60 cards. Use filters or List view for all results.")
    st.divider()
    st.subheader("Course profile")
    default_id = st.session_state.get("profile_id")
    row = select_course(df, "Open profile", key="profile_select", default_id=default_id)
    if row:
        mark_viewed(row["id"])
        render_profile(row)

def render_profile(row):
    st.markdown(f"## {row['short_name']} — {row['name']}")
    st.write(row["description"])
    b1, b2 = st.columns(2)
    if b1.button("Add this course to compare", key="profile_compare"):
        add_compare(row["id"]); st.success("Added to compare")
    if b2.button("Add this course to shortlist", key="profile_shortlist"):
        add_shortlist(row["id"]); st.success("Added to shortlist")
    tab1, tab2, tab3, tab4 = st.tabs(["Overview and factors", "Subjects and skills", "Careers", "Official and search links"])
    with tab1:
        factors = {k: row[k] for k in row if k not in ("description", "subjects", "target_roles", "key_skills")}
        st.dataframe(pd.DataFrame([{"Factor": k, "Detail": str(v)} for k, v in factors.items()]),
                     use_container_width=True, hide_index=True)
    with tab2:
        st.write("**Subjects**")
        for s in str(row["subjects"]).split(";"):
            st.markdown(f"- {s.strip()}  [search](https://www.google.com/search?q={quote_plus(row['short_name'] + ' ' + s + ' syllabus topics')})")
        st.write("**Key skills:** " + str(row["key_skills"]).replace(";", ", "))
    with tab3:
        st.write("**Target roles**")
        for r in str(row["target_roles"]).split(";"):
            r = r.strip()
            st.markdown(f"- {r}  [jobs](https://www.google.com/search?q={quote_plus(r + ' jobs India')}) | "
                        f"[salary](https://www.google.com/search?q={quote_plus(r + ' salary India')})")
        st.info(row["salary_note"])
    with tab4:
        link_list(search_links(row["name"], row["short_name"], row["official_url"]))

# 4 Compare
def render_compare():
    df = courses_df()
    st.header("⚖️ Compare Courses")
    defaults = st.session_state.get("compare_ids") or ["ca-india", "acca", "us-cpa"]
    selected, ids = select_courses(df, "Select 2 to 6 courses", key="compare_select", default_ids=defaults)
    st.session_state["compare_ids"] = ids
    if len(selected) < 2:
        st.warning("Select at least 2 courses.")
        return
    if st.button("Save this comparison", key="save_compare"):
        saved = st.session_state.setdefault("saved_comparisons", [])
        saved.append({"name": " vs ".join(selected["short_name"].tolist()), "course_ids": ids})
        st.success("Saved in workspace")
    table = selected.set_index("short_name").T.reset_index().rename(columns={"index": "Factor"})
    table = table.astype(str)
    st.dataframe(table, use_container_width=True, hide_index=True)
    download_df(table, "Download comparison", "course_comparison")
    fig = go.Figure()
    labels = [label for _, label in INTENSITY]
    for _, r in selected.iterrows():
        values = [float(r[col]) for col, _ in INTENSITY]
        fig.add_trace(go.Scatterpolar(r=values + values[:1], theta=labels + labels[:1],
                                      fill="toself", name=r["short_name"]))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 5])),
                      title="Subject intensity radar, indicative 1 to 5")
    st.plotly_chart(fig, use_container_width=True)
    melt = selected.melt(id_vars="short_name",
                         value_vars=["difficulty_1_5", "india_relevance_1_5", "global_mobility_1_5"],
                         var_name="Factor", value_name="Score")
    st.plotly_chart(px.bar(melt, x="short_name", y="Score", color="Factor", barmode="group",
                           title="Difficulty, India relevance and global mobility"),
                    use_container_width=True)

# 5 Eligibility
def render_eligibility():
    df = courses_df()
    st.header("✅ Eligibility, Exemptions and Registration")
    row = select_course(df, "Select course", key="elig_course")
    c1, c2 = st.columns(2)
    education = c1.selectbox("Your education", ["School", "Undergraduate", "Graduate", "Professional"], key="elig_edu")
    experience = c2.number_input("Years of relevant experience", 0, 40, 0, key="elig_exp")
    status, messages = check_eligibility(row, education, experience)
    st.subheader(status)
    for m in messages:
        st.markdown(f"- {m}")
    st.subheader("Exemptions explorer")
    st.write("Exact exemptions depend on your degree, subjects, marks, prior qualification and the body's current policy. "
             "Use these links and get the answer in writing from the body before paying.")
    links = search_links(row["name"], row["short_name"], row["official_url"])
    link_list({k: links[k] for k in ["Official website", "Eligibility and exemptions", "Syllabus PDF", "Fees official"]})
    st.subheader("Registration checklist")
    checklist = registration_checklist(row)
    for i, item in enumerate(checklist):
        st.checkbox(item, key=f"check_{row['id']}_{i}")
    st.download_button("Download checklist", ("\n".join(f"[ ] {x}" for x in checklist)).encode(),
                       f"{row['id']}_checklist.txt", "text/plain")

# 6 Recommendation
def render_recommendation():
    df = courses_df()
    st.header("🏆 Recommendation Lab")
    presets = {
        "Balanced": dict(budget=3, india=3, global_=3, ease=2, category=3, role=3),
        "Low budget India": dict(budget=5, india=5, global_=1, ease=3, category=3, role=3),
        "Global career": dict(budget=2, india=1, global_=5, ease=2, category=3, role=4),
        "Easy start": dict(budget=4, india=3, global_=2, ease=5, category=2, role=2),
        "Role focused": dict(budget=2, india=3, global_=3, ease=2, category=4, role=5),
    }
    preset = st.selectbox("Preset", list(presets), key="rec_preset")
    p = presets[preset]
    c1, c2, c3 = st.columns(3)
    weights = {
        "budget": c1.slider("Budget", 0, 5, p["budget"], key=f"w_budget_{preset}"),
        "india": c2.slider("India relevance", 0, 5, p["india"], key=f"w_india_{preset}"),
        "global": c3.slider("Global mobility", 0, 5, p["global_"], key=f"w_global_{preset}"),
        "ease": c1.slider("Ease", 0, 5, p["ease"], key=f"w_ease_{preset}"),
        "category": c2.slider("Category match", 0, 5, p["category"], key=f"w_cat_{preset}"),
        "role": c3.slider("Role match", 0, 5, p["role"], key=f"w_role_{preset}"),
    }
    category = st.selectbox("Preferred category", ["Any"] + sorted(df["category"].unique()), key="rec_cat")
    role = st.selectbox("Preferred role", ["Any"] + sorted({r.strip() for x in df["target_roles"] for r in str(x).split(";")}), key="rec_role")
    ranked = rank_courses(df.to_dict("records"), weights,
                          "" if category == "Any" else category,
                          "" if role == "Any" else role, top_n=15)
    out = pd.DataFrame(ranked)
    st.dataframe(out[["short_name", "name", "category", "jurisdiction", "cost_band", "difficulty_1_5", "score", "reasons"]],
                 use_container_width=True, hide_index=True)
    st.subheader("Budget sensitivity")
    st.write("If budget weight becomes maximum, these courses rise to the top:")
    sensitive = pd.DataFrame(rank_courses(df.to_dict("records"), {**weights, "budget": 5},
                                          "" if category == "Any" else category,
                                          "" if role == "Any" else role, top_n=5))
    st.dataframe(sensitive[["short_name", "category", "cost_band", "score", "reasons"]],
                 use_container_width=True, hide_index=True)
    download_df(out, "Download recommendations", "recommendations")

# 7 Careers
def render_careers():
    data = get_data(); roles = data["roles"]; df = data["courses"]
    st.header("💼 Careers and Skills Gap")
    st.dataframe(roles, use_container_width=True, hide_index=True,
                 column_config={"jobs_search_url": st.column_config.LinkColumn("Jobs"),
                                "salary_search_url": st.column_config.LinkColumn("Salary"),
                                "skills_search_url": st.column_config.LinkColumn("Skills")})
    role_name = st.selectbox("Select target role", roles["role"].tolist(), key="career_role")
    role = roles[roles["role"] == role_name].iloc[0]
    required = [s.strip() for s in str(role["key_skills"]).split(";")]
    all_skills = sorted({s.strip() for x in roles["key_skills"] for s in str(x).split(";")} |
                        {s.strip() for x in df["key_skills"] for s in str(x).split(";")})
    current = st.multiselect("Skills you already have", all_skills, key="current_skills")
    gap = pd.DataFrame([{"Skill": s, "Required": 5, "Current": 5 if s in current else 1,
                         "Gap": "Ready" if s in current else "Learn"} for s in required])
    st.dataframe(gap, use_container_width=True, hide_index=True)
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(r=gap["Required"].tolist() + [5], theta=required + [required[0]],
                                  fill="toself", name="Required"))
    fig.add_trace(go.Scatterpolar(r=gap["Current"].tolist() + [gap["Current"].iloc[0]],
                                  theta=required + [required[0]], fill="toself", name="Current"))
    fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 5])), title=f"Skills gap for {role_name}")
    st.plotly_chart(fig, use_container_width=True)
    st.write("**Related courses**")
    related = df[df["target_roles"].str.contains(role_name, regex=False)]
    if len(related) == 0:
        related = df[df["category"] == role["related_category"]]
    st.dataframe(related[["short_name", "name", "category", "level", "cost_band"]].head(15),
                 use_container_width=True, hide_index=True)

# 8 Fees
def render_fees():
    df = courses_df()
    st.header("💰 Fees and Planning")
    st.info("Enter fees from the official page. This calculator does not invent a fee quote.")
    row = select_course(df, "Course for context", key="fee_course")
    st.write(f"**Relative cost band:** {row['cost_band']} | **Duration:** {row['duration_estimate']}")
    link_list({"Official website": row["official_url"],
               "Fees search": search_links(row["name"], row["short_name"], row["official_url"])["Fees official"]})
    c1, c2, c3 = st.columns(3)
    currency = c1.selectbox("Currency label", ["INR", "USD", "GBP", "AUD", "CAD", "AED"], key="fee_cur")
    registration = c1.number_input("Registration fee", 0.0, value=0.0, key="fee_reg")
    exam_fee = c2.number_input("Exam fee per paper", 0.0, value=0.0, key="fee_exam")
    papers = c2.number_input("Number of papers or sections", 0, 40, 4, key="fee_papers")
    membership = c3.number_input("Membership per year", 0.0, value=0.0, key="fee_mem")
    years = c3.number_input("Years", 1, 10, 2, key="fee_years")
    tuition = c1.number_input("Tuition total", 0.0, value=0.0, key="fee_tuition")
    material = c2.number_input("Material total", 0.0, value=0.0, key="fee_mat")
    travel = c3.number_input("Travel and centre costs", 0.0, value=0.0, key="fee_travel")
    retakes = c1.number_input("Retake scenario count", 0, 20, 1, key="fee_retakes")
    retake_fee = c2.number_input("Fee per retake", 0.0, value=0.0, key="fee_retake_fee")
    other = c3.number_input("Other costs", 0.0, value=0.0, key="fee_other")
    total, parts = total_cost(registration, exam_fee, papers, membership, years, tuition,
                              material, travel, retakes, retake_fee, other)
    months = st.slider("Months to save", 1, 60, 12, key="fee_months")
    rate = st.number_input("Conversion rate: 1 USD equals how many units of selected currency?", 0.0, value=83.0, key="fee_rate")
    m1, m2, m3 = st.columns(3)
    m1.metric(f"Total {currency}", f"{total:,.0f}")
    m2.metric(f"Save per month {currency}", f"{monthly_saving(total, months):,.0f}")
    m3.metric("Approx USD", f"{convert(total, rate):,.0f}" if currency != "USD" else f"{total:,.0f}")
    out = pd.DataFrame([{"Item": k, "Amount": v, "Currency": currency} for k, v in parts.items()])
    st.dataframe(out, use_container_width=True, hide_index=True)
    download_df(out, "Download fee plan", "fee_plan")

# 9 Syllabus
def render_syllabus():
    data = get_data(); topics = data["topics"]; df = data["courses"]
    st.header("📚 Syllabus and Topics")
    st.write(f"**{len(topics)} unique curated topics**, {len(data['subjects'])} course-subject rows. "
             "Edit data/topics.csv or Nexus_Data_Editable.xlsx to add your own topics.")
    search = st.text_input("Search topic or subject", key="topic_search", placeholder="GST, IFRS 16, duration, Power BI, audit sampling")
    c1, c2 = st.columns(2)
    subjects = c1.multiselect("Subject", sorted(topics["subject"].unique()), key="topic_subject")
    difficulty = c2.multiselect("Difficulty", sorted(topics["difficulty"].unique()), key="topic_diff")
    out = topics.copy()
    if search:
        out = out[out.astype(str).agg(" ".join, axis=1).str.lower().str.contains(search.lower(), regex=False)]
    if subjects: out = out[out["subject"].isin(subjects)]
    if difficulty: out = out[out["difficulty"].isin(difficulty)]
    st.write(f"**{len(out)} topic(s) found**")
    st.dataframe(out[["topic", "subject", "difficulty", "learn_search_url", "video_search_url", "practice_search_url"]].head(500),
                 use_container_width=True, hide_index=True,
                 column_config={"learn_search_url": st.column_config.LinkColumn("Learn"),
                                "video_search_url": st.column_config.LinkColumn("Video"),
                                "practice_search_url": st.column_config.LinkColumn("Practice")})
    download_df(out, "Download topics", "topics_filtered")
    st.subheader("Subject coverage comparison")
    selected, ids = select_courses(df, "Select courses for coverage", key="coverage_select",
                                   default_ids=["ca-india", "acca", "us-cpa"], max_n=6)
    if len(selected):
        all_subjects = sorted({s.strip() for x in selected["subjects"] for s in str(x).split(";")})
        rows = []
        for subject in all_subjects:
            row = {"Subject": subject}
            for _, course in selected.iterrows():
                row[course["short_name"]] = "Yes" if subject in str(course["subjects"]) else ""
            rows.append(row)
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

# 10 Study planner
def render_planner():
    df = courses_df()
    st.header("🗓️ Study Planner")
    row = select_course(df, "Select course", key="plan_course")
    subjects = [s.strip() for s in str(row["subjects"]).split(";")]
    chosen = st.multiselect("Subjects to plan", subjects, default=subjects, key="plan_subjects")
    c1, c2, c3 = st.columns(3)
    total_hours = c1.slider("Total study hours", 20, 3000, 600, step=20, key="plan_hours")
    per_week = c2.slider("Hours per week", 2, 60, 12, key="plan_week")
    start = c3.date_input("Start date", value=date.today(), key="plan_start")
    allocation = allocate_hours(chosen, total_hours)
    alloc_df = pd.DataFrame(allocation, columns=["Subject", "Hours"])
    st.dataframe(alloc_df, use_container_width=True, hide_index=True)
    st.plotly_chart(px.bar(alloc_df, x="Hours", y="Subject", orientation="h", title="Hours by subject"),
                    use_container_width=True)
    plan = pd.DataFrame(weekly_plan(allocation, per_week, start))
    st.dataframe(plan, use_container_width=True, hide_index=True)
    download_df(plan, "Download study plan", "study_plan")
    events = [{"title": f"Study week {r['week']}: {row['short_name']}", "date": r["week_start"],
               "description": r["focus"]} for _, r in plan.iterrows()]
    st.download_button("Download calendar ICS", make_ics(events).encode(), "study_plan.ics", "text/calendar")
    if st.button("Save plan in workspace", key="save_plan"):
        plans = st.session_state.setdefault("saved_plans", [])
        plans.append({"course": row["short_name"], "total_hours": total_hours,
                      "hours_per_week": per_week, "start": str(start), "subjects": chosen})
        st.success("Saved in workspace")

# 11 Exams
def render_insights():
    df = courses_df()
    st.header("📅 Exams, Pass Rates and Jobs")
    st.info("No bundled exam date, pass rate or salary is claimed. Open official or search links, "
            "verify the value, then save it below with source and date checked.")
    row = select_course(df, "Select course", key="insight_course")
    links = search_links(row["name"], row["short_name"], row["official_url"])
    link_list({k: links[k] for k in ["Official website", "Exam dates official", "Pass rate",
                                     "Salary India", "Jobs India", "Google News"]})
    st.subheader("Add verified value")
    with st.form("verified_form"):
        kind = st.selectbox("Type", ["Exam date", "Pass rate", "Salary", "Fee", "Job demand note"])
        value = st.text_input("Verified value")
        source = st.text_input("Source URL")
        checked = st.date_input("Date checked", value=date.today())
        submitted = st.form_submit_button("Save verified value")
    if submitted and value:
        items = st.session_state.setdefault("verified_values", [])
        items.append({"course": row["short_name"], "type": kind, "value": value,
                      "source": source, "date_checked": str(checked)})
        st.success("Saved in this session")
    if st.session_state.get("verified_values"):
        out = pd.DataFrame(st.session_state["verified_values"])
        st.dataframe(out, use_container_width=True, hide_index=True)
        download_df(out, "Download verified values", "verified_values")
    st.subheader("My exam calendar")
    with st.form("calendar_form"):
        title = st.text_input("Event title", value=f"{row['short_name']} exam or deadline")
        event_date = st.date_input("Event date", value=date.today())
        note = st.text_input("Note")
        add = st.form_submit_button("Add calendar entry")
    if add:
        events = st.session_state.setdefault("my_calendar", [])
        events.append({"title": title, "date": str(event_date), "description": note})
        st.success("Added")
    if st.session_state.get("my_calendar"):
        out = pd.DataFrame(st.session_state["my_calendar"])
        st.dataframe(out, use_container_width=True, hide_index=True)
        st.download_button("Download my calendar ICS", make_ics(st.session_state["my_calendar"]).encode(),
                           "my_exam_calendar.ics", "text/calendar")
        if st.button("Clear my calendar", key="clear_calendar"):
            st.session_state["my_calendar"] = []
            st.rerun()

# 12 Articles
def render_articles():
    data = get_data(); articles = data["articles"]; df = data["courses"]
    st.header("📰 Articles and Web Search")
    st.write(f"{len(articles)} clickable links: 12 link types for each of 100 courses.")
    query = st.text_input("Search the web like Google", key="web_query",
                          placeholder="Example: ACCA exemptions for CA India, CFA salary India, GST course syllabus")
    if query:
        link_list({
            "Google": "https://www.google.com/search?q=" + quote_plus(query),
            "Google News": "https://news.google.com/search?q=" + quote_plus(query),
            "Bing": "https://www.bing.com/search?q=" + quote_plus(query),
            "YouTube": "https://www.youtube.com/results?search_query=" + quote_plus(query),
            "Articles PDF": "https://www.google.com/search?q=" + quote_plus(query + " filetype:pdf"),
            "Official sites": "https://www.google.com/search?q=" + quote_plus(query + " official site"),
        })
    c1, c2, c3 = st.columns(3)
    course = c1.selectbox("Course", ["All"] + df["short_name"].tolist(), key="article_course")
    link_type = c2.selectbox("Link type", ["All"] + sorted(articles["link_type"].unique()), key="article_type")
    text = c3.text_input("Filter text", key="article_text")
    out = articles.copy()
    if course != "All": out = out[out["course"] == course]
    if link_type != "All": out = out[out["link_type"] == link_type]
    if text: out = out[out.astype(str).agg(" ".join, axis=1).str.lower().str.contains(text.lower(), regex=False)]
    st.write(f"**{len(out)} link(s) found**")
    st.dataframe(out[["course", "category", "link_type", "url", "note"]].head(500),
                 use_container_width=True, hide_index=True,
                 column_config={"url": st.column_config.LinkColumn("Open")})
    download_df(out, "Download article search links", "articles_search_filtered")

# 13 Workspace
def render_saved():
    df = courses_df()
    st.header("💾 Saved Workspace")
    shortlist = [row_by_id(df, i) for i in st.session_state.get("shortlist_ids", [])]
    shortlist = [r for r in shortlist if r]
    st.subheader("Shortlist")
    if shortlist:
        out = pd.DataFrame(shortlist)
        st.dataframe(out[["short_name", "name", "category", "jurisdiction", "level", "cost_band"]],
                     use_container_width=True, hide_index=True)
        remove = st.selectbox("Remove from shortlist", out["short_name"].tolist(), key="remove_short")
        if st.button("Remove selected", key="remove_short_btn"):
            rid = out[out["short_name"] == remove].iloc[0]["id"]
            st.session_state["shortlist_ids"].remove(rid)
            st.rerun()
        download_df(out, "Download shortlist", "shortlist")
    else:
        st.write("No shortlist yet. Add from Explore Courses.")
    st.subheader("Saved comparisons and plans")
    st.write("Comparisons:", st.session_state.get("saved_comparisons", []))
    st.write("Study plans:", st.session_state.get("saved_plans", []))
    workspace = {
        "version": 1,
        "shortlist_ids": st.session_state.get("shortlist_ids", []),
        "compare_ids": st.session_state.get("compare_ids", []),
        "recent_ids": st.session_state.get("recent_ids", []),
        "saved_comparisons": st.session_state.get("saved_comparisons", []),
        "saved_plans": st.session_state.get("saved_plans", []),
        "verified_values": st.session_state.get("verified_values", []),
        "my_calendar": st.session_state.get("my_calendar", []),
    }
    st.download_button("Export workspace JSON", json.dumps(workspace, indent=2).encode(),
                       "nexus_workspace.json", "application/json")
    uploaded = st.file_uploader("Import workspace JSON", type=["json"], key="workspace_import")
    if uploaded is not None and st.button("Import workspace", key="workspace_import_btn"):
        try:
            imported = json.loads(uploaded.read().decode("utf-8"))
            for key in workspace:
                if key in imported and key != "version":
                    st.session_state[key] = imported[key]
            st.success("Workspace imported")
            st.rerun()
        except Exception as exc:
            st.error(f"Could not import: {exc}")
    if st.button("Clear workspace", key="clear_workspace"):
        for key in ["shortlist_ids", "compare_ids", "recent_ids", "saved_comparisons",
                    "saved_plans", "verified_values", "my_calendar"]:
            st.session_state[key] = []
        st.rerun()

# 14 Data editor
def render_data_editor():
    data = get_data(); df = data["courses"]
    st.header("🛠️ Data Editor and Import")
    st.write("Edit the catalogue here for this session, or edit CSV and Excel files in the zip for permanent changes.")
    edited = st.data_editor(df, use_container_width=True, hide_index=True, num_rows="dynamic", key="course_editor")
    c1, c2 = st.columns(2)
    if c1.button("Apply edited catalogue in this session", key="apply_editor"):
        problems = validate_courses(edited.to_dict("records"))
        st.session_state["courses_override"] = edited
        st.success("Applied for this session. " + ("Problems: " + "; ".join(problems) if problems else "Validation passed."))
    if c2.button("Reset catalogue to bundled data", key="reset_catalogue"):
        st.session_state.pop("courses_override", None)
        st.rerun()
    download_df(edited, "Download edited courses", "courses_edited")
    st.subheader("Upload your courses CSV")
    uploaded = st.file_uploader("Upload courses.csv with same columns", type=["csv"], key="courses_upload")
    if uploaded is not None and st.button("Use uploaded catalogue", key="use_upload"):
        try:
            new_df = pd.read_csv(uploaded).fillna("")
            required = {"id", "name", "short_name", "category", "awarding_body", "official_url"}
            if not required.issubset(set(new_df.columns)):
                st.error(f"Missing columns: {sorted(required - set(new_df.columns))}")
            else:
                st.session_state["courses_override"] = new_df
                st.success(f"Uploaded {len(new_df)} courses for this session")
                st.rerun()
        except Exception as exc:
            st.error(f"Could not read CSV: {exc}")
    st.subheader("Download bundled editable files")
    for filename in ["courses.csv", "subjects.csv", "topics.csv", "articles_search.csv",
                     "roles.csv", "feature_audit.csv", "data_dictionary.csv"]:
        path = BASE / "data" / filename
        if path.exists():
            st.download_button(f"Download {filename}", path.read_bytes(), filename, "text/csv", key=f"dl_{filename}")
    excel_path = BASE / "Nexus_Data_Editable.xlsx"
    if excel_path.exists():
        st.download_button("Download Nexus_Data_Editable.xlsx", excel_path.read_bytes(),
                           "Nexus_Data_Editable.xlsx",
                           "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")

# 15 Sources, audit, dictionary
def render_sources():
    data = get_data()
    st.header("🔍 Data Sources, Feature Audit and Validation")
    summary = data_summary(data["courses"].to_dict("records"), data["topics"].to_dict("records"),
                           data["articles"].to_dict("records"), data["subjects"].to_dict("records"))
    cols = st.columns(len(summary))
    for col, (k, v) in zip(cols, summary.items()):
        col.metric(k.replace("_", " ").title(), v)
    problems = validate_courses(data["courses"].to_dict("records"))
    if problems:
        st.error("Validation problems: " + "; ".join(problems))
    else:
        st.success("Course validation passed: 100 unique courses with required fields.")
    st.write("Descriptive course data is bundled and editable. Exact fees, dates, pass rates and salaries "
             "must be verified on official body pages. Search links are provided for each fact type.")
    tab1, tab2, tab3 = st.tabs(["70 feature audit", "Data dictionary", "Sources by course"])
    with tab1:
        features = data["features"]
        status = st.multiselect("Status", sorted(features["status"].unique()), key="feature_status")
        out = features[features["status"].isin(status)] if status else features
        st.dataframe(out, use_container_width=True, hide_index=True)
        download_df(out, "Download feature audit", "feature_audit")
    with tab2:
        dictionary = data["dictionary"]
        text = st.text_input("Search field", key="dict_search")
        out = dictionary
        if text:
            out = out[out.astype(str).agg(" ".join, axis=1).str.lower().str.contains(text.lower(), regex=False)]
        st.dataframe(out, use_container_width=True, hide_index=True)
    with tab3:
        df = data["courses"]
        st.dataframe(df[["short_name", "awarding_body", "official_url", "data_status", "last_reviewed"]],
                     use_container_width=True, hide_index=True,
                     column_config={"official_url": st.column_config.LinkColumn("Official")})

# 16 Settings
def render_settings():
    st.header("⚙️ Settings and Help")
    st.subheader("Run locally")
    st.code("pip install -r requirements.txt\nstreamlit run app.py", language="bash")
    st.write("Windows: double-click run_windows.bat. Mac or Linux: sh run_mac_linux.sh")
    st.subheader("Deploy")
    st.write("Streamlit Community Cloud: connect GitHub repo, main file app.py. "
             "Docker, Render and Procfile files are also included.")
    st.subheader("Theme")
    st.write("Use Light or Dark theme in the sidebar.")
    st.subheader("Data honesty")
    st.write("Cost band, difficulty, India relevance, global mobility and subject intensity are indicative "
             "comparison scores from 1 to 5 and are editable in data/courses.csv. They are not official ratings.")
    if st.button("Clear saved workspace", key="settings_clear"):
        for key in ["shortlist_ids", "compare_ids", "recent_ids", "saved_comparisons",
                    "saved_plans", "verified_values", "my_calendar"]:
            st.session_state[key] = []
        st.success("Cleared")
    df = courses_df()
    download_df(df, "Download catalogue", "courses_catalogue")
