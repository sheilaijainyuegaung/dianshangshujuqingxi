from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class UserSegment(Base):
    """用户分群表"""
    __tablename__ = "user_segments"

    segment_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    segment_name = Column(String(100), nullable=False)  # 分群名称
    segment_description = Column(Text, nullable=True)  # 分群描述
    cluster_label = Column(Integer, nullable=False)  # 聚类标签 0/1/2/3/4

    # 该用户在此分群中的特征值
    avg_order_amount = Column(Float, default=0.0)
    order_frequency = Column(Float, default=0.0)
    activity_score = Column(Float, default=0.0)
    category_diversity = Column(Float, default=0.0)
    price_sensitivity = Column(Float, default=0.0)

    # 分群统计特征
    segment_stats_json = Column(Text, nullable=True)

    generate_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    user = relationship("User", back_populates="segments")

    def __repr__(self):
        return f"<UserSegment {self.segment_name} for User {self.user_id}>"
