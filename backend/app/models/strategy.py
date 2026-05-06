from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class MarketingStrategy(Base):
    """营销策略表"""
    __tablename__ = "marketing_strategies"

    strategy_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)

    # 策略基本信息
    segment_name = Column(String(100), nullable=True)  # 所属用户群
    rfm_level = Column(String(50), nullable=True)  # RFM等级

    # 触达策略
    recommended_channel = Column(String(50), nullable=True)  # 推荐触达渠道
    recommended_time = Column(String(50), nullable=True)  # 推荐触达时间

    # 商品策略
    recommended_category = Column(String(200), nullable=True)  # 推荐品类
    recommended_products_json = Column(Text, nullable=True)  # 推荐商品列表

    # 优惠策略
    discount_type = Column(String(50), nullable=True)  # 优惠类型
    discount_strategy = Column(String(200), nullable=True)  # 优惠策略描述
    suggested_discount = Column(Float, nullable=True)  # 建议折扣力度

    # 运营目标
    operation_goal = Column(String(50), nullable=True)  # 拉新/促活/转化/复购/留存

    # 策略解释
    strategy_rationale = Column(Text, nullable=True)  # 策略生成逻辑说明

    # 预期效果
    expected_ctr = Column(Float, nullable=True)  # 预期点击率
    expected_cvr = Column(Float, nullable=True)  # 预期转化率
    expected_roi = Column(Float, nullable=True)  # 预期ROI

    # 优先级
    priority = Column(Integer, default=1)  # 1-5优先级

    # 状态
    is_implemented = Column(Integer, default=0)  # 0未执行/1已执行
    implement_time = Column(DateTime, nullable=True)

    generate_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    user = relationship("User", back_populates="strategies")

    def __repr__(self):
        return f"<MarketingStrategy for User {self.user_id}: {self.operation_goal}>"
