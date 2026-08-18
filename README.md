# Project Risk Engine

An advanced AI-powered assessment platform that predicts the feasibility and risk score of software projects. It combines a PyTorch Multi-Task deep learning model with a lightweight Retrieval-Augmented Generation (RAG) system for actionable mitigation strategies, custom NLP task parsing, and an interactive embedded Web UI dashboard.

## 🚀 Features

- **Deep Learning Engine**: A PyTorch Dual-Head MLP predicting both continuous risk percentage and categorical feasibility level.
- **RAG Mitigation**: Automatically injects dynamic, rule-based mitigation strategies from a knowledge base if the risk exceeds a customizable threshold (default 60%).
- **NLP Plan Parser**: Parses natural language project descriptions to extract discrete tasks, modules, and external API dependencies.
- **Workflow DAG Generation**: Utilizes NetworkX to build Directed Acyclic Graphs of project tasks, calculating critical path lengths and identifying bottleneck tasks.
- **Interactive Web UI**: A beautiful, dark-mode single-page application (SPA) built with Tailwind CSS, Chart.js, and Vis.js, served natively via FastAPI.
- **Dockerized**: Fully containerized for easy deployment.

## 🏗️ System Architecture

```mermaid
flowchart TD
    Client(Web Dashboard / API Client) --> FastAPI[FastAPI Server]
    
    FastAPI --> NLP[NLP Task Parser]
    NLP --> DAG[NetworkX Workflow DAG]
    DAG --> Scaler[(StandardScaler)]
    
    Scaler --> PyTorch[PyTorch Dual-Head Model]
    PyTorch -->|Risk > Threshold| RAG[RAG Module]
    RAG --> KB[(Mitigation Rules KB)]
    KB --> RAG
    RAG --> FastAPI
    PyTorch -->|Risk <= Threshold| FastAPI
    FastAPI --> Client
```

## 🛠️ Quickstart Setup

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

4. **Run the Application:**
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Access the Dashboard:**
   Open your browser and navigate to `http://127.0.0.1:8000/`

## 🐳 Docker Setup

To run the application using Docker:
```bash
docker compose up --build
```
The dashboard will be available at `http://localhost:8000`.

## 🌐 API Endpoints

- `GET /` - Serves the interactive web dashboard.
- `GET /health` - API health check.
- `POST /predict-risk` - Predicts risk based on direct numerical feature vectors.
- `POST /analyze-plan` - Full NLP pipeline: Parses a natural language text plan, extracts a DAG, and predicts risk.
- `POST /analyze-repo` - Mock GitHub repository intelligence endpoint returning simulated repository metrics.

### Sample API Request (`/analyze-plan`)
```bash
curl -X POST "http://127.0.0.1:8000/analyze-plan" \
-H "Content-Type: application/json" \
-d '{
  "text_plan": "Build a massive microservices crypto banking app with payment gateways, OAuth, custom blockchain bridges, real-time analytics, and AI fraud detection in 5 days with 2 junior developers.",
  "team_size": 2,
  "dev_exp_index": 2.0,
  "deadline_days": 5,
  "tech_stack_match": 0.5,
  "rag_threshold": 60.0
}'
```

## 🧠 Model Evaluation

The model was trained on 5,000 synthetic software project records using a PyTorch neural network with a shared backbone and two specialized heads:
- **Risk Head (Regression):** Uses Mean Squared Error (MSE).
- **Feasibility Head (Classification):** Uses Cross-Entropy Loss (Low, Medium, High).
- **Combined Loss Function:** `Total Loss = MSE_Loss + (2.0 * CrossEntropy_Loss)`

Optimized using the Adam optimizer (`lr=0.001`) over 25 epochs.
