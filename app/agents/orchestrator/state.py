from typing import TypedDict
class CareerPilotState(TypedDict,total=False):
    resume_text:str
    job_description:str
    candidate:dict
    job_match:dict
    skill_gap:dict
    career_recommendation:dict
    interview_plan:dict
    provider:str
    fallback_used:bool
    fallback_reason:str|None
    execution_trace:list[str]
