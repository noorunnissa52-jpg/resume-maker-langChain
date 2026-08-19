from typing import TypedDict, List
from pydantic import BaseModel, Field, ValidationError
from langgraph.graph import StateGraph, START, END

from .llm import get_llm
from .models import (
    ResumeInput,
    JDAnalysis,
    CandidateAnalysis,
    OptimizedSkills,
    EnhancedExperience,
    GeneratedProject,
    FinalResume,
    Certification,
)
from .prompts import (
    JD_ANALYSIS_PROMPT,
    CANDIDATE_ANALYSIS_PROMPT,
    SUMMARY_PROMPT,
    SKILLS_PROMPT,
    EXPERIENCE_PROMPT,
    PROJECTS_PROMPT,
    CERTIFICATIONS_PROMPT,
)


class SummarySchema(BaseModel):
    summary: str


class ExperienceListSchema(BaseModel):
    items: List[EnhancedExperience] = Field(default_factory=list)


class ProjectListSchema(BaseModel):
    items: List[GeneratedProject] = Field(default_factory=list)


class CertificationListSchema(BaseModel):
    items: List[Certification] = Field(default_factory=list)


class ResumeState(TypedDict, total=False):
    input_data: dict
    validation_status: str
    jd_analysis: dict
    candidate_analysis: dict
    professional_summary: str
    optimized_skills: dict
    enhanced_experience: list
    optimized_projects: list
    organized_certifications: list
    final_resume: dict
    error: str


def invoke_structured(schema, system_prompt, payload):
    llm = get_llm()
    structured_llm = llm.with_structured_output(schema)
    response = structured_llm.invoke([
        ("system", system_prompt),
        ("human", payload),
    ])
    return response.model_dump()


def input_validation_node(state: ResumeState):
    try:
        data = ResumeInput.model_validate(state["input_data"])

        if not data.candidate.name.strip():
            raise ValueError("Candidate name is mandatory.")
        if not data.candidate.email.strip():
            raise ValueError("Candidate email is mandatory.")
        if not data.job_description.strip():
            raise ValueError("Job description is mandatory.")

        return {"validation_status": "valid"}

    except (ValidationError, ValueError) as exc:
        return {"validation_status": "invalid", "error": str(exc)}


def jd_analysis_node(state: ResumeState):
    data = ResumeInput.model_validate(state["input_data"])
    payload = f"TARGET JOB DESCRIPTION:\n{data.job_description}"
    return {"jd_analysis": invoke_structured(JDAnalysis, JD_ANALYSIS_PROMPT, payload)}


def candidate_analysis_node(state: ResumeState):
    data = ResumeInput.model_validate(state["input_data"])
    payload = (
        f"JOB ANALYSIS:\n{state['jd_analysis']}\n\n"
        f"CANDIDATE PROFILE:\n{data.candidate.model_dump_json(indent=2)}"
    )
    return {
        "candidate_analysis": invoke_structured(
            CandidateAnalysis, CANDIDATE_ANALYSIS_PROMPT, payload
        )
    }


def summary_generation_node(state: ResumeState):
    data = ResumeInput.model_validate(state["input_data"])
    payload = (
        f"JOB ANALYSIS:\n{state['jd_analysis']}\n\n"
        f"CANDIDATE ANALYSIS:\n{state['candidate_analysis']}\n\n"
        f"CANDIDATE:\n{data.candidate.model_dump_json(indent=2)}"
    )
    result = invoke_structured(SummarySchema, SUMMARY_PROMPT, payload)
    return {"professional_summary": result["summary"]}


def skills_optimization_node(state: ResumeState):
    data = ResumeInput.model_validate(state["input_data"])
    payload = (
        f"JOB ANALYSIS:\n{state['jd_analysis']}\n\n"
        f"CANDIDATE SKILLS:\n{data.candidate.skills}\n\n"
        f"CANDIDATE ANALYSIS:\n{state['candidate_analysis']}"
    )
    return {
        "optimized_skills": invoke_structured(
            OptimizedSkills, SKILLS_PROMPT, payload
        )
    }


