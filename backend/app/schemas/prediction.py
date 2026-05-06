from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class PredictionTrainRequest(BaseModel):
    """模型训练请求"""
    epochs: int = 10
    batch_size: int = 32
    test_size: float = 0.2


class PredictionItem(BaseModel):
    """预测项"""
    user_id: int
    username: Optional[str] = None
    purchase_probability: float
    repurchase_probability: float
    predicted_category: Optional[str] = None
    predicted_categories: Dict[str, float] = {}
    activation_suggestion: str
    churn_risk: str
    prediction_explanation: Optional[str] = None
    confidence: float

    class Config:
        from_attributes = True


class PredictionResponse(BaseModel):
    """预测响应"""
    total_users: int
    model_name: str
    model_version: str
    high_potential_users: int
    predictions: List[PredictionItem]


class ModelInfo(BaseModel):
    """模型信息"""
    model_name: str
    model_version: str
    accuracy: Optional[float] = None
    loss: Optional[float] = None
    train_samples: int
    test_samples: int
    training_time: float
    feature_count: int
