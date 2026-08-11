from fastapi import FastAPI, HTTPException
import torch
import pickle
import numpy as np
import os
import sys

# Ensure we can import the model
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.model import ProjectRiskModel
from app.schemas import ProjectInput, PredictionOutput
from app.rag import get_mitigation_plan

app = FastAPI(title="Project Risk & Feasibility API")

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
