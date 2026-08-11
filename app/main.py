from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import torch
import pickle
import numpy as np
import os
import sys

# Ensure we can import the model
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.model import ProjectRiskModel
from app.schemas import ProjectInput, PredictionOutput, PlanInput, PlanAnalysisOutput, RepoInput, RepoOutput
from app.rag import get_mitigation_plan
from app.task_parser import parse_plan_to_tasks
from app.workflow_graph import build_workflow_dag

app = FastAPI(title="Project Risk & Feasibility API")

app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")), name="static")

# Global variables for model and scaler
model = None
scaler = None

@app.on_event("startup")
async def startup_event():
    global model, scaler
    try:
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        
        # Load scaler
        scaler_path = os.path.join(base_dir, 'models', 'scaler.pkl')
        with open(scaler_path, 'rb') as f:
            scaler = pickle.load(f)
            
        # Load model
        model_path = os.path.join(base_dir, 'models', 'model.pt')
        model = ProjectRiskModel()
        model.load_state_dict(torch.load(model_path))
        model.eval()
        print("Model and scaler loaded successfully.")
    except Exception as e:
        print(f"Error loading models on startup: {e}")

@app.get("/")
def read_index():
    return FileResponse(os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "index.html"))

@app.get("/health")
def health_check():
    return {"status": "healthy"}

@app.post("/predict-risk", response_model=PredictionOutput)
def predict_risk(project: ProjectInput):
    if model is None or scaler is None:
        raise HTTPException(status_code=500, detail="Model or scaler not loaded")
        
    try:
        # Extract features in the correct order
        features = np.array([[
            project.team_size,
            project.dev_exp_index,
            project.deadline_days,
            project.feature_count,
            project.api_deps,
            project.tech_stack_match
        ]])
        
        # Scale features
        scaled_features = scaler.transform(features)
        
        # Convert to tensor
        tensor_features = torch.tensor(scaled_features, dtype=torch.float32)
        
        # Predict
        with torch.no_grad():
            risk_out, feasibility_out = model(tensor_features)
            
        risk_score = float(risk_out.item())
        feasibility_idx = int(torch.argmax(feasibility_out, dim=1).item())
        
        feasibility_map = {0: "Low", 1: "Medium", 2: "High"}
        feasibility_level = feasibility_map.get(feasibility_idx, "Unknown")
        
        # Calculate a mock complexity score (simple heuristic)
        complexity_score = float(project.feature_count * 1.5 + project.api_deps * 2.0)
        
        # Get mitigation plan if risk is high
        mitigation_plan = None
        if risk_score > 60.0:
            mitigation_plan = get_mitigation_plan(risk_score, complexity_score)
        
        return PredictionOutput(
            risk_percentage=risk_score,
            feasibility_level=feasibility_level,
            complexity_score=complexity_score,
            mitigation_plan=mitigation_plan
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/analyze-plan", response_model=PlanAnalysisOutput)
def analyze_plan(plan: PlanInput):
    if model is None or scaler is None:
        raise HTTPException(status_code=500, detail="Model or scaler not loaded")
        
    try:
        # Parse text plan
        parsed_data = parse_plan_to_tasks(plan.text_plan)
        extracted_tasks = parsed_data["tasks"]
        feature_count = parsed_data["feature_count"]
        api_deps = parsed_data["api_deps"]
        edges = parsed_data["dependency_edges"]
        extracted_apis = parsed_data.get("extracted_apis", [])
        
        # Build DAG and extract metrics
        graph_data = build_workflow_dag(extracted_tasks, edges)
        
        # Predict risk using ML model
        features = np.array([[
            plan.team_size,
            plan.dev_exp_index,
            plan.deadline_days,
            feature_count,
            api_deps,
            plan.tech_stack_match
        ]])
        
        scaled_features = scaler.transform(features)
        tensor_features = torch.tensor(scaled_features, dtype=torch.float32)
        
        with torch.no_grad():
            risk_out, feasibility_out = model(tensor_features)
            
        risk_score = float(risk_out.item())
        feasibility_idx = int(torch.argmax(feasibility_out, dim=1).item())
        
        feasibility_map = {0: "Low", 1: "Medium", 2: "High"}
        feasibility_level = feasibility_map.get(feasibility_idx, "Unknown")
        
        complexity_score = float(feature_count * 1.5 + api_deps * 2.0)
        
        mitigation_plan = None
        if risk_score > plan.rag_threshold:
            mitigation_plan = get_mitigation_plan(risk_score, complexity_score)
            
        return PlanAnalysisOutput(
            extracted_tasks=extracted_tasks,
            extracted_apis=extracted_apis,
            bottlenecks=graph_data["bottlenecks"],
            critical_path_length=graph_data["critical_path_length"],
            risk_percentage=risk_score,
            feasibility_level=feasibility_level,
            complexity_score=complexity_score,
            mitigation_plan=mitigation_plan
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/analyze-repo", response_model=RepoOutput)
def analyze_repo(repo: RepoInput):
    # Mock endpoint for GitHub repository intelligence
    import random
    risk = random.uniform(20.0, 85.0)
    return RepoOutput(
        active_contributors=random.randint(2, 50),
        issue_count=random.randint(10, 500),
        dependencies=random.randint(5, 120),
        risk_percentage=risk,
        complexity_breakdown={
            "code_churn": f"{random.uniform(5.0, 30.0):.1f}%",
            "test_coverage": f"{random.uniform(30.0, 95.0):.1f}%",
            "legacy_code": f"{random.uniform(0.0, 20.0):.1f}%"
        }
    )
