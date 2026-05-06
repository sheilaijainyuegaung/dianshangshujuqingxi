from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Campaign(Base):
    """营销活动表"""
    __tablename__ = "campaigns"

    campaign_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    campaign_name = Column(String(200), nullable=False)
    campaign_type = Column(String(50), nullable=False)  # coupon/discount/flash_sale/gift
    description = Column(Text, nullable=True)

    # 活动规则
    target_segment = Column(String(100), nullable=True)  # 目标人群
    discount_rule = Column(String(200), nullable=True)  # 优惠规则
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    budget = Column(Float, nullable=True)
    budget_used = Column(Float, default=0.0)

    # 活动状态
    status = Column(String(20), default="draft")  # draft/running/paused/finished
    total_target_users = Column(Integer, default=0)  # 目标用户数

    # 效果指标
    exposure_count = Column(Integer, default=0)  # 曝光量
    click_count = Column(Integer, default=0)  # 点击量
    conversion_count = Column(Integer, default=0)  # 转化量
    revenue = Column(Float, default=0.0)  # 带来收入

    create_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f"<Campaign {self.campaign_name}>"
