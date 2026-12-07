from app.schemas.career import CandidateProfile, JobMatch
from app.services.llm.providers import generate

SYSTEM = """You are CareerPilot's Job Matching Agent.
Compare candidate evidence with the job description. Do not invent qualifications.
Use heuristic thresholds: below 60 = Not a priority; 60-75 = Skill gap / consider;
above 75 = Strong match. These are not official ATS standards."""


def run(candidate, job):
    # Contact details are not needed for matching; exclude them from provider prompts.
    evidence = candidate.model_dump(
        exclude={"name", "email", "phone", "location"}
    )
    user = (
        f"CANDIDATE EVIDENCE:\n{evidence}\n\n"
        f"JOB DESCRIPTION:\n{job[:6000]}"
    )
    return generate(SYSTEM, user, JobMatch)
