from app.schemas.career import CandidateProfile, JobMatch, SkillGapPlan
from app.services.llm.providers import generate
SYSTEM = """You are CareerPilot's Skill Gap Agent. Identify practical, role-relevant gaps
between the candidate and target job. Prioritize high-impact gaps and create a realistic
learning and portfolio plan. Do not invent candidate facts."""
def run(candidate,match,job):
    user=f"CANDIDATE:\n{candidate.model_dump_json(indent=2)}\n\nMATCH:\n{match.model_dump_json(indent=2)}\n\nJOB:\n{job}"
    return generate(SYSTEM,user,SkillGapPlan)
