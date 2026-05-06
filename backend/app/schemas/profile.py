from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class ProfileTag(BaseModel):
    """画像标签"""
    tag_name: str
    tag_value: str
    tag_source: str  # 如何得出的
    confidence: float = 1.0


class ProfileGenerateRequest(BaseModel):
    """画像生成请求"""
    user_id: Optional[int] = None


class ProfileResponse(BaseModel):
    """用户画像响应"""
    user_id: int
    username: Optional[str] = None

    # 基础属性
    gender: Optional[str] = None
    age_group: Optional[str] = None
    province: Optional[str] = None

    # 活跃度
    activity_level: Optional[str] = None

    # 消费行为
    consumption_frequency: Optional[str] = None
    avg_order_amount: float = 0.0
    price_level: Optional[str] = None

    # 偏好
    favorite_category: Optional[str] = None
    favorite_brand: Optional[str] = None
    price_sensitivity: Optional[str] = None
    preferred_time_slot: Optional[str] = None

    # 行为统计
    total_orders: int = 0
    total_spent: float = 0.0
    total_browse: int = 0
    total_collect: int = 0
    total_cart: int = 0
    conversion_rate: float = 0.0

    # 标签列表（包含来源解释）
    tags: List[ProfileTag] = []

    generate_time: datetime

    class Config:
        from_attributes = True


class ProfileListResponse(BaseModel):
    """画像列表响应"""
    total: int
    profiles: List[ProfileResponse]
