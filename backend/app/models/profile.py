from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class UserProfile(Base):
    """用户画像表"""
    __tablename__ = "user_profiles"

    profile_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, unique=True, index=True)

    # 基础属性
    gender = Column(String(10), nullable=True)
    age_group = Column(String(20), nullable=True)  # 18-24/25-34/35-44/45-54/55+
    province = Column(String(50), nullable=True)

    # 活跃度标签
    activity_level = Column(String(20), nullable=True)  # 高活跃/中活跃/低活跃/沉睡

    # 消费行为标签
    consumption_frequency = Column(String(20), nullable=True)  # 高频/中频/低频/偶尔
    avg_order_amount = Column(Float, default=0.0)  # 平均客单价
    price_level = Column(String(20), nullable=True)  # 高/中/低

    # 偏好标签
    favorite_category = Column(String(100), nullable=True)  # 偏好品类
    favorite_brand = Column(String(100), nullable=True)  # 偏好品牌
    price_sensitivity = Column(String(20), nullable=True)  # 价格敏感度 高/中/低
    preferred_time_slot = Column(String(20), nullable=True)  # 偏好时段 上午/下午/晚上

    # 行为统计
    total_orders = Column(Integer, default=0)  # 累计订单数
    total_spent = Column(Float, default=0.0)  # 累计消费
    total_browse = Column(Integer, default=0)  # 浏览次数
    total_collect = Column(Integer, default=0)  # 收藏次数
    total_cart = Column(Integer, default=0)  # 加购次数
    conversion_rate = Column(Float, default=0.0)  # 转化率

    # 特征数据（JSON格式，存储完整特征向量）
    features_json = Column(Text, nullable=True)

    # 画像生成时间
    generate_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    user = relationship("User", back_populates="profile")

    def __repr__(self):
        return f"<UserProfile for User {self.user_id}>"
