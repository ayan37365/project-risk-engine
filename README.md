# Project Risk Engine

An AI-powered assessment tool that predicts the feasibility and risk score of software projects using project constraints (team size, dependencies, deadline, etc.). It combines a PyTorch deep learning model with a lightweight Retrieval-Augmented Generation (RAG) system for actionable mitigation strategies.

## System Architecture

```mermaid
flowchart TD
    Client(API Client) --> FastAPI[FastAPI Server]
    FastAPI --> Scaler[(StandardScaler)]
    Scaler --> PyTorch[PyTorch Dual-Head Model]
    PyTorch -->|Risk > 60| RAG[RAG Module]
    RAG --> KB[(Mitigation Rules KB)]
    KB --> RAG
    RAG --> FastAPI
    PyTorch -->|Risk <= 60| FastAPI
    FastAPI --> Client
```

## Quickstart Setup

1. **Clone and create a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Generate Data & Train Model:**
   ```bash
   python generate_data.py
   python train.py
   ```

4. **Run the API:**
   ```bash
   uvicorn app.main:app --reload
   ```

## Sample cURL & JSON

**Request:**
```bash
curl -X POST "http://127.0.0.1:8000/predict-risk" \
-H "Content-Type: application/json" \
-d '{
  "team_size": 5,
  "dev_exp_index": 2.0,
  "deadline_days": 14,
  "feature_count": 45,
  "api_deps": 12,
  "tech_stack_match": 0.1
}'
```

**Response:**
```json
{
  "risk_percentage": 99.91,
  "feasibility_level": "Low",
  "complexity_score": 91.5,
  "mitigation_plan": [
    "Scope Reduction: Aggressively cut non-core features and avoid adding more personnel (Brooks' Law).",
    "Test Automation: Integrate CI/CD pipelines early to catch regressions in high complexity components.",
    "API Contract Stabilization: Utilize mock servers to decouple development and enforce strict OpenAPI specifications."
  ]
}
```

## Model Evaluation

The model was trained on 5,000 synthetic records using a PyTorch neural network with a shared backbone and two specialized heads:
- **Risk Head (Regression):** Uses Mean Squared Error (MSE). Expected validation loss converges under `30.0`.
- **Feasibility Head (Classification):** Uses Cross-Entropy Loss.
- **Combined Loss Function:** `Total Loss = MSE_Loss + (2.0 * CrossEntropy_Loss)`

The model is optimized using the Adam optimizer (`lr=0.001`) over 25 epochs.
