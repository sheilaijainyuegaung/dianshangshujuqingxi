from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class UserRFMScore(Base):
    """用户RFM评分表（改进版）"""
    __tablename__ = "user_rfm_scores"

    rfm_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, unique=True, index=True)

    # 基础RFM
    recency = Column(Integer, default=0)  # 最近一次消费距今天数
    recency_score = Column(Integer, default=0)  # R评分 1-5

    frequency = Column(Integer, default=0)  # 消费频率（订单数）
    frequency_score = Column(Integer, default=0)  # F评分 1-5

    monetary = Column(Float, default=0.0)  # 消费金额
    monetary_score = Column(Integer, default=0)  # M评分 1-5

    # 扩展指标
    scene_contribution = Column(Float, default=0.0)  # 场景贡献度
    scene_score = Column(Integer, default=0)  # S评分 1-5

    interaction_frequency = Column(Integer, default=0)  # 互动频率
    interaction_score = Column(Integer, default=0)  # I评分 1-5

    # 综合评分
    total_score = Column(Float, default=0.0)
    rfm_level = Column(String(50), nullable=True)  # 用户价值等级

    # 价值等级说明
    level_description = Column(String(200), nullable=True)

    # 明细数据
    last_order_date = Column(DateTime, nullable=True)
    first_order_date = Column(DateTime, nullable=True)
    avg_order_interval = Column(Float, default=0.0)  # 平均下单间隔天数

    generate_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    user = relationship("User", back_populates="rfm_scores")

    def __repr__(self):
        return f"<UserRFMScore for User {self.user_id}: Level {self.rfm_level}>"
