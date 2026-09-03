from app.agents.orchestrator.graph import build_graph
from app.schemas.career import CareerPilotReport,CandidateProfile,JobMatch,SkillGapPlan,CareerRecommendation,InterviewPlan

def run_workflow(resume_text,job_description):
    if len(resume_text.strip())<50: raise ValueError("Resume text is too short.")
    if len(job_description.strip())<50: raise ValueError("Job description is too short.")
    s=build_graph().invoke({"resume_text":resume_text,"job_description":job_description,
                             "execution_trace":["LangGraph workflow started"]})
    return CareerPilotReport(
        candidate=CandidateProfile.model_validate(s["candidate"]),
        job_match=JobMatch.model_validate(s["job_match"]),
        skill_gap=SkillGapPlan.model_validate(s["skill_gap"]) if s.get("skill_gap") else None,
        career_recommendation=CareerRecommendation.model_validate(s["career_recommendation"]) if s.get("career_recommendation") else None,
        interview_plan=InterviewPlan.model_validate(s["interview_plan"]),
        provider=s.get("provider","Unknown"),fallback_used=s.get("fallback_used",False),
        execution_trace=s.get("execution_trace",[]))
