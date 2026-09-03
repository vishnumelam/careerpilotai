from pydantic import BaseModel, Field, ConfigDict

class Education(BaseModel):
    model_config = ConfigDict(extra="ignore")
    institution: str | None = None
    degree: str | None = None
    field_of_study: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    grade: str | None = None

class Experience(BaseModel):
    model_config = ConfigDict(extra="ignore")
    company: str | None = None
    title: str | None = None
    start_date: str | None = None
    end_date: str | None = None
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)

class Project(BaseModel):
    model_config = ConfigDict(extra="ignore")
    name: str | None = None
    description: str | None = None
    technologies: list[str] = Field(default_factory=list)
    impact: str | None = None

class CandidateProfile(BaseModel):
    model_config = ConfigDict(extra="ignore")
    name: str | None = None
    email: str | None = None
    phone: str | None = None
    location: str | None = None
    summary: str | None = None
    skills: list[str] = Field(default_factory=list)
    programming_languages: list[str] = Field(default_factory=list)
    frameworks: list[str] = Field(default_factory=list)
    libraries: list[str] = Field(default_factory=list)
    databases: list[str] = Field(default_factory=list)
    cloud: list[str] = Field(default_factory=list)
    ai_ml_skills: list[str] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    projects: list[Project] = Field(default_factory=list)
    achievements: list[str] = Field(default_factory=list)
    certifications: list[str] = Field(default_factory=list)
    years_of_experience: float | None = None
    likely_roles: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    weaknesses: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    resume_quality_score: float = Field(0, ge=0, le=100)
    content_score: float = Field(0, ge=0, le=100)
    technical_score: float = Field(0, ge=0, le=100)
    ats_score: float = Field(0, ge=0, le=100)
    experience_score: float = Field(0, ge=0, le=100)
    project_score: float = Field(0, ge=0, le=100)

class JobMatch(BaseModel):
    model_config = ConfigDict(extra="ignore")
    overall_score: float = Field(0, ge=0, le=100)
    recommendation: str
    matched_skills: list[str] = Field(default_factory=list)
    missing_skills: list[str] = Field(default_factory=list)
    experience_alignment: str
    education_alignment: str
    keyword_gaps: list[str] = Field(default_factory=list)
    explanation: str

class SkillGapPlan(BaseModel):
    model_config = ConfigDict(extra="ignore")
    priority_skills: list[str] = Field(default_factory=list)
    quick_wins: list[str] = Field(default_factory=list)
    learning_plan: list[str] = Field(default_factory=list)
    portfolio_projects: list[str] = Field(default_factory=list)
    estimated_focus_order: list[str] = Field(default_factory=list)

class CareerRecommendation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    target_roles: list[str] = Field(default_factory=list)
    best_fit_role: str | None = None
    rationale: str
    next_actions: list[str] = Field(default_factory=list)

class InterviewPlan(BaseModel):
    model_config = ConfigDict(extra="ignore")
    technical_questions: list[str] = Field(default_factory=list)
    project_questions: list[str] = Field(default_factory=list)
    behavioral_questions: list[str] = Field(default_factory=list)
    resume_questions: list[str] = Field(default_factory=list)
    preparation_focus: list[str] = Field(default_factory=list)

class CareerPilotReport(BaseModel):
    model_config = ConfigDict(extra="ignore")
    candidate: CandidateProfile
    job_match: JobMatch
    skill_gap: SkillGapPlan | None = None
    career_recommendation: CareerRecommendation | None = None
    interview_plan: InterviewPlan
    provider: str
    fallback_used: bool = False
    execution_trace: list[str] = Field(default_factory=list)
