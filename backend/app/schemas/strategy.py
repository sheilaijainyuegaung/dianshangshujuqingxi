from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class StrategyRequest(BaseModel):
    """营销策略生成请求"""
    user_id: Optional[int] = None
    segment_name: Optional[str] = None
    generate_all: bool = True


class StrategyItem(BaseModel):
    """策略项"""
    user_id: int
    username: Optional[str] = None
    segment_name: Optional[str] = None
    rfm_level: Optional[str] = None

    # 触达策略
    recommended_channel: str
    recommended_time: str

    # 商品策略
    recommended_category: str
    recommended_products: List[str] = []

    # 优惠策略
    discount_type: str
    discount_strategy: str
    suggested_discount: float

    # 运营目标
    operation_goal: str

    # 策略解释
    strategy_rationale: str

    # 预期效果
    expected_ctr: float
    expected_cvr: float
    expected_roi: float

    priority: int

    class Config:
        from_attributes = True


class StrategyResponse(BaseModel):
    """策略响应"""
    total_strategies: int
    strategies: List[StrategyItem]


class SegmentStrategySummary(BaseModel):
    """分群策略摘要"""
    segment_name: str
    strategy_count: int
    top_channels: List[str]
    top_goals: List[str]
    avg_expected_roi: float
