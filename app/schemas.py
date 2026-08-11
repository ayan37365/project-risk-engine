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
