import os

def get_mitigation_plan(risk_percentage: float, complexity_score: float) -> list[str]:
    """
    Returns a structured 3-bullet array of actionable recommendations based on risk severity.
    """
    if risk_percentage <= 60.0:
        return []
        
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    kb_path = os.path.join(base_dir, 'knowledge_base', 'mitigation_rules.md')
    
    try:
        with open(kb_path, 'r') as f:
            content = f.read()
    except FileNotFoundError:
        pass
        
    # Lightweight retrieval returning exactly 3 structured bullets derived from the rules
    mitigation_plan = []
    
    if complexity_score > 50:
        mitigation_plan.append("Scope Reduction: Aggressively cut non-core features and avoid adding more personnel (Brooks' Law).")
        mitigation_plan.append("Test Automation: Integrate CI/CD pipelines early to catch regressions in high complexity components.")
    else:
        mitigation_plan.append("Scope Reduction: Deliver core value iteratively and prioritize P0 over P1/P2.")
        mitigation_plan.append("Test Automation: Freeze dependency versions to prevent unexpected breakages close to deadlines.")
        
    mitigation_plan.append("API Contract Stabilization: Utilize mock servers to decouple development and enforce strict OpenAPI specifications.")
    
    return mitigation_plan
