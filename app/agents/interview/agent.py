from app.schemas.career import CandidateProfile, JobMatch, InterviewPlan
from app.services.llm.providers import generate


SYSTEM = """Create a grounded interview preparation plan for the supplied candidate and target role.
Never invent candidate experience, projects, qualifications or achievements. Frame missing
requirements as knowledge-gap questions, not claimed experience. Questions must be specific,
clear, non-empty and based only on the supplied evidence.

Return exactly:
- 10 technical questions
- 8 project-specific questions based on actual projects
- 6 behavioral questions
- 6 resume-specific questions
- 5 to 8 concise preparation priorities

Cover technical concepts, architecture, implementation, debugging, deployment, project
trade-offs, teamwork, ownership, learning and resume claims. Do not promise employment."""


def run(candidate, match, job):
    if not isinstance(candidate, CandidateProfile):
        candidate = CandidateProfile.model_validate(candidate)
    if not isinstance(match, JobMatch):
        match = JobMatch.model_validate(match)

    # Contact details do not help generate interview questions. Removing them
    # reduces prompt size and avoids sending unnecessary personal data.
    candidate_evidence = candidate.model_dump(
        exclude={"name", "email", "phone", "location"}
    )
    user = (
        f"CANDIDATE EVIDENCE:\n{candidate_evidence}\n\n"
        f"JOB MATCH:\n{match.model_dump_json()}\n\n"
        f"TARGET JOB DESCRIPTION:\n{job[:6000]}\n\n"
        "Return the complete InterviewPlan with all requested categories."
    )

    result, provider, fallback, reason = generate(
        SYSTEM, user, InterviewPlan
    )

    for field in (
        "technical_questions",
        "project_questions",
        "behavioral_questions",
        "resume_questions",
        "preparation_focus",
    ):
        values = getattr(result, field)
        setattr(
            result,
            field,
            [
                value.strip()
                for value in values
                if isinstance(value, str) and value.strip()
            ],
        )

    return result, provider, fallback, reason
