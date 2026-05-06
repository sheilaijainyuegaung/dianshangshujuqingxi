from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class RFMRequest(BaseModel):
    """RFM评估请求"""
    pass


class RFMScoreItem(BaseModel):
    """RFM评分项"""
    user_id: int
    username: Optional[str] = None

    # 基础RFM
    recency: int
    recency_score: int
    frequency: int
    frequency_score: int
    monetary: float
    monetary_score: int

    # 扩展指标
    scene_contribution: float
    scene_score: int
    interaction_frequency: int
    interaction_score: int

    # 综合评分
    total_score: float
    rfm_level: str
    level_description: str

    class Config:
        from_attributes = True


class RFMResponse(BaseModel):
    """RFM响应"""
    total_users: int
    level_distribution: Dict[str, int]
    scores: List[RFMScoreItem]


class RFMLevelStats(BaseModel):
    """RFM等级统计"""
    level_name: str
    level_description: str
    user_count: int
    percentage: float
    avg_recency: float
    avg_frequency: float
    avg_monetary: float
    avg_total_score: float


class RFMLevelResponse(BaseModel):
    """RFM等级响应"""
    levels: List[RFMLevelStats]
    total_users: int
