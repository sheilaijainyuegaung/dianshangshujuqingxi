from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    username: str
    gender: Optional[str] = None
    age: Optional[int] = None
    province: Optional[str] = None
    city: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserUpdate(BaseModel):
    gender: Optional[str] = None
    age: Optional[int] = None
    province: Optional[str] = None
    city: Optional[str] = None
    user_level: Optional[str] = None
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    user_id: int
    user_level: str
    is_active: bool
    total_spent: float
    register_time: datetime
    last_login_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class UserDetailResponse(UserResponse):
    """用户详情响应，包含关联统计数据"""
    total_orders: int = 0
    avg_order_amount: float = 0.0
    last_order_date: Optional[datetime] = None

    class Config:
        from_attributes = True
