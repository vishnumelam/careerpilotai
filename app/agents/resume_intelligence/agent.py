from app.schemas.career import CandidateProfile
from app.services.llm.providers import generate

SYSTEM = """You are CareerPilot's Resume Intelligence Agent.
Extract only information supported by the supplied resume. Never invent facts, dates,
technologies, achievements, employers, degrees, metrics, or personal attributes.
Return CandidateProfile. Scores are heuristic 0-100 scores, not official ATS scores."""


def run(resume_text):
    result, provider, fallback, reason = generate(
        SYSTEM,
        "Analyze this resume and produce a CandidateProfile.\n\nRESUME:\n"
        + resume_text[:18000],
        CandidateProfile,
    )
    return result, provider, fallback, reason
