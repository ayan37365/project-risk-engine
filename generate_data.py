import pandas as pd
import numpy as np
import os

def generate_synthetic_data(num_records=5000):
    np.random.seed(42)
    
    team_size = np.random.randint(1, 21, num_records)
    dev_exp_index = np.random.uniform(1.0, 10.0, num_records)
    deadline_days = np.random.randint(7, 181, num_records)
    feature_count = np.random.randint(5, 51, num_records)
    api_deps = np.random.randint(1, 16, num_records)
    tech_stack_match = np.random.uniform(0.0, 1.0, num_records)
    
    # Calculate risk score with gaussian noise
    noise = np.random.normal(0, 5.0, num_records)
    risk_score = (
        (feature_count * 1.5) + 
        (api_deps * 3.0) + 
        ((180 - deadline_days) * 0.3) - 
        (dev_exp_index * 5.0) - 
        (tech_stack_match * 20.0) +
        noise
    )
    
    # Clip risk score between 0 and 100
    risk_score = np.clip(risk_score, 0.0, 100.0)
    
    # Feasibility class
    feasibility_class = np.zeros(num_records, dtype=int)
    feasibility_class[risk_score > 65] = 0
    feasibility_class[(risk_score >= 35) & (risk_score <= 65)] = 1
    feasibility_class[risk_score < 35] = 2
    
    data = pd.DataFrame({
        'team_size': team_size,
        'dev_exp_index': dev_exp_index,
        'deadline_days': deadline_days,
        'feature_count': feature_count,
        'api_deps': api_deps,
        'tech_stack_match': tech_stack_match,
        'risk_score': risk_score,
        'feasibility_class': feasibility_class
    })
    
    return data

if __name__ == "__main__":
    df = generate_synthetic_data()
    
    os.makedirs('data', exist_ok=True)
    os.makedirs('knowledge_base', exist_ok=True)
    os.makedirs('models', exist_ok=True)
    
    df.to_csv('data/projects.csv', index=False)
    print(f"Dataset with {len(df)} records generated and saved to 'data/projects.csv'")
