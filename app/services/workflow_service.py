from app.agents.orchestrator.graph import build_graph
from app.core.config import get_settings
from app.schemas.career import (
    CareerPilotReport,
    CandidateProfile,
    JobMatch,
    SkillGapPlan,
    CareerRecommendation,
    InterviewPlan,
)


def run_workflow(resume_text, job_description):
    settings = get_settings()
    resume_text = resume_text.strip()[: settings.max_resume_chars]
    job_description = job_description.strip()[: settings.max_job_description_chars]

    if len(resume_text) < 50:
        raise ValueError("Resume text is too short.")
    if len(job_description) < 50:
        raise ValueError("Job description is too short.")

    state = build_graph().invoke(
        {
            "resume_text": resume_text,
            "job_description": job_description,
            "execution_trace": ["LangGraph workflow started"],
        }
    )

    return CareerPilotReport(
        candidate=CandidateProfile.model_validate(state["candidate"]),
        job_match=JobMatch.model_validate(state["job_match"]),
        skill_gap=(
            SkillGapPlan.model_validate(state["skill_gap"])
            if state.get("skill_gap") else None
        ),
        career_recommendation=(
            CareerRecommendation.model_validate(state["career_recommendation"])
            if state.get("career_recommendation") else None
        ),
        interview_plan=InterviewPlan.model_validate(state["interview_plan"]),
        provider=state.get("provider", "Unknown"),
        fallback_used=state.get("fallback_used", False),
        execution_trace=state.get("execution_trace", []),
    )
