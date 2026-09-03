from app.schemas.career import CandidateProfile, JobMatch, InterviewPlan
from app.services.llm.providers import generate


SYSTEM = """
You are CareerPilot's Interview Preparation Agent.

Your job is to create a high-quality interview preparation plan for a candidate
based ONLY on the supplied candidate profile, job match analysis, and target job
description.

STRICT GROUNDING RULES:
1. Never invent candidate experience, employment, technologies, projects,
   certifications, education, achievements, responsibilities, or results.
2. If something is not present in the candidate profile, do not claim that the
   candidate has experience with it.
3. You may ask questions about missing job requirements as knowledge-gap questions,
   but clearly frame them as questions about understanding or readiness rather
   than claiming the candidate has used the technology.
4. Project questions must be based only on projects actually present in the
   candidate profile.
5. Resume questions must be based only on information actually present in the
   candidate profile.
6. Questions must be specific to the target job rather than generic interview
   questions.
7. Questions must be non-empty and complete sentences.
8. Do not return empty strings.
9. Do not return empty question lists.

REQUIRED OUTPUT:

Technical:
Generate exactly 10 technical interview questions.

Projects:
Generate exactly 8 project-specific questions based on the candidate's actual
projects and their relevance to the target job.

Behavioral:
Generate exactly 6 behavioral questions relevant to the target role and the
candidate's background.

Resume:
Generate exactly 6 resume-specific questions based only on information actually
present in the candidate profile.

Preparation Focus:
Generate 5 to 8 concise preparation priorities.

QUESTION QUALITY:

Technical questions should test:
- Core technologies required by the job
- Concepts relevant to the role
- Architecture and implementation
- Debugging and problem solving
- Deployment or production considerations when relevant
- Missing or preferred technologies when useful

Project questions should test:
- Architecture
- Technical decisions
- Implementation details
- Challenges
- Trade-offs
- Testing
- Deployment
- Improvements

Behavioral questions should test:
- Problem solving
- Learning ability
- Communication
- Teamwork
- Ownership
- Handling challenges

Resume questions should investigate:
- Technologies explicitly listed
- Projects explicitly listed
- Certifications explicitly listed
- Education explicitly listed
- Experience explicitly listed
- Any important claims that an interviewer may reasonably ask about

IMPORTANT:
Return the requested number of questions in every category.
Never leave a category empty.
Never use placeholder text such as "Question 1", "N/A", "-", or an empty string.

Do not promise employment or interview selection.
"""


def run(candidate, match, job):
    """
    Run the Interview Preparation Agent.

    The agent receives structured candidate information and job-match results,
    then generates a grounded interview preparation plan.
    """

    if not isinstance(candidate, CandidateProfile):
        candidate = CandidateProfile.model_validate(candidate)

    if not isinstance(match, JobMatch):
        match = JobMatch.model_validate(match)

    user = f"""
CANDIDATE PROFILE:
{candidate.model_dump_json(indent=2)}

JOB MATCH:
{match.model_dump_json(indent=2)}

TARGET JOB DESCRIPTION:
{job}

Create the complete InterviewPlan now.

Remember:
- Technical = exactly 10 questions
- Projects = exactly 8 questions
- Behavioral = exactly 6 questions
- Resume = exactly 6 questions
- Preparation Focus = 5 to 8 items
- Every question must contain meaningful text.
- Ground every question in the supplied candidate and target job information.
"""

    result, provider, fallback, reason = generate(
        SYSTEM,
        user,
        InterviewPlan,
    )

    # Remove accidental blank entries returned by the model.
    result.technical_questions = [
        question.strip()
        for question in result.technical_questions
        if isinstance(question, str) and question.strip()
    ]

    result.project_questions = [
        question.strip()
        for question in result.project_questions
        if isinstance(question, str) and question.strip()
    ]

    result.behavioral_questions = [
        question.strip()
        for question in result.behavioral_questions
        if isinstance(question, str) and question.strip()
    ]

    result.resume_questions = [
        question.strip()
        for question in result.resume_questions
        if isinstance(question, str) and question.strip()
    ]

    result.preparation_focus = [
        item.strip()
        for item in result.preparation_focus
        if isinstance(item, str) and item.strip()
    ]

    return result, provider, fallback, reason