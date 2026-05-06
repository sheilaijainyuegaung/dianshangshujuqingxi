from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class SegmentRequest(BaseModel):
    """用户分群请求"""
    n_clusters: int = 5  # 聚类数量


class SegmentUserItem(BaseModel):
    """分群用户项"""
    user_id: int
    username: Optional[str] = None
    segment_name: str
    segment_description: Optional[str] = None
    cluster_label: int
    avg_order_amount: float = 0.0
    order_frequency: float = 0.0
    activity_score: float = 0.0


class SegmentResponse(BaseModel):
    """分群响应"""
    total_users: int
    segments: List[SegmentUserItem]


class SegmentStats(BaseModel):
    """分群统计"""
    cluster_label: int
    segment_name: str
    segment_description: str
    user_count: int
    percentage: float
    avg_order_amount: float
    avg_order_frequency: float
    avg_activity_score: float
    avg_category_diversity: float
    avg_price_sensitivity: float


class SegmentStatsResponse(BaseModel):
    """分群统计响应"""
    total_users: int
    segment_stats: List[SegmentStats]
    segment_distribution: Dict[int, int]  # cluster_label -> count
