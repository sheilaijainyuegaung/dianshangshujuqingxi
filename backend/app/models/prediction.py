from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class UserPrediction(Base):
    """用户消费倾向预测表"""
    __tablename__ = "user_predictions"

    prediction_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)

    # 预测结果
    purchase_probability = Column(Float, default=0.0)  # 购买概率 0-1
    repurchase_probability = Column(Float, default=0.0)  # 复购概率 0-1

    # 预测品类
    predicted_category = Column(String(100), nullable=True)  # 预测购买品类
    predicted_categories_json = Column(Text, nullable=True)  # 多品类概率

    # 建议
    activation_suggestion = Column(String(20), nullable=True)  # 建议促活 是/否
    churn_risk = Column(String(20), nullable=True)  # 流失风险 高/中/低

    # 模型信息
    model_name = Column(String(50), default="LSTM")
    model_version = Column(String(20), nullable=True)
    confidence = Column(Float, default=0.0)  # 预测置信度

    # 解释
    prediction_explanation = Column(Text, nullable=True)  # 预测解释

    # 预测时间范围
    prediction_horizon = Column(Integer, default=7)  # 预测天数

    # 特征重要性
    feature_importance_json = Column(Text, nullable=True)

    generate_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    user = relationship("User", back_populates="predictions")

    def __repr__(self):
        return f"<UserPrediction for User {self.user_id}: {self.purchase_probability:.2%}>"