def experience_enhancement_node(state: ResumeState):
    data = ResumeInput.model_validate(state["input_data"])
    payload = (
        f"JOB ANALYSIS:\n{state['jd_analysis']}\n\n"
        f"CANDIDATE ANALYSIS:\n{state['candidate_analysis']}\n\n"
        f"EXPERIENCE:\n{[e.model_dump() for e in data.candidate.experience]}"
    )
    result = invoke_structured(
        ExperienceListSchema, EXPERIENCE_PROMPT, payload
    )
    return {"enhanced_experience": result["items"]}


def projects_generation_node(state: ResumeState):
    data = ResumeInput.model_validate(state["input_data"])
    payload = (
        f"JOB ANALYSIS:\n{state['jd_analysis']}\n\n"
        f"CANDIDATE ANALYSIS:\n{state['candidate_analysis']}\n\n"
        f"PROJECTS:\n{[p.model_dump() for p in data.candidate.projects]}"
    )
    result = invoke_structured(ProjectListSchema, PROJECTS_PROMPT, payload)
    return {"optimized_projects": result["items"]}


def certifications_organization_node(state: ResumeState):
    data = ResumeInput.model_validate(state["input_data"])
    payload = (
        f"JOB ANALYSIS:\n{state['jd_analysis']}\n\n"
        f"CERTIFICATIONS:\n{[c.model_dump() for c in data.candidate.certifications]}"
    )
    result = invoke_structured(
        CertificationListSchema, CERTIFICATIONS_PROMPT, payload
    )
    return {"organized_certifications": result["items"]}


def final_resume_assembly_node(state: ResumeState):
    data = ResumeInput.model_validate(state["input_data"])
    candidate = data.candidate

    profile = {
        "name": candidate.name,
        "email": candidate.email,
        "phone": candidate.phone,
        "location": candidate.location,
        "linkedin": candidate.linkedin,
        "github": candidate.github,
        "current_role": candidate.current_role,
        "years_of_experience": candidate.years_of_experience,
        "education": [e.model_dump() for e in candidate.education],
    }

    final = FinalResume(
        profile=profile,
        professional_summary=state["professional_summary"],
        skills=OptimizedSkills.model_validate(state["optimized_skills"]),
        experience=[
            EnhancedExperience.model_validate(x)
            for x in state["enhanced_experience"]
        ],
        projects=[
            GeneratedProject.model_validate(x)
            for x in state["optimized_projects"]
        ],
        certifications=[
            Certification.model_validate(x)
            for x in state["organized_certifications"]
        ],
    )

    return {"final_resume": final.model_dump()}


def build_workflow():
    graph = StateGraph(ResumeState)

    graph.add_node("input_validation", input_validation_node)
    graph.add_node("jd_analysis", jd_analysis_node)
    graph.add_node("candidate_analysis", candidate_analysis_node)
    graph.add_node("summary_generation", summary_generation_node)
    graph.add_node("skills_optimization", skills_optimization_node)
    graph.add_node("experience_enhancement", experience_enhancement_node)
    graph.add_node("projects_generation", projects_generation_node)
    graph.add_node("certifications_organization", certifications_organization_node)
    graph.add_node("final_resume_assembly", final_resume_assembly_node)

    graph.add_edge(START, "input_validation")

    def validation_router(state: ResumeState):
        if state.get("validation_status") == "valid":
            return "jd_analysis"
        return END

    graph.add_conditional_edges(
        "input_validation",
        validation_router,
        {"jd_analysis": "jd_analysis", END: END},
    )

    graph.add_edge("jd_analysis", "candidate_analysis")
    graph.add_edge("candidate_analysis", "summary_generation")
    graph.add_edge("summary_generation", "skills_optimization")
    graph.add_edge("skills_optimization", "experience_enhancement")
    graph.add_edge("experience_enhancement", "projects_generation")
    graph.add_edge("projects_generation", "certifications_organization")
    graph.add_edge("certifications_organization", "final_resume_assembly")
    graph.add_edge("final_resume_assembly", END)

    return graph.compile()


workflow = build_workflow()


def run_resume_workflow(input_data: dict) -> dict:
    # Stable interface for APIs, MCP wrappers, and other clients.
    result = workflow.invoke({"input_data": input_data})

    if result.get("validation_status") != "valid":
        raise ValueError(result.get("error", "Input validation failed."))

    return result["final_resume"]
