import os

import streamlit as st
from dotenv import load_dotenv
from groq import Groq

import readiness as rd

load_dotenv()
st.set_page_config(page_title="Placement Readiness Analyzer", page_icon="🎯", layout="wide")


def get_setting(name, default=None):
    try:
        if name in st.secrets:
            return st.secrets[name]
    except Exception:  # no secrets.toml on a local machine
        pass
    return os.getenv(name, default)


st.title("🎯 Placement Readiness Analyzer")
st.caption("Scores are computed with pandas. AI only writes the explanation and learning path.")

uploaded = st.file_uploader("Upload student_skills.csv", type="csv")
if uploaded is None:
    st.info("Upload a CSV to begin. A sample is in data/student_skills.csv.")
    st.stop()

try:
    df = rd.load_csv(uploaded)
except rd.DataError as e:
    st.error(str(e))
    st.stop()

with st.expander(f"Data preview ({len(df)} rows)", expanded=True):
    st.dataframe(df, hide_index=True, width="stretch")

scored = rd.score_students(df)

st.sidebar.header("Filters")
branches = st.sidebar.multiselect("Branch", sorted(scored["branch"].unique()))
bands = st.sidebar.multiselect("Readiness band", ["Ready", "Nearly", "Not yet"])
view = scored
if branches:
    view = view[view["branch"].isin(branches)]
if bands:
    view = view[view["band"].isin(bands)]

if view.empty:
    st.warning("No students match these filters.")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Students", len(view))
c2.metric("Average score", f"{view['readiness_score'].mean():.1f}")
c3.metric("Ready", int((view["band"] == "Ready").sum()))
c4.metric("Unknown roles", int((~view["role_known"]).sum()))

board_tab, report_tab = st.tabs(["Leaderboard", "Individual report"])
columns = ["student_id", "branch", "target_role", "cgpa", "aptitude_score", "coding_score",
           "skill_match", "readiness_score", "band", "missing_skills"]
board = view.sort_values(["readiness_score", "student_id"], ascending=[False, True])[columns]

with board_tab:
    ranked = board.copy()
    ranked.insert(0, "rank", ranked["readiness_score"].rank(method="min", ascending=False).astype(int))
    st.dataframe(ranked, hide_index=True, width="stretch")
    st.download_button("Export batch summary (CSV)", ranked.to_csv(index=False),
                       "batch_summary.csv", "text/csv")

with report_tab:
    sid = st.selectbox("Student", board["student_id"])
    row = scored[scored["student_id"] == sid].iloc[0]
    a, b, c = st.columns(3)
    a.metric("Readiness score", f"{row['readiness_score']}/100")
    b.metric("Band", row["band"])
    c.metric("Skill match", f"{row['skill_match']:.0f}%")
    st.write("**Target role:**", row["target_role"] or "Not given")
    st.write("**Current skills:**", ", ".join(rd.split_skills(row["skills"])) or "None listed")

    if not row["role_known"]:
        st.warning(f"Unknown target role. Skill gaps cannot be checked and skill match counts as 0. "
                   f"Supported roles: {', '.join(rd.ROLE_SKILLS)}.")
        st.stop()
    st.write("**Missing skills:**", row["missing_skills"] or "None 🎉")

    api_key = get_setting("GROQ_API_KEY")
    model = get_setting("GROQ_MODEL", rd.DEFAULT_MODEL)
    # Cache key covers everything the report depends on
    key = (model, sid, row["target_role"], row["skills"], float(row["readiness_score"]))
    reports = st.session_state.setdefault("reports", {})

    if st.button("Generate AI report", type="primary"):
        if not api_key:
            st.error("GROQ_API_KEY is not set. Add it to .env or Streamlit Secrets.")
        else:
            with st.spinner("Writing report..."):
                try:
                    client = Groq(api_key=api_key, timeout=30)
                    reports[key] = rd.generate_report(client, row, model)
                except rd.AIError as e:
                    reports.pop(key, None)
                    st.error(str(e))

    if key in reports:
        result = reports[key]
        st.subheader("Readiness report")
        st.write(result["report"])
        st.subheader("3-step learning path")
        st.dataframe(result["learning_path"], hide_index=True, width="stretch")
        with st.expander("Raw learning path JSON"):
            st.json(result["learning_path"])
