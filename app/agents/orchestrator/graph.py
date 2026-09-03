from langgraph.graph import StateGraph, END

from app.schemas.career import CandidateProfile, JobMatch, SkillGapPlan

from app.agents.resume_intelligence.agent import run as resume_agent
from app.agents.job_matching.agent import run as match_agent
from app.agents.skill_gap.agent import run as gap_agent
from app.agents.career_recommendation.agent import run as career_agent
from app.agents.interview.agent import run as interview_agent

from .state import CareerPilotState


def trace(state, event):
    """Append an execution event to the workflow trace."""
    return [*state.get("execution_trace", []), event]


def build_graph():
    """Build and compile the CareerPilot multi-agent LangGraph workflow."""

    g = StateGraph(CareerPilotState)

    # ------------------------------------------------------------------
    # 1. Resume Intelligence Agent
    # ------------------------------------------------------------------
    def resume_node(s):
        result, provider, fallback, reason = resume_agent(
            s["resume_text"]
        )

        return {
            "candidate": result.model_dump(),
            "provider": provider,
            "fallback_used": fallback,
            "fallback_reason": reason,
            "execution_trace": trace(
                s,
                f"Resume Intelligence Agent completed ({provider})"
            ),
        }

    # ------------------------------------------------------------------
    # 2. Job Matching Agent
    # ------------------------------------------------------------------
    def match_node(s):
        candidate = CandidateProfile.model_validate(
            s["candidate"]
        )

        result, provider, fallback, reason = match_agent(
            candidate,
            s["job_description"],
        )

        return {
            "job_match": result.model_dump(),
            "provider": provider,
            "fallback_used": (
                s.get("fallback_used", False) or fallback
            ),
            "fallback_reason": (
                reason or s.get("fallback_reason")
            ),
            "execution_trace": trace(
                s,
                f"Job Matching Agent completed ({provider})"
            ),
        }

    # ------------------------------------------------------------------
    # 3. Conditional Router
    # ------------------------------------------------------------------
    def route(s):
        """
        Route the workflow based on the Job Matching score.

        < 60  -> Low Match
        60-75 -> Skill Gap
        > 75  -> Strong Match
        """

        score = float(
            s["job_match"]["overall_score"]
        )

        if score < 60:
            return "low_match"

        if score <= 75:
            return "skill_gap"

        return "strong_match"

    # ------------------------------------------------------------------
    # 4. Low Match Route
    # ------------------------------------------------------------------
    def low_match_node(s):
        score = float(
            s["job_match"]["overall_score"]
        )

        return {
            "execution_trace": trace(
                s,
                f"Conditional Router → LOW MATCH ({score:.0f}/100)"
            )
        }

    # ------------------------------------------------------------------
    # 5. Strong Match Route
    # ------------------------------------------------------------------
    def strong_match_node(s):
        score = float(
            s["job_match"]["overall_score"]
        )

        return {
            "execution_trace": trace(
                s,
                f"Conditional Router → STRONG MATCH ({score:.0f}/100)"
            )
        }

    # ------------------------------------------------------------------
    # 6. Skill Gap Agent
    # ------------------------------------------------------------------
    def gap_node(s):
        candidate = CandidateProfile.model_validate(
            s["candidate"]
        )

        match = JobMatch.model_validate(
            s["job_match"]
        )

        result, provider, fallback, reason = gap_agent(
            candidate,
            match,
            s["job_description"],
        )

        return {
            "skill_gap": result.model_dump(),
            "provider": provider,
            "fallback_used": (
                s.get("fallback_used", False) or fallback
            ),
            "fallback_reason": (
                reason or s.get("fallback_reason")
            ),
            "execution_trace": trace(
                s,
                f"Skill Gap Agent completed ({provider})"
            ),
        }

    # ------------------------------------------------------------------
    # 7. Career Recommendation Agent
    # ------------------------------------------------------------------
    def career_node(s):
        candidate = CandidateProfile.model_validate(
            s["candidate"]
        )

        match = JobMatch.model_validate(
            s["job_match"]
        )

        skill_gap = SkillGapPlan.model_validate(
            s["skill_gap"]
        )

        result, provider, fallback, reason = career_agent(
            candidate,
            match,
            skill_gap,
            s["job_description"],
        )

        return {
            "career_recommendation": result.model_dump(),
            "provider": provider,
            "fallback_used": (
                s.get("fallback_used", False) or fallback
            ),
            "fallback_reason": (
                reason or s.get("fallback_reason")
            ),
            "execution_trace": trace(
                s,
                f"Career Recommendation Agent completed ({provider})"
            ),
        }

    # ------------------------------------------------------------------
    # 8. Interview Agent
    # ------------------------------------------------------------------
    def interview_node(s):
        candidate = CandidateProfile.model_validate(
            s["candidate"]
        )

        match = JobMatch.model_validate(
            s["job_match"]
        )

        result, provider, fallback, reason = interview_agent(
            candidate,
            match,
            s["job_description"],
        )

        return {
            "interview_plan": result.model_dump(),
            "provider": provider,
            "fallback_used": (
                s.get("fallback_used", False) or fallback
            ),
            "fallback_reason": (
                reason or s.get("fallback_reason")
            ),
            "execution_trace": trace(
                s,
                f"Interview Agent completed ({provider})"
            ),
        }

    # ------------------------------------------------------------------
    # Register LangGraph Nodes
    # ------------------------------------------------------------------
    g.add_node(
        "resume_intelligence",
        resume_node,
    )

    g.add_node(
        "job_matching",
        match_node,
    )

    g.add_node(
        "low_match",
        low_match_node,
    )

    g.add_node(
        "skill_gap",
        gap_node,
    )

    g.add_node(
        "strong_match",
        strong_match_node,
    )

    g.add_node(
        "career_recommendation",
        career_node,
    )

    g.add_node(
        "interview",
        interview_node,
    )

    # ------------------------------------------------------------------
    # Define Workflow Entry Point
    # ------------------------------------------------------------------
    g.set_entry_point(
        "resume_intelligence"
    )

    # ------------------------------------------------------------------
    # Resume → Job Matching
    # ------------------------------------------------------------------
    g.add_edge(
        "resume_intelligence",
        "job_matching",
    )

    # ------------------------------------------------------------------
    # Job Matching → Conditional Router
    # ------------------------------------------------------------------
    g.add_conditional_edges(
        "job_matching",
        route,
        {
            "low_match": "low_match",
            "skill_gap": "skill_gap",
            "strong_match": "strong_match",
        },
    )

    # ------------------------------------------------------------------
    # Low Match → Interview
    # ------------------------------------------------------------------
    g.add_edge(
        "low_match",
        "interview",
    )

    # ------------------------------------------------------------------
    # Skill Gap → Career Recommendation
    # ------------------------------------------------------------------
    g.add_edge(
        "skill_gap",
        "career_recommendation",
    )

    # ------------------------------------------------------------------
    # Strong Match → Interview
    # ------------------------------------------------------------------
    g.add_edge(
        "strong_match",
        "interview",
    )

    # ------------------------------------------------------------------
    # Career Recommendation → Interview
    # ------------------------------------------------------------------
    g.add_edge(
        "career_recommendation",
        "interview",
    )

    # ------------------------------------------------------------------
    # Interview → END
    # ------------------------------------------------------------------
    g.add_edge(
        "interview",
        END,
    )

    return g.compile()