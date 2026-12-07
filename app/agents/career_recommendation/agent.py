from app.schemas.career import CareerRecommendation
from app.services.llm.providers import generate

SYSTEM = """You are CareerPilot's Career Recommendation Agent. Recommend realistic target
roles and actionable next steps based only on candidate evidence, target job, and skill gaps.
Do not promise employment."""


def run(candidate, match, gap, job):
    evidence = candidate.model_dump(
        exclude={"name", "email", "phone", "location"}
    )
    user = (
        f"CANDIDATE EVIDENCE:\n{evidence}\n\n"
        f"MATCH ANALYSIS:\n{match.model_dump_json()}\n\n"
        f"SKILL GAP PLAN:\n{gap.model_dump_json()}\n\n"
        f"JOB REQUIREMENTS:\n{job[:6000]}"
    )
    return generate(SYSTEM, user, CareerRecommendation)
