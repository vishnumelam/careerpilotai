from app.schemas.career import CandidateProfile, JobMatch, SkillGapPlan
from app.services.llm.providers import generate

SYSTEM = """You are CareerPilot's Skill Gap Agent. Identify practical, role-relevant gaps
between the candidate and target job. Prioritize high-impact gaps and create a realistic
learning and portfolio plan. Do not invent candidate facts."""


def run(candidate, match, job):
    evidence = candidate.model_dump(
        exclude={"name", "email", "phone", "location"}
    )
    user = (
        f"CANDIDATE EVIDENCE:\n{evidence}\n\n"
        f"MATCH ANALYSIS:\n{match.model_dump_json()}\n\n"
        f"JOB REQUIREMENTS:\n{job[:6000]}"
    )
    return generate(SYSTEM, user, SkillGapPlan)
