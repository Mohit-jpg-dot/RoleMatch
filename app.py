"""
Streamlit Web Application: Resume Screening & Job Recommendation System.
Clean, editorial-grade interface for candidate matching, skill gap planning,
shortlist comparison, and market analytics.
"""

import os
import json
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.recommender import JobRecommender
from src.parser import ResumeParser
from src.analytics import JobMarketAnalytics
from src.data_processing import CANONICAL_SKILLS

st.set_page_config(
    page_title="RoleMatch — Resume Screening & Job Recommender",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ----------------------------------------------------
# DESIGN SYSTEM & CSS
# ----------------------------------------------------
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

    :root {
        --bg-canvas: #F8FAFC;
        --bg-surface: #FFFFFF;
        --bg-subtle: #F1F5F9;
        --border-subtle: #E2E8F0;
        --border-strong: #CBD5E1;
        --text-primary: #0F172A;
        --text-secondary: #475569;
        --text-muted: #64748B;
        --accent: #0F766E;
        --accent-soft: #F0FDFA;
        --accent-border: #99F6E4;
    }

    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
        color: var(--text-primary);
    }

    .block-container {
        padding-top: 1.75rem;
        padding-bottom: 3rem;
        max-width: 1240px;
    }

    /* Sidebar polish */
    section[data-testid="stSidebar"] {
        background-color: #FFFFFF;
        border-right: 1px solid var(--border-subtle);
    }
    section[data-testid="stSidebar"] .block-container {
        padding-top: 1.5rem;
    }

    .brand-lockup {
        display: flex;
        align-items: center;
        gap: 10px;
        margin-bottom: 4px;
    }
    .brand-mark {
        width: 28px;
        height: 28px;
        border-radius: 7px;
        background: #0F172A;
        color: #FFFFFF;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
        font-size: 0.9rem;
        letter-spacing: -0.04em;
    }
    .brand-name {
        font-size: 1.1rem;
        font-weight: 700;
        color: var(--text-primary);
        letter-spacing: -0.02em;
    }
    .brand-sub {
        font-size: 0.78rem;
        color: var(--text-muted);
        margin-bottom: 1.25rem;
        line-height: 1.4;
    }

    .sidebar-section-label {
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        color: var(--text-muted);
        margin: 1.25rem 0 0.5rem 0;
    }

    .weight-pill {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.76rem;
        background: var(--bg-subtle);
        color: var(--text-secondary);
        padding: 6px 10px;
        border-radius: 6px;
        border: 1px solid var(--border-subtle);
        margin-top: 6px;
    }

    /* Top Header Strip */
    .top-header {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 12px;
        padding: 20px 24px;
        margin-bottom: 24px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
    }
    .top-header-title {
        font-size: 1.45rem;
        font-weight: 700;
        letter-spacing: -0.025em;
        color: var(--text-primary);
        margin: 0 0 4px 0;
    }
    .top-header-desc {
        font-size: 0.9rem;
        color: var(--text-secondary);
        margin: 0;
    }
    .kpi-strip {
        display: flex;
        gap: 12px;
        flex-wrap: wrap;
    }
    .kpi-pill {
        background: var(--bg-canvas);
        border: 1px solid var(--border-subtle);
        border-radius: 8px;
        padding: 8px 14px;
        display: flex;
        flex-direction: column;
    }
    .kpi-pill-label {
        font-size: 0.68rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: var(--text-muted);
    }
    .kpi-pill-val {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.92rem;
        font-weight: 600;
        color: var(--text-primary);
        margin-top: 2px;
    }

    /* Section Headings */
    .section-title {
        font-size: 1.15rem;
        font-weight: 700;
        letter-spacing: -0.015em;
        color: var(--text-primary);
        margin: 0 0 2px 0;
    }
    .section-caption {
        font-size: 0.86rem;
        color: var(--text-muted);
        margin: 0 0 16px 0;
    }

    /* Job Card Internals */
    .job-header-row {
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 12px;
        flex-wrap: wrap;
        margin-bottom: 10px;
    }
    .job-title {
        font-size: 1.12rem;
        font-weight: 700;
        color: var(--text-primary);
        letter-spacing: -0.01em;
        margin: 0;
    }
    .job-company {
        font-weight: 500;
        color: var(--text-secondary);
    }
    .job-meta {
        display: flex;
        flex-wrap: wrap;
        gap: 6px 14px;
        margin-top: 6px;
        font-size: 0.83rem;
        color: var(--text-secondary);
    }
    .job-meta-item {
        display: inline-flex;
        align-items: center;
        gap: 4px;
    }
    .mono {
        font-family: 'JetBrains Mono', monospace;
    }

    /* Match Tier Badges */
    .match-badge {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 5px 12px;
        border-radius: 6px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        font-weight: 600;
        white-space: nowrap;
    }
    .badge-top {
        background: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
    }
    .badge-strong {
        background: #EFF6FF;
        color: #1E40AF;
        border: 1px solid #BFDBFE;
    }
    .badge-moderate {
        background: #FFFBEB;
        color: #92400E;
        border: 1px solid #FDE68A;
    }
    .badge-gap {
        background: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FECACA;
    }

    /* Reasoning Callout */
    .reason-callout {
        background: var(--bg-canvas);
        border-left: 3px solid var(--accent);
        border-radius: 0 6px 6px 0;
        padding: 10px 14px;
        margin: 10px 0 14px 0;
        font-size: 0.86rem;
        color: var(--text-secondary);
        line-height: 1.5;
    }

    /* Skill Pills */
    .skill-group-label {
        font-size: 0.74rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: var(--text-muted);
        margin-bottom: 6px;
    }
    .skill-tag {
        display: inline-block;
        border-radius: 5px;
        padding: 2px 8px;
        font-size: 0.78rem;
        font-weight: 500;
        margin: 0 5px 5px 0;
    }
    .skill-matched {
        background: #ECFDF5;
        color: #065F46;
        border: 1px solid #A7F3D0;
    }
    .skill-missing {
        background: #FEF2F2;
        color: #991B1B;
        border: 1px solid #FECACA;
    }
    .skill-neutral {
        background: var(--bg-subtle);
        color: var(--text-secondary);
        border: 1px solid var(--border-subtle);
    }

    /* Score Diagnostics Strip */
    .diag-strip {
        display: flex;
        gap: 16px;
        flex-wrap: wrap;
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.78rem;
        color: var(--text-secondary);
        padding: 8px 12px;
        background: var(--bg-canvas);
        border: 1px solid var(--border-subtle);
        border-radius: 6px;
        margin-bottom: 8px;
    }

    /* Summary Bar */
    .exec-bar {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-left: 4px solid var(--accent);
        border-radius: 8px;
        padding: 12px 18px;
        margin-bottom: 18px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 12px;
        font-size: 0.88rem;
    }

    /* Learning Roadmap Card */
    .roadmap-item {
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-left: 3px solid var(--accent);
        border-radius: 8px;
        padding: 14px 16px;
        margin-bottom: 10px;
    }
    .roadmap-head {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 6px;
    }
    .roadmap-skill {
        font-weight: 600;
        font-size: 0.98rem;
        color: var(--text-primary);
    }
    .roadmap-domain {
        font-size: 0.72rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        background: var(--accent-soft);
        color: var(--accent);
        border: 1px solid var(--accent-border);
        padding: 2px 8px;
        border-radius: 4px;
    }
    .roadmap-meta {
        font-size: 0.82rem;
        color: var(--text-secondary);
        margin-bottom: 4px;
    }
    .roadmap-resource {
        font-size: 0.82rem;
        color: var(--accent);
        font-weight: 500;
    }

    /* Possessed Skill Row */
    .possessed-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 9px 14px;
        background: var(--bg-surface);
        border: 1px solid var(--border-subtle);
        border-radius: 8px;
        margin-bottom: 8px;
        font-size: 0.88rem;
    }
    .possessed-pct {
        font-family: 'JetBrains Mono', monospace;
        font-size: 0.8rem;
        font-weight: 600;
        color: #065F46;
        background: #ECFDF5;
        border: 1px solid #A7F3D0;
        padding: 2px 8px;
        border-radius: 4px;
    }

    /* Comparison Key-Value Row */
    .kv-row {
        display: flex;
        justify-content: space-between;
        padding: 6px 0;
        border-bottom: 1px solid var(--bg-subtle);
        font-size: 0.85rem;
    }
    .kv-label {
        color: var(--text-muted);
    }
    .kv-val {
        font-weight: 600;
        color: var(--text-primary);
        text-align: right;
    }

    /* Clean Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 4px;
        border-bottom: 1px solid var(--border-subtle);
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 6px 6px 0 0;
        padding: 8px 14px;
        font-size: 0.86rem;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# SESSION STATE & ENGINE
# ----------------------------------------------------
def get_saved_jobs() -> set:
    if "saved_jobs" not in st.session_state:
        st.session_state["saved_jobs"] = set()
    return st.session_state["saved_jobs"]


def get_compare_jobs() -> set:
    if "compare_jobs" not in st.session_state:
        st.session_state["compare_jobs"] = set()
    return st.session_state["compare_jobs"]


@st.cache_resource
def load_engine():
    recommender = JobRecommender()
    parser = ResumeParser()
    analytics = JobMarketAnalytics()
    return recommender, parser, analytics


recommender, parser, analytics = load_engine()

# Load preset candidates
sample_candidates = {}
if os.path.exists("data/raw/candidate_profiles.json"):
    try:
        with open("data/raw/candidate_profiles.json", "r", encoding="utf-8") as f:
            candidates_list = json.load(f)
            sample_candidates = {
                f"{c['name']} — {c['target_role']} ({c['experience_years']}y)": c
                for c in candidates_list
            }
    except Exception:
        pass


def render_skill_pills(skills: list, css_class: str = "skill-neutral") -> str:
    return "".join(f'<span class="skill-tag {css_class}">{s}</span>' for s in skills)


def apply_plotly_theme(fig: go.Figure, height: int = 340) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#334155", size=12),
        margin=dict(l=16, r=16, t=16, b=16),
        height=height,
    )
    return fig


# ----------------------------------------------------
# SIDEBAR NAVIGATION & SCORING WEIGHTS
# ----------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div class="brand-lockup">
        <span class="brand-mark">RM</span>
        <span class="brand-name">RoleMatch</span>
    </div>
    <div class="brand-sub">Resume Screening &amp; Hybrid Job Recommendation</div>
    """, unsafe_allow_html=True)

    saved_count = len(get_saved_jobs())
    compare_count = len(get_compare_jobs())

    nav_options = [
        "Job Matching",
        "Skill Radar & Gap Plan",
        f"Saved Shortlist ({saved_count})",
        f"Compare Roles ({compare_count})",
        "Market Analytics",
        "Job Explorer",
    ]
    st.markdown('<div class="sidebar-section-label">Workspace</div>', unsafe_allow_html=True)
    page = st.radio("Navigation", nav_options, index=0, label_visibility="collapsed")

    st.markdown('<div class="sidebar-section-label">Scoring Weights</div>', unsafe_allow_html=True)
    w_skill = st.slider(
        "Skill Overlap",
        0.0, 1.0, 0.45, 0.05,
        help="Weight of explicit required and preferred skill matches."
    )
    w_nlp = st.slider(
        "Semantic Similarity (TF-IDF)",
        0.0, 1.0, 0.40, 0.05,
        help="Weight of TF-IDF n-gram cosine similarity against job descriptions."
    )
    w_exp = st.slider(
        "Experience Alignment",
        0.0, 1.0, 0.15, 0.05,
        help="Weight of candidate years of experience vs. role requirement."
    )

    total_w = w_skill + w_nlp + w_exp
    if total_w > 0:
        recommender.skill_weight = w_skill / total_w
        recommender.nlp_weight = w_nlp / total_w
        recommender.exp_weight = w_exp / total_w

    st.markdown(
        f'<div class="weight-pill">'
        f'Normalized: Skills {int(round(recommender.skill_weight * 100))}% · '
        f'NLP {int(round(recommender.nlp_weight * 100))}% · '
        f'Exp {int(round(recommender.exp_weight * 100))}%'
        f'</div>',
        unsafe_allow_html=True
    )

    st.markdown('<div class="sidebar-section-label">Model Pipeline</div>', unsafe_allow_html=True)
    st.caption(
        "TF-IDF (1,2-gram) cosine similarity combined with canonical skill taxonomy "
        "normalization and experience-band scoring."
    )

# ----------------------------------------------------
# TOP HEADER STRIP
# ----------------------------------------------------
summary = analytics.get_summary_metrics()
st.markdown(f"""
<div class="top-header">
    <div>
        <h1 class="top-header-title">Resume Screening &amp; Role Matching</h1>
        <p class="top-header-desc">Screen candidate profiles, inspect skill coverage, and benchmark openings across the dataset.</p>
    </div>
    <div class="kpi-strip">
        <div class="kpi-pill">
            <span class="kpi-pill-label">Active Roles</span>
            <span class="kpi-pill-val">{summary['total_jobs']}</span>
        </div>
        <div class="kpi-pill">
            <span class="kpi-pill-label">Companies</span>
            <span class="kpi-pill-val">{summary['total_companies']}</span>
        </div>
        <div class="kpi-pill">
            <span class="kpi-pill-label">Avg Salary Band</span>
            <span class="kpi-pill-val">${summary['avg_min_salary'] // 1000}k–${summary['avg_max_salary'] // 1000}k</span>
        </div>
        <div class="kpi-pill">
            <span class="kpi-pill-label">Remote Share</span>
            <span class="kpi-pill-val">{summary['remote_pct']}%</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ----------------------------------------------------
# PAGE 1: JOB MATCHING
# ----------------------------------------------------
if page == "Job Matching":
    preset_choice = "Custom Candidate"
    if sample_candidates:
        preset_options = ["Custom Candidate"] + list(sample_candidates.keys())
        preset_choice = st.selectbox(
            "Load Sample Candidate Profile",
            preset_options,
            index=0
        )

    preset_data = sample_candidates.get(preset_choice, {})

    # Reset manual skill state when switching presets
    if st.session_state.get("_last_preset") != preset_choice:
        st.session_state["_last_preset"] = preset_choice
        default_skills = preset_data.get("skills", ["Python", "SQL", "Docker"])
        st.session_state["manual_skills_select"] = [s for s in default_skills if s in CANONICAL_SKILLS]

    col_input, col_filter = st.columns([1.25, 0.75], gap="medium")

    with col_input:
        with st.container(border=True):
            st.markdown('<div class="section-title">Candidate Profile</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Upload a resume, select skills manually, or paste summary text.</div>', unsafe_allow_html=True)

            input_tabs = st.tabs(["Upload Resume", "Manual Skills", "Paste Resume Text"])

            with input_tabs[0]:
                uploaded_file = st.file_uploader("Resume file (.pdf or .txt)", type=["pdf", "txt"])
                file_skills = []
                file_exp = 0
                raw_text = ""

                if uploaded_file is not None:
                    with st.spinner("Extracting skills and experience..."):
                        raw_text = parser.extract_text_from_file(uploaded_file, uploaded_file.name)
                        parsed_res = parser.parse_profile(resume_text=raw_text)
                        file_skills = parsed_res["skills"]
                        file_exp = parsed_res["experience_years"]
                        st.success(
                            f"Parsed {len(file_skills)} skills and ~{file_exp} years of experience from {uploaded_file.name}."
                        )

            with input_tabs[1]:
                selected_manual_skills = st.multiselect(
                    "Technical Skills",
                    options=CANONICAL_SKILLS,
                    key="manual_skills_select"
                )

                st.caption("Quick-add common skills")
                chip_cols = st.columns(6)
                sample_popular = ["PyTorch", "Kubernetes", "AWS", "React", "FastAPI", "Apache Spark"]
                for i, pop_skill in enumerate(sample_popular):
                    with chip_cols[i]:
                        already_added = pop_skill in selected_manual_skills
                        if st.button(
                            pop_skill if already_added else f"+ {pop_skill}",
                            key=f"chip_{pop_skill}",
                            disabled=already_added,
                            use_container_width=True
                        ):
                            st.session_state["manual_skills_select"] = selected_manual_skills + [pop_skill]
                            st.rerun()

                c_exp, c_role = st.columns([1, 1.3])
                with c_exp:
                    manual_exp = st.slider(
                        "Years of Experience",
                        min_value=0,
                        max_value=20,
                        value=preset_data.get("experience_years", 2)
                    )
                with c_role:
                    manual_target_role = st.text_input(
                        "Target Role",
                        value=preset_data.get("target_role", ""),
                        placeholder="e.g. Machine Learning Engineer"
                    )

            with input_tabs[2]:
                paste_text = st.text_area(
                    "Resume or Career Summary",
                    value=preset_data.get("resume_summary", ""),
                    height=150,
                    placeholder="Senior Machine Learning Engineer with 4 years of experience building PyTorch models and deploying on AWS with Docker and Kubernetes..."
                )
                parsed_paste = parser.parse_profile(resume_text=paste_text) if paste_text else {"skills": [], "experience_years": 0}

            if uploaded_file and file_skills:
                final_skills = file_skills
                final_exp = file_exp
                final_role = manual_target_role
                final_text = raw_text
            elif paste_text.strip():
                final_skills = sorted(list(set(parsed_paste["skills"] + selected_manual_skills)))
                final_exp = parsed_paste["experience_years"] or manual_exp
                final_role = manual_target_role
                final_text = paste_text
            else:
                final_skills = selected_manual_skills
                final_exp = manual_exp
                final_role = manual_target_role
                final_text = ""

    with col_filter:
        with st.container(border=True):
            st.markdown('<div class="section-title">Search Filters</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">Narrow results by arrangement, domain, or compensation.</div>', unsafe_allow_html=True)

            f_type = st.selectbox("Work Arrangement", ["All", "Remote", "Hybrid", "Full-time"])
            f_cat = st.selectbox(
                "Domain",
                [
                    "All", "AI & Machine Learning", "Software Engineering",
                    "Cloud & DevOps", "Data Engineering", "Cybersecurity",
                    "Product & Design", "Quality Assurance"
                ]
            )
            f_loc = st.selectbox(
                "Location",
                ["All", "Bangalore", "San Francisco", "New York", "Seattle", "Remote", "London", "Pune", "Hyderabad"]
            )
            f_salary = st.number_input("Minimum Salary ($/yr)", min_value=0, max_value=300000, value=0, step=10000)
            f_topk = st.slider("Results to Display", 3, 20, 6)

    match_clicked = st.button("Run Role Matching", type="primary", use_container_width=True)

    if match_clicked or preset_choice != "Custom Candidate":
        with st.spinner("Scoring candidate against open positions..."):
            recommendations = recommender.recommend(
                skills=final_skills,
                experience_years=final_exp,
                target_role=final_role,
                resume_text=final_text,
                filter_job_type=f_type,
                filter_location=f_loc,
                filter_category=f_cat,
                min_salary=f_salary if f_salary > 0 else None,
                top_k=f_topk
            )

        if not recommendations:
            st.warning("No matching postings found for the selected filters. Try broadening location, domain, or salary.")
        else:
            top_rec = recommendations[0]
            st.markdown(f"""
            <div class="exec-bar">
                <div>
                    <span style="color: #64748B;">Active Profile:</span>
                    <strong style="margin-left: 4px;">{len(final_skills)} skills</strong> ·
                    <strong>{final_exp} yrs experience</strong>
                    {f" · <span>Target: <strong>{final_role}</strong></span>" if final_role else ""}
                </div>
                <div>
                    <span style="color: #64748B;">Top Match:</span>
                    <strong class="mono" style="color: #0F766E; margin-left: 6px;">{top_rec['match_percentage']}%</strong>
                    <span style="color: #334155;">— {top_rec['job_title']} at {top_rec['company']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

            for idx, job in enumerate(recommendations):
                tier = job["match_tier"]
                badge_class = (
                    "badge-top" if tier == "Top Match"
                    else ("badge-strong" if tier == "Strong Match"
                    else ("badge-moderate" if tier == "Moderate Match" else "badge-gap"))
                )

                job_id = job["job_id"]
                is_saved = job_id in get_saved_jobs()
                is_compared = job_id in get_compare_jobs()

                with st.container(border=True):
                    st.markdown(f"""
                    <div class="job-header-row">
                        <div>
                            <h3 class="job-title">{job['job_title']} <span class="job-company">· {job['company']}</span></h3>
                            <div class="job-meta">
                                <span class="job-meta-item">{job['location']}</span>
                                <span class="job-meta-item">· {job['job_type']}</span>
                                <span class="job-meta-item">· {job['experience_level']} ({job['min_experience_years']}+ yrs)</span>
                                <span class="job-meta-item mono">· ${job['salary_min']:,}–${job['salary_max']:,}</span>
                            </div>
                        </div>
                        <span class="match-badge {badge_class}">{job['match_percentage']}% · {tier}</span>
                    </div>
                    <div class="reason-callout">{job['recommendation_reason']}</div>
                    """, unsafe_allow_html=True)

                    sk_col1, sk_col2 = st.columns(2, gap="medium")
                    with sk_col1:
                        st.markdown('<div class="skill-group-label">Matched Skills</div>', unsafe_allow_html=True)
                        if job["matched_skills"]:
                            st.markdown(render_skill_pills(job["matched_skills"], "skill-matched"), unsafe_allow_html=True)
                        else:
                            st.caption("No required skills matched yet.")

                    with sk_col2:
                        st.markdown('<div class="skill-group-label">Missing Required Skills</div>', unsafe_allow_html=True)
                        if job["missing_skills"]:
                            st.markdown(render_skill_pills(job["missing_skills"], "skill-missing"), unsafe_allow_html=True)
                        else:
                            st.markdown('<span class="skill-tag skill-matched">All required skills met</span>', unsafe_allow_html=True)

                    st.markdown(
                        f'<div class="diag-strip">'
                        f'<span>Skill Score: <strong>{job["skill_score"]}%</strong></span>'
                        f'<span>NLP Similarity: <strong>{job["nlp_score"]}%</strong></span>'
                        f'<span>Experience Fit: <strong>{job["exp_score"]}%</strong></span>'
                        f'<span>ID: {job_id}</span>'
                        f'</div>',
                        unsafe_allow_html=True
                    )

                    btn_c1, btn_c2, btn_c3 = st.columns([1, 1, 3])
                    with btn_c1:
                        save_label = "Saved" if is_saved else "Save Role"
                        if st.button(save_label, key=f"save_{job_id}_{idx}", use_container_width=True, type="secondary"):
                            if is_saved:
                                get_saved_jobs().discard(job_id)
                            else:
                                get_saved_jobs().add(job_id)
                            st.rerun()

                    with btn_c2:
                        comp_label = "In Comparison" if is_compared else "+ Compare"
                        if st.button(comp_label, key=f"comp_{job_id}_{idx}", use_container_width=True, type="secondary"):
                            if is_compared:
                                get_compare_jobs().discard(job_id)
                            else:
                                if len(get_compare_jobs()) >= 3:
                                    st.warning("You can compare up to 3 roles at once.")
                                else:
                                    get_compare_jobs().add(job_id)
                            st.rerun()

                    with st.expander("View Full Job Description"):
                        st.write(job["job_description"])

            # Export Report
            report_text = "ROLEMATCH — CAREER RECOMMENDATION REPORT\n"
            report_text += f"Generated: {pd.Timestamp.now().strftime('%Y-%m-%d')}\n"
            report_text += f"Candidate Skills: {', '.join(final_skills)}\n"
            report_text += f"Experience: {final_exp} Years\n\n"
            report_text += "TOP MATCHED ROLES:\n"
            for j in recommendations:
                report_text += f"- {j['job_title']} at {j['company']} ({j['match_percentage']}% Match)\n"
                report_text += f"  Location: {j['location']} | Salary: ${j['salary_min']:,} - ${j['salary_max']:,}\n"
                report_text += f"  Matched: {', '.join(j['matched_skills'])}\n"
                report_text += f"  Missing: {', '.join(j['missing_skills'])}\n\n"

            st.download_button(
                label="Download Match Report (.txt)",
                data=report_text,
                file_name="rolematch_report.txt",
                mime="text/plain"
            )

# ----------------------------------------------------
# PAGE 2: SKILL RADAR & GAP PLAN
# ----------------------------------------------------
elif page == "Skill Radar & Gap Plan":
    st.markdown('<div class="section-title">Competency Radar &amp; Skill Gap Plan</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Benchmark your technical coverage against market requirements for a target role.</div>', unsafe_allow_html=True)

    col_r1, col_r2 = st.columns([1, 1], gap="medium")

    with col_r1:
        with st.container(border=True):
            target_role = st.selectbox(
                "Target Role",
                [
                    "Machine Learning Engineer", "Senior ML Engineer", "Data Scientist",
                    "Full Stack Developer", "Backend Software Engineer", "DevOps Engineer",
                    "Data Engineer", "Cloud Infrastructure Architect", "Cybersecurity Analyst",
                    "Product Manager - Technical", "QA Automation Engineer"
                ]
            )

            candidate_skills = st.multiselect(
                "Current Technical Skills",
                options=CANONICAL_SKILLS,
                default=["Python", "SQL", "Docker", "Git", "Scikit-Learn"]
            )

            gap_data = recommender.analyze_skill_gap(candidate_skills, target_role)
            m1, m2 = st.columns(2)
            m1.metric("Postings Sampled", f"{gap_data['jobs_analyzed']}")
            m2.metric("Market Coverage", f"{gap_data['market_coverage_percentage']}%")

    with col_r2:
        with st.container(border=True):
            st.markdown('<div class="section-title">Competency Balance</div>', unsafe_allow_html=True)
            radar_df = analytics.get_competency_radar(candidate_skills)

            fig_radar = go.Figure()
            fig_radar.add_trace(go.Scatterpolar(
                r=radar_df["Proficiency"].tolist() + [radar_df["Proficiency"].iloc[0]],
                theta=radar_df["Domain"].tolist() + [radar_df["Domain"].iloc[0]],
                fill="toself",
                fillcolor="rgba(15, 118, 110, 0.16)",
                line=dict(color="#0F766E", width=2),
                name="Proficiency"
            ))
            fig_radar.update_layout(
                polar=dict(
                    bgcolor="rgba(0,0,0,0)",
                    radialaxis=dict(
                        visible=True,
                        range=[0, 100],
                        tickfont=dict(size=9, color="#64748B"),
                        gridcolor="#E2E8F0",
                        linecolor="#E2E8F0",
                    ),
                    angularaxis=dict(
                        tickfont=dict(size=11, color="#334155"),
                        gridcolor="#E2E8F0",
                        linecolor="#E2E8F0",
                    )
                ),
                showlegend=False,
            )
            apply_plotly_theme(fig_radar, height=300)
            st.plotly_chart(fig_radar, use_container_width=True)

    col_g1, col_g2 = st.columns([1, 1], gap="medium")

    with col_g1:
        with st.container(border=True):
            st.markdown('<div class="section-title">Covered Skills</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="section-caption">Skills you hold that appear in {target_role} postings.</div>', unsafe_allow_html=True)
            if gap_data["possessed_skills"]:
                for s in gap_data["possessed_skills"]:
                    st.markdown(
                        f'<div class="possessed-row">'
                        f'<span><strong>{s["skill"]}</strong></span>'
                        f'<span class="possessed-pct">{s["demand_percentage"]}% of postings</span>'
                        f'</div>',
                        unsafe_allow_html=True
                    )
            else:
                st.info("None of your selected skills appear in the top requirements for this role.")

    with col_g2:
        with st.container(border=True):
            st.markdown('<div class="section-title">Prioritized Learning Roadmap</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-caption">High-impact missing skills ordered by market demand.</div>', unsafe_allow_html=True)
            missing_skills_list = [s["skill"] for s in gap_data["top_missing_skills"]]

            if missing_skills_list:
                curated_path = analytics.get_curated_learning_path(missing_skills_list)
                for item in curated_path:
                    st.markdown(f"""
                    <div class="roadmap-item">
                        <div class="roadmap-head">
                            <span class="roadmap-skill">{item['skill']}</span>
                            <span class="roadmap-domain">{item['badge']}</span>
                        </div>
                        <div class="roadmap-meta">
                            Est. Study Time: <strong>{item['est_time']}</strong> · Difficulty: <strong>{item['difficulty']}</strong>
                        </div>
                        <div class="roadmap-resource">Recommended: {item['resource']}</div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.success("You already cover 100% of the core skills requested for this target role.")

# ----------------------------------------------------
# PAGE 3: SAVED SHORTLIST
# ----------------------------------------------------
elif page.startswith("Saved Shortlist"):
    st.markdown('<div class="section-title">Saved Shortlist</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Bookmarked roles from your matching sessions.</div>', unsafe_allow_html=True)

    saved_ids = list(get_saved_jobs())

    if not saved_ids:
        with st.container(border=True):
            st.info("Your shortlist is empty. Click 'Save Role' on any recommendation card in Job Matching to bookmark it here.")
    else:
        df_saved = recommender.df[recommender.df["job_id"].isin(saved_ids)]

        for _, job in df_saved.iterrows():
            skills_list = [s.strip() for s in str(job["required_skills_clean"]).split(",") if s.strip()]
            with st.container(border=True):
                st.markdown(f"""
                <div class="job-header-row">
                    <div>
                        <h3 class="job-title">{job['job_title']} <span class="job-company">· {job['company']}</span></h3>
                        <div class="job-meta">
                            <span>{job['location']}</span>
                            <span>· {job['job_type']}</span>
                            <span>· {job['experience_level']} ({job['min_experience_years']}+ yrs)</span>
                        </div>
                    </div>
                    <span class="match-badge badge-top">${job['salary_min']:,}–${job['salary_max']:,}</span>
                </div>
                """, unsafe_allow_html=True)

                st.markdown(render_skill_pills(skills_list, "skill-neutral"), unsafe_allow_html=True)

                if st.button("Remove from Shortlist", key=f"rm_{job['job_id']}"):
                    get_saved_jobs().discard(job["job_id"])
                    st.rerun()

# ----------------------------------------------------
# PAGE 4: COMPARE ROLES
# ----------------------------------------------------
elif page.startswith("Compare Roles"):
    st.markdown('<div class="section-title">Side-by-Side Role Comparison</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Compare up to 3 shortlisted roles across compensation, seniority, and required skills.</div>', unsafe_allow_html=True)

    comp_ids = list(get_compare_jobs())

    if not comp_ids:
        with st.container(border=True):
            st.info("No roles selected for comparison. Click '+ Compare' on any card in Job Matching.")
    else:
        df_comp = recommender.df[recommender.df["job_id"].isin(comp_ids)]
        cols = st.columns(len(df_comp), gap="medium")

        for idx, (_, job) in enumerate(df_comp.iterrows()):
            skills_list = [s.strip() for s in str(job["required_skills_clean"]).split(",") if s.strip()]
            with cols[idx]:
                with st.container(border=True):
                    st.markdown(f"""
                    <h3 class="job-title" style="margin-bottom: 2px;">{job['job_title']}</h3>
                    <div style="font-size: 0.9rem; font-weight: 600; color: #0F766E; margin-bottom: 12px;">{job['company']}</div>
                    <div class="kv-row"><span class="kv-label">Salary</span><span class="kv-val mono">${job['salary_min']:,}–${job['salary_max']:,}</span></div>
                    <div class="kv-row"><span class="kv-label">Location</span><span class="kv-val">{job['location']}</span></div>
                    <div class="kv-row"><span class="kv-label">Arrangement</span><span class="kv-val">{job['job_type']}</span></div>
                    <div class="kv-row"><span class="kv-label">Seniority</span><span class="kv-val">{job['experience_level']} ({job['min_experience_years']}+ yrs)</span></div>
                    <div class="kv-row" style="border-bottom: none; margin-bottom: 10px;"><span class="kv-label">Domain</span><span class="kv-val">{job['category']}</span></div>
                    <div class="skill-group-label">Core Skills</div>
                    """, unsafe_allow_html=True)

                    st.markdown(render_skill_pills(skills_list, "skill-neutral"), unsafe_allow_html=True)

                    if st.button("Remove", key=f"comp_rm_{job['job_id']}", use_container_width=True):
                        get_compare_jobs().discard(job["job_id"])
                        st.rerun()

# ----------------------------------------------------
# PAGE 5: MARKET ANALYTICS
# ----------------------------------------------------
elif page == "Market Analytics":
    st.markdown('<div class="section-title">Market Analytics</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Skill demand, compensation bands, and workplace distribution across the dataset.</div>', unsafe_allow_html=True)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Active Postings", summary["total_jobs"])
    c2.metric("Companies", summary["total_companies"])
    c3.metric("Avg Max Salary", f"${summary['avg_max_salary']:,}")
    c4.metric("Remote Share", f"{summary['remote_pct']}%")

    chart_c1, chart_c2 = st.columns(2, gap="medium")

    with chart_c1:
        with st.container(border=True):
            st.markdown('<div class="section-title">Top In-Demand Skills</div>', unsafe_allow_html=True)
            selected_cat = st.selectbox(
                "Domain Filter",
                [
                    "All", "AI & Machine Learning", "Software Engineering",
                    "Cloud & DevOps", "Data Engineering", "Cybersecurity",
                    "Product & Design", "Quality Assurance"
                ],
                label_visibility="collapsed"
            )
            top_skills_df = analytics.get_top_skills(category=selected_cat, top_n=10)

            fig_skills = px.bar(
                top_skills_df,
                x="Job Postings",
                y="Skill",
                orientation="h",
                text="Job Postings",
                color_discrete_sequence=["#0F766E"]
            )
            fig_skills.update_traces(textposition="outside", cliponaxis=False)
            fig_skills.update_layout(yaxis=dict(autorange="reversed"), xaxis_title="", yaxis_title="")
            apply_plotly_theme(fig_skills, height=340)
            st.plotly_chart(fig_skills, use_container_width=True)

    with chart_c2:
        with st.container(border=True):
            st.markdown('<div class="section-title">Salary Range by Domain</div>', unsafe_allow_html=True)
            cat_salary = analytics.get_salary_by_category()
            fig_salary = px.bar(
                cat_salary,
                x="category",
                y=["Average_Min_Salary", "Average_Max_Salary"],
                barmode="group",
                labels={"value": "Salary ($/yr)", "category": "", "variable": ""},
                color_discrete_sequence=["#94A3B8", "#0F766E"]
            )
            fig_salary.update_layout(
                xaxis_tickangle=-25,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            apply_plotly_theme(fig_salary, height=382)
            st.plotly_chart(fig_salary, use_container_width=True)

    chart_c3, chart_c4 = st.columns(2, gap="medium")

    with chart_c3:
        with st.container(border=True):
            st.markdown('<div class="section-title">Workplace Arrangement</div>', unsafe_allow_html=True)
            work_df = analytics.get_job_type_distribution()
            fig_donut = px.pie(
                work_df,
                names="Job Type",
                values="Count",
                hole=0.52,
                color_discrete_sequence=["#0F766E", "#334155", "#94A3B8"]
            )
            fig_donut.update_layout(
                legend=dict(orientation="h", yanchor="bottom", y=-0.15, xanchor="center", x=0.5)
            )
            apply_plotly_theme(fig_donut, height=320)
            st.plotly_chart(fig_donut, use_container_width=True)

    with chart_c4:
        with st.container(border=True):
            st.markdown('<div class="section-title">Salary Progression by Seniority</div>', unsafe_allow_html=True)
            exp_salary = analytics.get_salary_by_experience()
            fig_exp = px.line(
                exp_salary,
                x="experience_level",
                y="Average_Max_Salary",
                markers=True,
                line_shape="spline",
                labels={"experience_level": "", "Average_Max_Salary": "Avg Max Salary ($/yr)"}
            )
            fig_exp.update_traces(line=dict(color="#0F766E", width=2.5), marker=dict(size=8, color="#0F172A"))
            apply_plotly_theme(fig_exp, height=320)
            st.plotly_chart(fig_exp, use_container_width=True)

# ----------------------------------------------------
# PAGE 6: JOB EXPLORER
# ----------------------------------------------------
elif page == "Job Explorer":
    st.markdown('<div class="section-title">Job Database Explorer</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Search and filter all cleaned postings in the dataset.</div>', unsafe_allow_html=True)

    df_jobs = recommender.df

    with st.container(border=True):
        col_s1, col_s2, col_s3 = st.columns([2, 1, 1])
        with col_s1:
            search_query = st.text_input("Search Role, Company, or Skill", placeholder="e.g. PyTorch, Stripe, Backend...")
        with col_s2:
            exp_filter = st.multiselect(
                "Seniority",
                options=df_jobs["experience_level"].unique().tolist(),
                default=df_jobs["experience_level"].unique().tolist()
            )
        with col_s3:
            type_filter = st.multiselect(
                "Arrangement",
                options=df_jobs["job_type"].unique().tolist(),
                default=df_jobs["job_type"].unique().tolist()
            )

    filtered = df_jobs[
        df_jobs["experience_level"].isin(exp_filter) &
        df_jobs["job_type"].isin(type_filter)
    ]

    if search_query.strip():
        q = search_query.lower()
        filtered = filtered[
            filtered["job_title"].str.lower().str.contains(q) |
            filtered["company"].str.lower().str.contains(q) |
            filtered["required_skills_clean"].str.lower().str.contains(q)
        ]

    st.caption(f"Showing {len(filtered)} of {len(df_jobs)} postings")

    display_cols = [
        "job_id", "job_title", "company", "category", "location",
        "job_type", "experience_level", "salary_min", "salary_max", "required_skills_clean"
    ]
    st.dataframe(
        filtered[display_cols],
        use_container_width=True,
        hide_index=True,
        column_config={
            "job_id": "ID",
            "job_title": "Role",
            "company": "Company",
            "category": "Domain",
            "location": "Location",
            "job_type": "Type",
            "experience_level": "Level",
            "salary_min": st.column_config.NumberColumn("Min Salary", format="$%d"),
            "salary_max": st.column_config.NumberColumn("Max Salary", format="$%d"),
            "required_skills_clean": "Required Skills",
        }
    )
