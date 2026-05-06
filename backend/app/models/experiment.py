from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from datetime import datetime
from app.database import Base


class ExperimentResult(Base):
    """A/B测试实验结果表"""
    __tablename__ = "experiment_results"

    experiment_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    experiment_name = Column(String(200), nullable=False)

    # 实验分组
    group_a_name = Column(String(100), default="对照组")
    group_b_name = Column(String(100), default="实验组")

    # 样本量
    group_a_size = Column(Integer, default=0)  # 对照组样本数
    group_b_size = Column(Integer, default=0)  # 实验组样本数

    # A组效果指标
    group_a_ctr = Column(Float, default=0.0)  # 点击率
    group_a_cvr = Column(Float, default=0.0)  # 转化率
    group_a_repurchase_rate = Column(Float, default=0.0)  # 复购率
    group_a_roi = Column(Float, default=0.0)  # ROI
    group_a_avg_order_amount = Column(Float, default=0.0)  # 平均客单价
    group_a_revenue = Column(Float, default=0.0)  # 总收入

    # B组效果指标
    group_b_ctr = Column(Float, default=0.0)
    group_b_cvr = Column(Float, default=0.0)
    group_b_repurchase_rate = Column(Float, default=0.0)
    group_b_roi = Column(Float, default=0.0)
    group_b_avg_order_amount = Column(Float, default=0.0)
    group_b_revenue = Column(Float, default=0.0)

    # 增量效果 (B - A)
    uplift_ctr = Column(Float, default=0.0)  # CTR增量
    uplift_cvr = Column(Float, default=0.0)  # CVR增量
    uplift_repurchase = Column(Float, default=0.0)  # 复购率增量
    uplift_roi = Column(Float, default=0.0)  # ROI增量

    # 统计显著性
    p_value = Column(Float, nullable=True)  # P值
    confidence_level = Column(Float, default=0.95)  # 置信度
    is_significant = Column(Integer, default=0)  # 是否显著 0/1

    # 实验状态
    status = Column(String(20), default="running")  # running/finished
    start_time = Column(DateTime, default=datetime.now)
    end_time = Column(DateTime, nullable=True)

    # 结论
    conclusion = Column(Text, nullable=True)
    recommendation = Column(Text, nullable=True)

    create_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    def __repr__(self):
        return f"<Experiment {self.experiment_name}>"
