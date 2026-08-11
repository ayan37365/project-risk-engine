from pydantic import BaseModel
from typing import Optional, List

class ProjectInput(BaseModel):
    team_size: int
    dev_exp_index: float
    deadline_days: int
    feature_count: int
    api_deps: int
    tech_stack_match: float

class PredictionOutput(BaseModel):
    risk_percentage: float
    feasibility_level: str
    complexity_score: float
    mitigation_plan: Optional[List[str]] = None

class PlanInput(BaseModel):
    text_plan: str
    team_size: int = 4
    dev_exp_index: float = 5.0
    deadline_days: int = 30
    tech_stack_match: float = 0.8
    rag_threshold: float = 60.0

class PlanAnalysisOutput(BaseModel):
    extracted_tasks: List[str]
    extracted_apis: List[str] = []
    bottlenecks: List[str]
    critical_path_length: int
    risk_percentage: float
    feasibility_level: str
    complexity_score: float
    mitigation_plan: Optional[List[str]] = None

class RepoInput(BaseModel):
    github_url: str

class RepoOutput(BaseModel):
    active_contributors: int
    issue_count: int
    dependencies: int
    risk_percentage: float
    complexity_breakdown: dict

