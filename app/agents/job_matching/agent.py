from app.schemas.career import CandidateProfile, JobMatch
from app.services.llm.providers import generate

SYSTEM = """You are CareerPilot's Job Matching Agent.
Compare candidate evidence with the job description. Do not invent qualifications.
Use heuristic thresholds: below 60 = Not a priority; 60-75 = Skill gap / consider;
above 75 = Strong match. These are not official ATS standards."""
def run(candidate,job):
    user=f"CANDIDATE:\n{candidate.model_dump_json(indent=2)}\n\nJOB DESCRIPTION:\n{job}"
    return generate(SYSTEM,user,JobMatch)
