from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, String
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class UserBehavior(Base):
    """用户行为日志表"""
    __tablename__ = "user_behaviors"

    behavior_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=True, index=True)
    behavior_type = Column(String(50), nullable=False, index=True)  # browse/collect/add_cart/purchase/comment
    category = Column(String(100), nullable=True)  # 行为发生时涉及的品类
    brand = Column(String(100), nullable=True)
    price = Column(Float, nullable=True)
    quantity = Column(Integer, default=1)
    amount = Column(Float, nullable=True)  # 行为涉及的金额
    device_type = Column(String(20), nullable=True)  # mobile/pc
    channel = Column(String(50), nullable=True)  # 渠道来源
    session_id = Column(String(100), nullable=True)
    duration = Column(Integer, nullable=True)  # 停留时长（秒）
    behavior_time = Column(DateTime, default=datetime.now, index=True)
    create_time = Column(DateTime, default=datetime.now)

    # 关系
    user = relationship("User", back_populates="behaviors")

    def __repr__(self):
        return f"<UserBehavior {self.behavior_type} by User {self.user_id}>"
