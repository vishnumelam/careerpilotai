from app.schemas.career import CareerRecommendation
from app.services.llm.providers import generate
SYSTEM = """You are CareerPilot's Career Recommendation Agent. Recommend realistic target
roles and actionable next steps based only on candidate evidence, target job, and skill gaps.
Do not promise employment."""
def run(candidate,match,gap,job):
    user=f"CANDIDATE:\n{candidate.model_dump_json(indent=2)}\n\nMATCH:\n{match.model_dump_json(indent=2)}\n\nSKILL GAP:\n{gap.model_dump_json(indent=2)}\n\nJOB:\n{job}"
    return generate(SYSTEM,user,CareerRecommendation)
