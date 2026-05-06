from sqlalchemy import Column, Integer, String, Float, DateTime, Date, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class User(Base):
    """用户表"""
    __tablename__ = "users"

    user_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    gender = Column(String(10), nullable=True)  # 男/女/未知
    age = Column(Integer, nullable=True)
    birthday = Column(Date, nullable=True)
    province = Column(String(50), nullable=True)
    city = Column(String(50), nullable=True)
    register_time = Column(DateTime, default=datetime.now)
    last_login_time = Column(DateTime, nullable=True)
    user_level = Column(String(20), default="普通会员")  # 普通会员/银牌/金牌/钻石
    is_active = Column(Boolean, default=True)
    total_spent = Column(Float, default=0.0)  # 累计消费
    create_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    orders = relationship("Order", back_populates="user")
    behaviors = relationship("UserBehavior", back_populates="user")
    profile = relationship("UserProfile", back_populates="user", uselist=False)
    segments = relationship("UserSegment", back_populates="user")
    rfm_scores = relationship("UserRFMScore", back_populates="user", uselist=False)
    predictions = relationship("UserPrediction", back_populates="user")
    strategies = relationship("MarketingStrategy", back_populates="user")

    def __repr__(self):
        return f"<User {self.username}>"
