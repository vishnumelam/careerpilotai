import json
import uuid

import streamlit as st

from app.core.logging_config import configure_logging

configure_logging()

from app.database.database import SessionLocal, init_db
from app.services.resume_ingestion import ingest
from app.services.workflow_service import run_workflow


# ============================================================
# INITIALIZATION
# ============================================================

init_db()

st.set_page_config(
    page_title="CareerPilot AI",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

if "user_id" not in st.session_state:
    st.session_state.user_id = str(uuid.uuid4())

if "report" not in st.session_state:
    st.session_state.report = None

if "analysis_count" not in st.session_state:
    st.session_state.analysis_count = 0


# ============================================================
# PREMIUM DESIGN SYSTEM
# ============================================================

st.markdown(
    """
<style>

/* ============================================================
   GLOBAL
   ============================================================ */

.stApp {
    background:
        radial-gradient(
            circle at 5% 0%,
            rgba(99, 102, 241, 0.16),
            transparent 24%
        ),
        radial-gradient(
            circle at 95% 5%,
            rgba(168, 85, 247, 0.13),
            transparent 25%
        ),
        radial-gradient(
            circle at 50% 100%,
            rgba(6, 182, 212, 0.08),
            transparent 30%
        ),
        #07090f;
}

.block-container {
    max-width: 1450px;
    padding-top: 1.5rem;
    padding-bottom: 5rem;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

header {
    background: transparent !important;
}


/* ============================================================
   SIDEBAR
   ============================================================ */

[data-testid="stSidebar"] {
    background:
        linear-gradient(
            180deg,
            #0a0d15 0%,
            #080a10 100%
        );

    border-right: 1px solid rgba(255,255,255,0.07);
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #f8fafc;
}

.sidebar-agent {
    padding: 10px 12px;
    margin: 6px 0;
    border-radius: 12px;
    background: rgba(255,255,255,0.025);
    border: 1px solid rgba(255,255,255,0.05);
    transition: all 0.25s ease;
}

.sidebar-agent:hover {
    transform: translateX(4px);
    background: rgba(99,102,241,0.08);
    border-color: rgba(129,140,248,0.20);
}

.sidebar-number {
    display: inline-flex;
    width: 25px;
    height: 25px;
    align-items: center;
    justify-content: center;
    margin-right: 7px;
    border-radius: 50%;
    background: rgba(99,102,241,0.13);
    color: #a5b4fc;
    font-size: 11px;
    font-weight: 800;
}


/* ============================================================
   HERO
   ============================================================ */

.hero-card {
    position: relative;
    overflow: hidden;

    padding: 48px 45px;

    border-radius: 30px;

    border: 1px solid rgba(255,255,255,0.08);

    background:
        linear-gradient(
            135deg,
            rgba(20,25,40,0.95),
            rgba(9,12,20,0.94)
        );

    box-shadow:
        0 30px 90px rgba(0,0,0,0.40),
        inset 0 1px 0 rgba(255,255,255,0.05);

    animation: heroEnter 0.8s ease-out;
}

.hero-card::before {
    content: "";

    position: absolute;

    width: 430px;
    height: 430px;

    right: -150px;
    top: -230px;

    border-radius: 50%;

    background: rgba(99,102,241,0.18);

    filter: blur(80px);

    animation: floatingGlow 7s ease-in-out infinite;
}

.hero-card::after {
    content: "";

    position: absolute;

    width: 300px;
    height: 300px;

    left: 38%;
    bottom: -250px;

    border-radius: 50%;

    background: rgba(6,182,212,0.11);

    filter: blur(70px);

    animation: floatingGlow 9s ease-in-out infinite reverse;
}

.hero-content {
    position: relative;
    z-index: 2;
}

.hero-badge {
    display: inline-block;

    padding: 7px 12px;

    border-radius: 999px;

    background: rgba(99,102,241,0.10);

    border: 1px solid rgba(129,140,248,0.22);

    color: #c7d2fe;

    font-size: 10px;

    font-weight: 800;

    letter-spacing: 1.5px;
}

.hero-card h1 {
    margin: 18px 0 0 0;

    font-size: clamp(42px, 6vw, 72px);

    line-height: 0.98;

    letter-spacing: -4px;

    font-weight: 800;

    background:
        linear-gradient(
            100deg,
            #ffffff,
            #c7d2fe,
            #a78bfa,
            #67e8f9,
            #ffffff
        );

    background-size: 300% auto;

    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;

    animation: titleFlow 7s linear infinite;
}

.hero-description {
    max-width: 760px;

    margin-top: 20px;

    color: #94a3b8;

    font-size: 15px;

    line-height: 1.75;
}

.hero-pills {
    display: flex;

    flex-wrap: wrap;

    gap: 8px;

    margin-top: 22px;
}

.hero-pill {
    display: inline-block;

    padding: 7px 10px;

    border-radius: 9px;

    background: rgba(255,255,255,0.035);

    border: 1px solid rgba(255,255,255,0.065);

    color: #aeb9ca;

    font-size: 10px;
}


/* ============================================================
   SECTION HEADINGS
   ============================================================ */

.section-kicker {
    margin-top: 32px;

    color: #818cf8;

    font-size: 9px;

    font-weight: 800;

    letter-spacing: 1.8px;
}

.section-title {
    margin-top: 5px;

    color: #f8fafc;

    font-size: 25px;

    font-weight: 750;

    letter-spacing: -0.7px;
}

.section-description {
    margin-top: 5px;

    color: #64748b;

    font-size: 11px;
}


/* ============================================================
   INPUT AREA
   ============================================================ */

.input-card {
    padding: 22px;

    border-radius: 21px;

    background:
        linear-gradient(
            145deg,
            rgba(255,255,255,0.045),
            rgba(255,255,255,0.018)
        );

    border: 1px solid rgba(255,255,255,0.065);

    transition: all 0.3s ease;
}

.input-card:hover {
    transform: translateY(-3px);

    border-color: rgba(129,140,248,0.25);

    box-shadow:
        0 18px 45px rgba(0,0,0,0.22);
}

.input-heading {
    color: #e2e8f0;

    font-size: 14px;

    font-weight: 750;
}

.input-caption {
    margin-top: 5px;

    color: #64748b;

    font-size: 10px;

    line-height: 1.5;
}


/* ============================================================
   FILE UPLOADER
   ============================================================ */

[data-testid="stFileUploaderDropzone"] {
    min-height: 145px;

    margin-top: 13px;

    border-radius: 16px !important;

    background:
        linear-gradient(
            145deg,
            rgba(99,102,241,0.06),
            rgba(255,255,255,0.015)
        ) !important;

    border: 1px dashed rgba(129,140,248,0.30) !important;

    transition: all 0.3s ease;
}

[data-testid="stFileUploaderDropzone"]:hover {
    background: rgba(99,102,241,0.08) !important;

    border-color: rgba(129,140,248,0.55) !important;

    transform: translateY(-2px);
}


/* ============================================================
   TEXT AREA
   ============================================================ */

textarea {
    background: rgba(0,0,0,0.20) !important;

    color: #e2e8f0 !important;

    border: 1px solid rgba(255,255,255,0.08) !important;

    border-radius: 15px !important;
}

textarea:focus {
    border-color: rgba(129,140,248,0.40) !important;

    box-shadow:
        0 0 0 1px rgba(129,140,248,0.12) !important;
}


/* ============================================================
   PRIMARY BUTTON
   ============================================================ */

.stButton > button[kind="primary"] {
    min-height: 52px;

    border-radius: 14px !important;

    background:
        linear-gradient(
            100deg,
            #4f46e5,
            #7c3aed,
            #0891b2,
            #4f46e5
        ) !important;

    background-size: 300% auto !important;

    border: 1px solid rgba(165,180,252,0.30) !important;

    color: white !important;

    font-size: 13px !important;

    font-weight: 800 !important;

    box-shadow:
        0 12px 35px rgba(79,70,229,0.25) !important;

    transition: all 0.3s ease !important;

    animation: buttonGradient 6s linear infinite;
}

.stButton > button[kind="primary"]:hover {
    transform: translateY(-3px);

    box-shadow:
        0 18px 50px rgba(99,102,241,0.35) !important;
}


/* ============================================================
   PIPELINE
   ============================================================ */

.pipeline-card {
    padding: 22px;

    margin-top: 15px;

    border-radius: 22px;

    background: rgba(255,255,255,0.022);

    border: 1px solid rgba(255,255,255,0.065);

    overflow-x: auto;
}

.pipeline-step {
    text-align: center;

    padding: 15px 8px;

    border-radius: 15px;

    background: rgba(255,255,255,0.025);

    border: 1px solid rgba(255,255,255,0.055);

    transition: all 0.25s ease;
}

.pipeline-step:hover {
    transform: translateY(-4px);

    background: rgba(99,102,241,0.07);

    border-color: rgba(129,140,248,0.25);
}

.pipeline-icon {
    font-size: 22px;
}

.pipeline-name {
    margin-top: 7px;

    color: #dbe4f0;

    font-size: 10px;

    font-weight: 750;
}

.pipeline-state {
    margin-top: 5px;

    color: #4ade80;

    font-size: 8px;

    font-weight: 800;

    letter-spacing: 0.7px;
}


/* ============================================================
   SCORE CARD
   ============================================================ */

.score-card {
    min-height: 330px;

    padding: 30px;

    border-radius: 25px;

    background:
        radial-gradient(
            circle at 50% 45%,
            rgba(99,102,241,0.10),
            transparent 50%
        ),
        rgba(255,255,255,0.025);

    border: 1px solid rgba(255,255,255,0.07);

    display: flex;

    flex-direction: column;

    align-items: center;

    justify-content: center;

    box-shadow:
        0 22px 65px rgba(0,0,0,0.25);
}

.score-ring {
    width: 210px;

    height: 210px;

    border-radius: 50%;

    display: flex;

    align-items: center;

    justify-content: center;

    background:
        conic-gradient(
            #6366f1 calc(var(--score) * 1%),
            rgba(255,255,255,0.055) 0
        );

    box-shadow:
        0 0 75px rgba(99,102,241,0.20);

    animation: ringIn 1.1s ease-out;
}

.score-inner {
    width: 176px;

    height: 176px;

    border-radius: 50%;

    background: #090c14;

    display: flex;

    flex-direction: column;

    align-items: center;

    justify-content: center;

    border: 1px solid rgba(255,255,255,0.06);
}

.score-number {
    color: #ffffff;

    font-size: 45px;

    line-height: 1;

    font-weight: 800;

    letter-spacing: -2px;
}

.score-max {
    margin-top: 6px;

    color: #64748b;

    font-size: 9px;

    letter-spacing: 1px;
}

.score-caption {
    margin-top: 15px;

    color: #818cf8;

    font-size: 9px;

    font-weight: 800;

    letter-spacing: 1.3px;
}


/* ============================================================
   DECISION
   ============================================================ */

.decision-card {
    min-height: 330px;

    padding: 30px;

    border-radius: 25px;

    background:
        linear-gradient(
            145deg,
            rgba(255,255,255,0.045),
            rgba(255,255,255,0.018)
        );

    border: 1px solid rgba(255,255,255,0.07);
}

.decision-label {
    color: #818cf8;

    font-size: 9px;

    font-weight: 800;

    letter-spacing: 1.5px;
}

.decision-title {
    margin-top: 15px;

    color: #f8fafc;

    font-size: 30px;

    font-weight: 800;

    letter-spacing: -1px;
}

.decision-text {
    margin-top: 15px;

    color: #94a3b8;

    font-size: 12px;

    line-height: 1.75;
}


/* ============================================================
   METRICS
   ============================================================ */

.metric-card {
    padding: 19px;

    border-radius: 18px;

    background: rgba(255,255,255,0.025);

    border: 1px solid rgba(255,255,255,0.06);

    transition: all 0.25s ease;
}

.metric-card:hover {
    transform: translateY(-4px);

    border-color: rgba(129,140,248,0.24);
}

.metric-label {
    color: #64748b;

    font-size: 8px;

    font-weight: 800;

    letter-spacing: 1.2px;
}

.metric-number {
    margin-top: 8px;

    color: #f8fafc;

    font-size: 27px;

    font-weight: 800;
}

.metric-caption {
    margin-top: 4px;

    color: #64748b;

    font-size: 9px;
}


/* ============================================================
   BREAKDOWN
   ============================================================ */

.breakdown-card {
    padding: 23px;

    border-radius: 22px;

    background: rgba(255,255,255,0.025);

    border: 1px solid rgba(255,255,255,0.06);
}

.breakdown-row {
    margin-bottom: 18px;
}

.breakdown-header {
    display: flex;

    justify-content: space-between;

    color: #cbd5e1;

    font-size: 10px;

    font-weight: 650;

    margin-bottom: 7px;
}

.breakdown-value {
    color: #a5b4fc;

    font-weight: 800;
}

.breakdown-track {
    height: 7px;

    border-radius: 999px;

    overflow: hidden;

    background: rgba(255,255,255,0.06);
}

.breakdown-fill {
    height: 100%;

    border-radius: 999px;

    background:
        linear-gradient(
            90deg,
            #4f46e5,
            #8b5cf6,
            #06b6d4
        );

    animation: progressIn 1.1s ease-out;
}


/* ============================================================
   SKILLS
   ============================================================ */

.skill-card {
    padding: 23px;

    border-radius: 22px;

    background: rgba(255,255,255,0.025);

    border: 1px solid rgba(255,255,255,0.06);
}

.skill-card-title {
    color: #f1f5f9;

    font-size: 14px;

    font-weight: 750;
}

.skill-card-caption {
    margin-top: 5px;

    color: #64748b;

    font-size: 9px;
}

.skill-chip {
    display: inline-block;

    padding: 7px 10px;

    margin: 5px 4px 0 0;

    border-radius: 999px;

    font-size: 9px;

    font-weight: 700;
}

.skill-match {
    color: #86efac;

    background: rgba(16,185,129,0.07);

    border: 1px solid rgba(16,185,129,0.18);
}

.skill-missing {
    color: #fca5a5;

    background: rgba(239,68,68,0.07);

    border: 1px solid rgba(239,68,68,0.18);
}


/* ============================================================
   CONTENT PANELS
   ============================================================ */

.content-card {
    padding: 23px;

    margin-top: 14px;

    border-radius: 21px;

    background:
        linear-gradient(
            145deg,
            rgba(255,255,255,0.04),
            rgba(255,255,255,0.017)
        );

    border: 1px solid rgba(255,255,255,0.06);

    transition: all 0.25s ease;
}

.content-card:hover {
    border-color: rgba(129,140,248,0.18);
}

.content-title {
    color: #f1f5f9;

    font-size: 14px;

    font-weight: 750;
}

.content-caption {
    margin-top: 5px;

    color: #64748b;

    font-size: 9px;
}

.action-row {
    padding: 11px 13px;

    margin-top: 8px;

    border-radius: 11px;

    background: rgba(255,255,255,0.025);

    border: 1px solid rgba(255,255,255,0.045);

    color: #aeb8c8;

    font-size: 10px;

    line-height: 1.55;
}


/* ============================================================
   TABS
   ============================================================ */

.stTabs [data-baseweb="tab-list"] {
    gap: 7px;

    background: transparent;
}

.stTabs [data-baseweb="tab"] {
    min-height: 40px;

    padding: 0 15px;

    border-radius: 11px;

    background: rgba(255,255,255,0.025);

    border: 1px solid rgba(255,255,255,0.05);

    color: #64748b;
}

.stTabs [aria-selected="true"] {
    color: #c7d2fe !important;

    background: rgba(99,102,241,0.10) !important;

    border-color: rgba(129,140,248,0.22) !important;
}


/* ============================================================
   EXPANDERS
   ============================================================ */

[data-testid="stExpander"] {
    border-radius: 14px !important;

    border: 1px solid rgba(255,255,255,0.06) !important;

    background: rgba(255,255,255,0.018) !important;
}


/* ============================================================
   DOWNLOAD BUTTON
   ============================================================ */

.stDownloadButton > button {
    border-radius: 13px !important;

    background: rgba(255,255,255,0.035) !important;

    border: 1px solid rgba(255,255,255,0.08) !important;

    color: #cbd5e1 !important;

    transition: all 0.25s ease !important;
}

.stDownloadButton > button:hover {
    transform: translateY(-2px);

    border-color: rgba(129,140,248,0.25) !important;

    background: rgba(99,102,241,0.08) !important;
}


/* ============================================================
   ANIMATIONS
   ============================================================ */

@keyframes heroEnter {

    from {
        opacity: 0;
        transform: translateY(18px);
    }

    to {
        opacity: 1;
        transform: translateY(0);
    }

}

@keyframes floatingGlow {

    0%,
    100% {
        transform: translate(0, 0);
    }

    50% {
        transform: translate(-25px, 25px);
    }

}

@keyframes titleFlow {

    0% {
        background-position: 0% center;
    }

    100% {
        background-position: 300% center;
    }

}

@keyframes buttonGradient {

    0% {
        background-position: 0% center;
    }

    100% {
        background-position: 300% center;
    }

}

@keyframes ringIn {

    from {
        opacity: 0;
        transform: scale(0.75) rotate(-30deg);
    }

    to {
        opacity: 1;
        transform: scale(1) rotate(0);
    }

}

@keyframes progressIn {

    from {
        width: 0;
    }

}


/* ============================================================
   MOBILE
   ============================================================ */

@media (max-width: 850px) {

    .hero-card {
        padding: 35px 25px;
    }

    .hero-card h1 {
        font-size: 45px;
        letter-spacing: -2.5px;
    }

    .score-ring {
        width: 180px;
        height: 180px;
    }

    .score-inner {
        width: 150px;
        height: 150px;
    }

}

</style>
""",
    unsafe_allow_html=True,
)


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## 🚀 CareerPilot AI")
    st.caption("V1 · Multi-Agent Career Intelligence")

    st.divider()

    st.markdown("### 🧠 Agent Pipeline")

    sidebar_agents = [
        ("01", "📄", "Resume Intelligence"),
        ("02", "🎯", "Job Matching"),
        ("03", "🧩", "Skill Gap"),
        ("04", "🧭", "Career Recommendation"),
        ("05", "🎤", "Interview"),
    ]

    for number, icon, name in sidebar_agents:

        st.markdown(
            f"""
<div class="sidebar-agent">
    <span class="sidebar-number">{number}</span>
    {icon} <b>{name}</b>
</div>
""",
            unsafe_allow_html=True,
        )

    st.divider()

    st.markdown("### ⚙️ System")

    st.caption("⚡ LangGraph orchestration")
    st.caption("🧠 Groq + Gemini fallback")
    st.caption("📐 Pydantic structured outputs")
    st.caption("🔎 FAISS semantic search")
    st.caption("🗄️ SQLite persistence")
    st.caption("🎯 Deterministic scoring")

    st.divider()

    st.caption(
        f"Analyses this session: {st.session_state.analysis_count}"
    )

    if st.session_state.report:

        if st.button(
            "🗑️ Clear Current Analysis",
            use_container_width=True,
        ):

            st.session_state.report = None

            st.rerun()


# ============================================================
# TOP BAR
# ============================================================

top_left, top_right = st.columns(
    [4, 1],
    vertical_alignment="center",
)

with top_left:

    st.markdown(
        """
### ✦ CareerPilot AI
<small style="color:#64748b;">AI Career Intelligence Workspace · V1</small>
""",
        unsafe_allow_html=True,
    )

with top_right:

    st.success("● SYSTEM ONLINE")


# ============================================================
# HERO
# ============================================================

st.markdown(
    """
<div class="hero-card">

<div class="hero-content">

<div class="hero-badge">
✦ MULTI-AGENT CAREER INTELLIGENCE
</div>

<h1>
Navigate your<br>
career with AI.
</h1>

<div class="hero-description">
CareerPilot analyzes your resume against a target role,
explains your compatibility, identifies the skills holding
you back, recommends your career direction, and prepares
you for the interview through a real LangGraph multi-agent workflow.
</div>

<div class="hero-pills">

<span class="hero-pill">🧠 Multi-Agent AI</span>
<span class="hero-pill">⚡ LangGraph</span>
<span class="hero-pill">🎯 Explainable Matching</span>
<span class="hero-pill">🔄 Groq + Gemini</span>
<span class="hero-pill">🧪 Testable Architecture</span>

</div>

</div>

</div>
""",
    unsafe_allow_html=True,
)


# ============================================================
# ANALYSIS WORKSPACE
# ============================================================

st.markdown(
    """
<div class="section-kicker">CAREER ANALYSIS</div>
<div class="section-title">Give CareerPilot your target.</div>
<div class="section-description">
Upload your resume and provide the job description you want to pursue.
</div>
""",
    unsafe_allow_html=True,
)


left_input, right_input = st.columns(
    [0.9, 1.1],
    gap="large",
)


with left_input:

    st.markdown(
        """
<div class="input-card">

<div class="input-heading">
📄 Resume Intelligence
</div>

<div class="input-caption">
Upload your latest PDF resume. CareerPilot will extract
structured candidate evidence before matching.
</div>

</div>
""",
        unsafe_allow_html=True,
    )

    resume = st.file_uploader(
        "Resume PDF",
        type=["pdf"],
        label_visibility="collapsed",
    )


with right_input:

    st.markdown(
        """
<div class="input-card">

<div class="input-heading">
🎯 Target Job Description
</div>

<div class="input-caption">
Paste the complete job description. CareerPilot will extract
requirements and calculate an explainable match.
</div>

</div>
""",
        unsafe_allow_html=True,
    )

    job = st.text_area(
        "Job Description",
        height=190,
        placeholder=(
            "Paste the complete target job description here...\n\n"
            "Include responsibilities, required skills, preferred "
            "skills, education and experience requirements."
        ),
        label_visibility="collapsed",
    )


st.markdown("<br>", unsafe_allow_html=True)


ready = bool(resume and job.strip())


if ready:

    run_clicked = st.button(
        "✦  ANALYZE MY CAREER",
        type="primary",
        use_container_width=True,
    )

else:

    run_clicked = False

    st.info(
        "↑ Upload a resume and paste a target job description to activate CareerPilot."
    )


# ============================================================
# WORKFLOW
# ============================================================

if run_clicked:

    db = SessionLocal()

    try:

        with st.status(
            "⚡ CareerPilot intelligence engine running...",
            expanded=True,
        ) as status:

            st.write("📄 Reading resume...")

            ing = ingest(
                resume,
                st.session_state.user_id,
                db,
            )

            st.write("🧠 Activating LangGraph agents...")

            report = run_workflow(
                ing["text"],
                job,
            )

            for event in report.execution_trace:

                st.write(
                    "✓ " + event
                )

            status.update(
                label="✦ Career intelligence generated",
                state="complete",
                expanded=False,
            )

            st.session_state.report = report

            st.session_state.analysis_count += 1

        st.toast(
            "CareerPilot analysis completed!",
            icon="🚀",
        )

        st.rerun()

    except Exception as exc:

        st.error(
            f"CareerPilot workflow failed: {exc}"
        )

    finally:

        db.close()


# ============================================================
# RESULTS
# ============================================================

report = st.session_state.report


if report:

    r = report

    st.divider()


    # ========================================================
    # PIPELINE
    # ========================================================

    st.markdown(
        """
<div class="section-kicker">WORKFLOW</div>
<div class="section-title">Agent intelligence pipeline</div>
<div class="section-description">
The execution path selected by LangGraph for this analysis.
</div>
""",
        unsafe_allow_html=True,
    )


    pipeline = [
        ("📄", "Resume", "ANALYZED"),
        ("🎯", "Job Match", "SCORED"),
    ]


    if r.skill_gap:
        pipeline.append(
            ("🧩", "Skill Gap", "ANALYZED")
        )


    if r.career_recommendation:
        pipeline.append(
            ("🧭", "Career Path", "GENERATED")
        )


    pipeline.append(
        ("🎤", "Interview", "PREPARED")
    )


    pipeline_columns = st.columns(
        len(pipeline),
        gap="small",
    )


    for column, (
        icon,
        name,
        state,
    ) in zip(
        pipeline_columns,
        pipeline,
    ):

        with column:

            st.markdown(
                f"""
<div class="pipeline-card">

<div class="pipeline-step">

<div class="pipeline-icon">
{icon}
</div>

<div class="pipeline-name">
{name}
</div>

<div class="pipeline-state">
● {state}
</div>

</div>

</div>
""",
                unsafe_allow_html=True,
            )


    # ========================================================
    # METRICS
    # ========================================================

    match_score = float(
        r.job_match.overall_score
    )

    resume_score = float(
        r.candidate.resume_quality_score
    )

    matched_count = len(
        r.job_match.matched_skills
    )

    missing_count = len(
        r.job_match.missing_skills
    )


    st.markdown(
        """
<div class="section-kicker">CAREER SIGNALS</div>
<div class="section-title">Your analysis at a glance.</div>
""",
        unsafe_allow_html=True,
    )


    metric_columns = st.columns(
        4,
        gap="medium",
    )


    metric_data = [
        (
            metric_columns[0],
            "MATCH SCORE",
            f"{match_score:.2f}",
            "JD compatibility",
        ),
        (
            metric_columns[1],
            "RESUME SCORE",
            f"{resume_score:.0f}",
            "Resume quality",
        ),
        (
            metric_columns[2],
            "MATCHED SKILLS",
            str(matched_count),
            "Requirements supported",
        ),
        (
            metric_columns[3],
            "SKILL GAPS",
            str(missing_count),
            "Requirements to improve",
        ),
    ]


    for column, label, value, caption in metric_data:

        with column:

            st.markdown(
                f"""
<div class="metric-card">

<div class="metric-label">
{label}
</div>

<div class="metric-number">
{value}
</div>

<div class="metric-caption">
{caption}
</div>

</div>
""",
                unsafe_allow_html=True,
            )


    # ========================================================
    # MATCH INTELLIGENCE
    # ========================================================

    st.markdown(
        """
<div class="section-kicker">MATCH INTELLIGENCE</div>
<div class="section-title">How strong is your fit?</div>
""",
        unsafe_allow_html=True,
    )


    score_column, decision_column = st.columns(
        [0.8, 1.2],
        gap="large",
    )


    with score_column:

        st.markdown(
            f"""
<div class="score-card">

<div
class="score-ring"
style="--score:{match_score:.2f};"
>

<div class="score-inner">

<div class="score-number">
{match_score:.1f}
</div>

<div class="score-max">
OUT OF 100
</div>

</div>

</div>

<div class="score-caption">
DETERMINISTIC MATCH SCORE
</div>

</div>
""",
            unsafe_allow_html=True,
        )


    with decision_column:

        st.markdown(
            f"""
<div class="decision-card">

<div class="decision-label">
CAREERPILOT DECISION
</div>

<div class="decision-title">
{r.job_match.recommendation}
</div>

<div class="decision-text">
{r.job_match.explanation}
</div>

</div>
""",
            unsafe_allow_html=True,
        )


    # ========================================================
    # SCORE BREAKDOWN
    # ========================================================

    st.markdown(
        """
<div class="section-kicker">EXPLAINABLE SCORING</div>
<div class="section-title">Why this score?</div>
<div class="section-description">
The final score is calculated using deterministic weighted components.
</div>
""",
        unsafe_allow_html=True,
    )


    breakdown = [
        (
            "Required Skills",
            float(
                r.job_match.required_skills_score
            ),
            40.0,
        ),
        (
            "Experience Alignment",
            float(
                r.job_match.experience_alignment_score
            ),
            25.0,
        ),
        (
            "Project Relevance",
            float(
                r.job_match.project_relevance_score
            ),
            15.0,
        ),
        (
            "Education Alignment",
            float(
                r.job_match.education_alignment_score
            ),
            10.0,
        ),
        (
            "Preferred Skills",
            float(
                r.job_match.preferred_skills_score
            ),
            10.0,
        ),
    ]


    breakdown_left, breakdown_right = st.columns(
        2,
        gap="large",
    )


    for index, (
        label,
        value,
        maximum,
    ) in enumerate(breakdown):

        percentage = (
            value / maximum * 100
            if maximum
            else 0
        )


        breakdown_html = f"""
<div class="breakdown-row">

<div class="breakdown-header">

<span>
{label}
</span>

<span class="breakdown-value">
{value:.2f} / {maximum:.0f}
</span>

</div>

<div class="breakdown-track">

<div
class="breakdown-fill"
style="width:{percentage:.2f}%"
></div>

</div>

</div>
"""


        if index < 3:

            with breakdown_left:

                st.markdown(
                    breakdown_html,
                    unsafe_allow_html=True,
                )

        else:

            with breakdown_right:

                st.markdown(
                    breakdown_html,
                    unsafe_allow_html=True,
                )


    # ========================================================
    # SKILL INTELLIGENCE
    # ========================================================

    st.markdown(
        """
<div class="section-kicker">SKILL INTELLIGENCE</div>
<div class="section-title">What you have vs. what's missing.</div>
""",
        unsafe_allow_html=True,
    )


    skill_left, skill_right = st.columns(
        2,
        gap="large",
    )


    with skill_left:

        st.markdown(
            """
<div class="skill-card">

<div class="skill-card-title">
🟢 Matched Skills
</div>

<div class="skill-card-caption">
Skills supported by candidate evidence.
</div>

</div>
""",
            unsafe_allow_html=True,
        )


        if r.job_match.matched_skills:

            matched_html = ""

            for skill in r.job_match.matched_skills:

                matched_html += (
                    f"""
<span class="skill-chip skill-match">
✓ {skill}
</span>
"""
                )


            st.markdown(
                matched_html,
                unsafe_allow_html=True,
            )

        else:

            st.caption(
                "No matched skills detected."
            )


    with skill_right:

        st.markdown(
            """
<div class="skill-card">

<div class="skill-card-title">
🔴 Missing Skills
</div>

<div class="skill-card-caption">
Requirements not found in candidate evidence.
</div>

</div>
""",
            unsafe_allow_html=True,
        )


        if r.job_match.missing_skills:

            missing_html = ""

            for skill in r.job_match.missing_skills:

                missing_html += (
                    f"""
<span class="skill-chip skill-missing">
! {skill}
</span>
"""
                )


            st.markdown(
                missing_html,
                unsafe_allow_html=True,
            )

        else:

            st.success(
                "No significant skill gaps detected."
            )


    # ========================================================
    # SKILL GAP PLAN
    # ========================================================

    if r.skill_gap:

        st.markdown(
            """
<div class="section-kicker">ACTION PLAN</div>
<div class="section-title">
Turn your gaps into progress.
</div>
<div class="section-description">
Practical actions generated from the detected role gaps.
</div>
""",
            unsafe_allow_html=True,
        )


        gap_left, gap_right = st.columns(
            2,
            gap="large",
        )


        with gap_left:

            st.markdown(
                """
<div class="content-card">

<div class="content-title">
🔥 Priority Skills
</div>

<div class="content-caption">
Skills to address first.
</div>

</div>
""",
                unsafe_allow_html=True,
            )


            for skill in r.skill_gap.priority_skills:

                st.markdown(
                    f"""
<div class="action-row">
🔥 {skill}
</div>
""",
                    unsafe_allow_html=True,
                )


            st.markdown(
                """
<div class="content-card">

<div class="content-title">
⚡ Quick Wins
</div>

</div>
""",
                unsafe_allow_html=True,
            )


            for item in r.skill_gap.quick_wins:

                st.markdown(
                    f"""
<div class="action-row">
⚡ {item}
</div>
""",
                    unsafe_allow_html=True,
                )


        with gap_right:

            st.markdown(
                """
<div class="content-card">

<div class="content-title">
📚 Learning Plan
</div>

</div>
""",
                unsafe_allow_html=True,
            )


            for item in r.skill_gap.learning_plan:

                st.markdown(
                    f"""
<div class="action-row">
📚 {item}
</div>
""",
                    unsafe_allow_html=True,
                )


            st.markdown(
                """
<div class="content-card">

<div class="content-title">
🛠️ Portfolio Projects
</div>

</div>
""",
                unsafe_allow_html=True,
            )


            for item in r.skill_gap.portfolio_projects:

                st.markdown(
                    f"""
<div class="action-row">
🛠️ {item}
</div>
""",
                    unsafe_allow_html=True,
                )


    # ========================================================
    # CAREER RECOMMENDATION
    # ========================================================

    if r.career_recommendation:

        cr = r.career_recommendation

        st.markdown(
            """
<div class="section-kicker">CAREER DIRECTION</div>
<div class="section-title">
Where should you go next?
</div>
""",
            unsafe_allow_html=True,
        )


        st.markdown(
            f"""
<div class="content-card">

<div class="content-caption">
BEST FIT ROLE
</div>

<div style="
margin-top:8px;
font-size:30px;
font-weight:800;
color:#f8fafc;
">
{cr.best_fit_role or "Not determined"}
</div>

<div style="
margin-top:13px;
color:#94a3b8;
font-size:12px;
line-height:1.75;
">
{cr.rationale}
</div>

</div>
""",
            unsafe_allow_html=True,
        )


        if cr.target_roles:

            st.markdown(
                "#### 🎯 Target Role Options"
            )

            role_columns = st.columns(
                min(
                    3,
                    len(
                        cr.target_roles
                    ),
                )
            )


            for index, role in enumerate(
                cr.target_roles
            ):

                with role_columns[
                    index % len(role_columns)
                ]:

                    st.info(
                        role
                    )


        if cr.next_actions:

            with st.expander(
                "🚀 Recommended next actions",
                expanded=True,
            ):

                for action in cr.next_actions:

                    st.write(
                        "→ " + action
                    )


    # ========================================================
    # INTERVIEW LAB
    # ========================================================

    st.markdown(
        """
<div class="section-kicker">INTERVIEW LAB</div>
<div class="section-title">
Prepare before they ask.
</div>
<div class="section-description">
Questions generated from your role, resume and project evidence.
</div>
""",
        unsafe_allow_html=True,
    )


    interview_tabs = st.tabs(
        [
            "💻 Technical",
            "🛠️ Projects",
            "🧠 Behavioral",
            "📄 Resume",
        ]
    )


    interview_data = [
        (
            interview_tabs[0],
            r.interview_plan.technical_questions,
        ),
        (
            interview_tabs[1],
            r.interview_plan.project_questions,
        ),
        (
            interview_tabs[2],
            r.interview_plan.behavioral_questions,
        ),
        (
            interview_tabs[3],
            r.interview_plan.resume_questions,
        ),
    ]


    for tab, questions in interview_data:

        with tab:

            if not questions:

                st.info(
                    "No questions generated."
                )

                continue


            for index, question in enumerate(
                questions,
                1,
            ):

                with st.expander(
                    f"{index:02d} · Interview Question",
                    expanded=False,
                ):

                    st.write(
                        question
                    )


    # ========================================================
    # PREPARATION FOCUS
    # ========================================================

    if r.interview_plan.preparation_focus:

        st.markdown(
            """
<div class="section-kicker">PREPARATION</div>
<div class="section-title">
Where to spend your time.
</div>
""",
            unsafe_allow_html=True,
        )


        focus_columns = st.columns(
            min(
                3,
                len(
                    r.interview_plan.preparation_focus
                ),
            )
        )


        for index, focus in enumerate(
            r.interview_plan.preparation_focus
        ):

            with focus_columns[
                index % len(focus_columns)
            ]:

                st.markdown(
                    f"""
<div class="content-card">

<div style="
font-size:20px;
">
🎯
</div>

<div style="
margin-top:8px;
color:#cbd5e1;
font-size:11px;
line-height:1.6;
">
{focus}
</div>

</div>
""",
                    unsafe_allow_html=True,
                )


    # ========================================================
    # EXECUTION TRACE
    # ========================================================

    st.markdown(
        """
<div class="section-kicker">OBSERVABILITY</div>
<div class="section-title">
LangGraph execution trace.
</div>
""",
        unsafe_allow_html=True,
    )


    with st.expander(
        "🔍 View agent execution details",
        expanded=False,
    ):

        for index, event in enumerate(
            r.execution_trace,
            1,
        ):

            st.write(
                f"{index:02d}  ✓  {event}"
            )


    # ========================================================
    # AI RUNTIME
    # ========================================================

    st.markdown(
        """
<div class="section-kicker">SYSTEM</div>
<div class="section-title">
AI runtime.
</div>
""",
        unsafe_allow_html=True,
    )


    runtime_columns = st.columns(3)


    with runtime_columns[0]:

        st.metric(
            "LLM Provider",
            r.provider,
        )


    with runtime_columns[1]:

        st.metric(
            "Fallback Used",
            "Yes" if r.fallback_used else "No",
        )


    with runtime_columns[2]:

        st.metric(
            "Execution Steps",
            len(
                r.execution_trace
            ),
        )


    fallback_reason = getattr(r, "fallback_reason", None)

    if fallback_reason: 

        st.warning(
            f"Fallback reason: {fallback_reason}"
        )


    # ========================================================
    # EXPORT
    # ========================================================

    st.divider()

    st.download_button(
        "⬇️ Export Complete CareerPilot Report",
        json.dumps(
            r.model_dump(),
            indent=2,
            ensure_ascii=False,
        ),
        "careerpilot_report.json",
        "application/json",
        use_container_width=True,
    )


    st.markdown(
        """
<div style="
text-align:center;
margin-top:40px;
padding-top:22px;
border-top:1px solid rgba(255,255,255,0.06);
color:#475569;
font-size:9px;
letter-spacing:0.6px;
">
✦ CareerPilot AI V1
&nbsp;·&nbsp;
LangGraph
&nbsp;·&nbsp;
Groq
&nbsp;·&nbsp;
Ollama
&nbsp;·&nbsp;
FAISS
&nbsp;·&nbsp;
SQLite
</div>
""",
        unsafe_allow_html=True,
    )


# ============================================================
# EMPTY STATE
# ============================================================

else:

    st.markdown(
        """
<div style="
margin-top:45px;
padding:55px 30px;
text-align:center;
border-radius:26px;
border:1px dashed rgba(129,140,248,0.20);
background:
radial-gradient(
circle at 50% 0%,
rgba(99,102,241,0.08),
transparent 55%
),
rgba(255,255,255,0.018);
">

<div style="
font-size:45px;
">
✦
</div>

<div style="
margin-top:15px;
color:#f1f5f9;
font-size:23px;
font-weight:800;
">
Your career intelligence starts here.
</div>

<div style="
max-width:650px;
margin:12px auto 0;
color:#64748b;
font-size:11px;
line-height:1.75;
">
Upload your resume and paste a target job description.
CareerPilot will orchestrate specialized AI agents to analyze
your fit, explain the score, identify skill gaps, recommend
your career direction and prepare you for the interview.
</div>

</div>
""",
        unsafe_allow_html=True,
    )