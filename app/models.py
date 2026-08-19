from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class Education(BaseModel):
    degree: str
    institution: str
    graduation_year: Optional[str] = None
    details: Optional[str] = None


class Experience(BaseModel):
    company: str
    role: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    responsibilities: List[str] = Field(default_factory=list)
    achievements: List[str] = Field(default_factory=list)
    technologies: List[str] = Field(default_factory=list)


class Project(BaseModel):
    title: str
    description: str
    technologies: List[str] = Field(default_factory=list)
    role_or_contribution: Optional[str] = None
    outcomes: List[str] = Field(default_factory=list)


class Certification(BaseModel):
    name: str
    issuer: Optional[str] = None
    year: Optional[str] = None
    credential_id: Optional[str] = None


class CandidateProfile(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    location: Optional[str] = None
    linkedin: Optional[str] = None
    github: Optional[str] = None
    current_role: Optional[str] = None
    years_of_experience: Optional[float] = None
    education: List[Education] = Field(default_factory=list)
    skills: List[str] = Field(default_factory=list)
    experience: List[Experience] = Field(default_factory=list)
    projects: List[Project] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)


class ResumeInput(BaseModel):
    candidate: CandidateProfile
    job_description: str


class JDAnalysis(BaseModel):
    required_skills: List[str] = Field(default_factory=list)
    preferred_technologies: List[str] = Field(default_factory=list)
    domain_keywords: List[str] = Field(default_factory=list)
    role_expectations: List[str] = Field(default_factory=list)
    ats_terms: List[str] = Field(default_factory=list)


class CandidateAnalysis(BaseModel):
    matching_skills: List[str] = Field(default_factory=list)
    relevant_experience: List[str] = Field(default_factory=list)
    relevant_projects: List[str] = Field(default_factory=list)
    relevant_certifications: List[str] = Field(default_factory=list)
    skill_gaps: List[str] = Field(default_factory=list)


class OptimizedSkills(BaseModel):
    programming_languages: List[str] = Field(default_factory=list)
    frameworks_and_libraries: List[str] = Field(default_factory=list)
    ai_ml_and_data: List[str] = Field(default_factory=list)
    databases_and_cloud: List[str] = Field(default_factory=list)
    tools_and_other: List[str] = Field(default_factory=list)


class EnhancedExperience(BaseModel):
    company: str
    role: str
    period: str
    bullets: List[str] = Field(default_factory=list)


class GeneratedProject(BaseModel):
    title: str
    description: str
    technologies: List[str] = Field(default_factory=list)
    relevance_reason: str


class FinalResume(BaseModel):
    profile: Dict[str, Any]
    professional_summary: str
    skills: OptimizedSkills
    experience: List[EnhancedExperience] = Field(default_factory=list)
    projects: List[GeneratedProject] = Field(default_factory=list)
    certifications: List[Certification] = Field(default_factory=list)
