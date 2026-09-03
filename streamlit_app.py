import json,uuid
import streamlit as st
from app.core.logging_config import configure_logging
configure_logging()
from app.database.database import SessionLocal,init_db
from app.services.resume_ingestion import ingest
from app.services.workflow_service import run_workflow

init_db()
st.set_page_config(page_title="CareerPilot AI V1",page_icon="🚀",layout="wide")
if "user_id" not in st.session_state: st.session_state.user_id=str(uuid.uuid4())
if "report" not in st.session_state: st.session_state.report=None

st.title("🚀 CareerPilot AI V1")
st.caption("Real multi-agent career intelligence orchestrated by LangGraph.")
with st.sidebar:
    st.header("Agents")
    st.write("1. Resume Intelligence")
    st.write("2. Job Matching")
    st.write("3. Skill Gap (conditional)")
    st.write("4. Career Recommendation")
    st.write("5. Interview")

resume=st.file_uploader("📄 Upload Resume PDF",type=["pdf"])
job=st.text_area("💼 Paste Job Description",height=280)
if resume and job and st.button("🚀 Run CareerPilot",type="primary",use_container_width=True):
    db=SessionLocal()
    try:
        with st.status("Running LangGraph multi-agent workflow...", expanded=True):
            ing = ingest(resume, st.session_state.user_id, db)

            report = run_workflow(ing["text"], job)

            for event in report.execution_trace:
             st.write("✓ " + event)

            st.session_state.report = report
    except Exception as exc:
        st.error(f"Workflow failed: {exc}")
    finally: db.close()

r=st.session_state.report
if r:
    st.divider()
    a,b,c=st.columns(3)
    a.metric("Match Score",f"{r.job_match.overall_score:.0f}/100")
    b.metric("Resume Score",f"{r.candidate.resume_quality_score:.0f}/100")
    c.metric("LLM",r.provider)
    st.subheader("Decision")
    st.info(r.job_match.recommendation)
    st.write(r.job_match.explanation)
    x,y=st.columns(2)
    with x:
        st.subheader("Matched Skills")
        for v in r.job_match.matched_skills: st.write("• "+v)
    with y:
        st.subheader("Missing Skills")
        for v in r.job_match.missing_skills: st.write("• "+v)
    if r.skill_gap:
        st.subheader("Skill Gap Plan")
        for v in r.skill_gap.priority_skills: st.write("Priority: "+v)
        for v in r.skill_gap.learning_plan: st.write("• "+v)
        st.subheader("Portfolio Projects")
        for v in r.skill_gap.portfolio_projects: st.write("• "+v)
    if r.career_recommendation:
        st.subheader("Career Recommendation")
        st.write("Best fit:",r.career_recommendation.best_fit_role or "Not determined")
        st.write(r.career_recommendation.rationale)
        for v in r.career_recommendation.next_actions: st.write("• "+v)
    st.subheader("Interview Preparation")
    for title,items in [("Technical",r.interview_plan.technical_questions),
                        ("Projects",r.interview_plan.project_questions),
                        ("Behavioral",r.interview_plan.behavioral_questions),
                        ("Resume",r.interview_plan.resume_questions)]:
        with st.expander(title):
            for i,q in enumerate(items,1): st.write(f"{i}. {q}")
    st.subheader("Agent Execution Trace")
    for e in r.execution_trace: st.success("✓ "+e)
    st.download_button("⬇️ Download JSON",json.dumps(r.model_dump(),indent=2,ensure_ascii=False),
                       "careerpilot_report.json","application/json")
else:
    st.info("Upload a resume and paste a job description to start.")
