import pandas as pd
import numpy as np
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import pickle
import os
import sys

# Add current directory to path so we can import app module
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app.model import ProjectRiskModel

def train():
    print("Loading data...")
    # 1. Load data
    df = pd.read_csv('data/projects.csv')
    
    # 2. Extract features and targets
    feature_cols = ['team_size', 'dev_exp_index', 'deadline_days', 'feature_count', 'api_deps', 'tech_stack_match']
    X = df[feature_cols].values
    y_risk = df['risk_score'].values.reshape(-1, 1)
    y_feasibility = df['feasibility_class'].values
    
    # 3. Train/val split (80/20)
    X_train, X_val, y_risk_train, y_risk_val, y_feas_train, y_feas_val = train_test_split(
        X, y_risk, y_feasibility, test_size=0.2, random_state=42
    )
    
    print("Normalizing features...")
    # 4. Normalize input features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_val_scaled = scaler.transform(X_val)
    
    os.makedirs('models', exist_ok=True)
    with open('models/scaler.pkl', 'wb') as f:
        pickle.dump(scaler, f)
        
    # Convert to PyTorch tensors
    X_train_tensor = torch.tensor(X_train_scaled, dtype=torch.float32)
    y_risk_train_tensor = torch.tensor(y_risk_train, dtype=torch.float32)
    y_feas_train_tensor = torch.tensor(y_feas_train, dtype=torch.long)
    
    X_val_tensor = torch.tensor(X_val_scaled, dtype=torch.float32)
    y_risk_val_tensor = torch.tensor(y_risk_val, dtype=torch.float32)
    y_feas_val_tensor = torch.tensor(y_feas_val, dtype=torch.long)
    
    # Create DataLoaders
    train_dataset = TensorDataset(X_train_tensor, y_risk_train_tensor, y_feas_train_tensor)
    val_dataset = TensorDataset(X_val_tensor, y_risk_val_tensor, y_feas_val_tensor)
    
    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    
    print("Initializing model...")
    # 5. Initialize Model, Loss and Optimizer
    model = ProjectRiskModel()
    
    mse_loss_fn = nn.MSELoss()
    ce_loss_fn = nn.CrossEntropyLoss()
    
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    print("Starting training...")
    # 6. Training Loop (25 epochs)
    epochs = 25
    for epoch in range(epochs):
        model.train()
        train_loss = 0.0
        
        for batch_X, batch_risk, batch_feas in train_loader:
            optimizer.zero_grad()
            
            # Forward pass
            risk_pred, feas_pred = model(batch_X)
            
            # Calculate loss: Total Loss = MSE_Loss + (2.0 * CrossEntropy_Loss)
            loss_risk = mse_loss_fn(risk_pred, batch_risk)
            loss_feas = ce_loss_fn(feas_pred, batch_feas)
            total_loss = loss_risk + (2.0 * loss_feas)
            
            # Backward pass
            total_loss.backward()
            optimizer.step()
            
            train_loss += total_loss.item()
            
        avg_train_loss = train_loss / len(train_loader)
        
        # Validation
        model.eval()
        val_loss = 0.0
        with torch.no_grad():
            for batch_X, batch_risk, batch_feas in val_loader:
                risk_pred, feas_pred = model(batch_X)
                loss_risk = mse_loss_fn(risk_pred, batch_risk)
                loss_feas = ce_loss_fn(feas_pred, batch_feas)
                total_loss = loss_risk + (2.0 * loss_feas)
                val_loss += total_loss.item()
                
        avg_val_loss = val_loss / len(val_loader)
        
        print(f"Epoch {epoch+1}/{epochs} | Train Loss: {avg_train_loss:.4f} | Val Loss: {avg_val_loss:.4f}")
        
    # 7. Save model
    torch.save(model.state_dict(), 'models/model.pt')
    print("Model saved to models/model.pt")
    print("Scaler saved to models/scaler.pkl")

if __name__ == "__main__":
    train()
