import re

def parse_plan_to_tasks(text_plan: str) -> dict:
    text = text_plan.lower()
    
    # Rule-based extraction
    common_tasks = ["auth", "database", "payment", "dashboard", "tracking", "frontend", "backend", "api"]
    common_apis = ["stripe", "firebase", "twilio", "oauth", "aws", "gcp", "sendgrid"]
    
    tasks = []
    for t in common_tasks:
        if t in text:
            tasks.append(t.capitalize())
            
    # Add complexity indicators as tasks
    complexity_keywords = ["massive", "microservices", "crypto", "blockchain", "ai", "real-time", "analytics"]
    for kw in complexity_keywords:
        if kw in text:
            tasks.append(kw.capitalize())
            
    # Extract based on context (e.g., "stripe payment integration")
    if "integration" in text:
        matches = re.findall(r'([a-zA-Z]+)\s+integration', text)
        tasks.extend([m.capitalize() for m in matches])
        
    tasks = list(set(tasks))
    if not tasks:
        tasks = ["Core Features"]
        
    api_deps = 0
    extracted_apis = []
    for api in common_apis:
        if api in text:
            api_deps += 1
            extracted_apis.append(api.capitalize())
            
    # Simple heuristic for feature count
    feature_count = len(tasks) * 5 + len(re.split(r',|\sand\s', text_plan))
    
    # Implicit dependency edges
    edges = []
    if len(tasks) > 1:
        # Create a simple chain dependency for testing
        for i in range(len(tasks) - 1):
            edges.append((tasks[i], tasks[i+1]))
            
    return {
        "tasks": tasks,
        "api_deps": api_deps,
        "feature_count": feature_count,
        "dependency_edges": edges,
        "extracted_apis": extracted_apis
    }
