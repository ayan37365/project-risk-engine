import torch
import torch.nn as nn

class ProjectRiskModel(nn.Module):
    def __init__(self):
        super(ProjectRiskModel, self).__init__()
        # Shared Backbone
        self.backbone = nn.Sequential(
            nn.Linear(6, 64),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(64, 32),
            nn.ReLU()
        )
        
        # Head 1 (Risk Regression)
        self.risk_head = nn.Sequential(
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 1),
            nn.Sigmoid()
        )
        
        # Head 2 (Feasibility Classification)
        self.feasibility_head = nn.Sequential(
            nn.Linear(32, 16),
            nn.ReLU(),
            nn.Linear(16, 3)
        )

    def forward(self, x):
        features = self.backbone(x)
        
        # Risk regression output scaled to [0, 100]
        risk_out = self.risk_head(features) * 100.0
        
        # Feasibility classification output (logits)
        feasibility_out = self.feasibility_head(features)
        
        return risk_out, feasibility_out
