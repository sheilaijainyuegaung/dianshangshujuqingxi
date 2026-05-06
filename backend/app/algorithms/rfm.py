"""
改进型RFM用户价值评估算法
在传统RFM基础上加入场景贡献度和互动频率
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
from sqlalchemy.orm import Session

from app.models import User, Order, UserBehavior, UserRFMScore


class ImprovedRFM:
    """改进型RFM用户价值评估"""

    # 用户等级定义
    LEVELS = {
        "核心高价值用户": {
            "description": "最近消费近、频率高、金额大、互动活跃，是平台核心资产",
            "color": "#FFD700"  # 金色
        },
        "重点发展用户": {
            "description": "消费能力较强，有发展潜力，需要重点培养",
            "color": "#C0C0C0"  # 银色
        },
        "一般维系用户": {
            "description": "各项指标中等，需要通过运营手段提升价值",
            "color": "#CD7F32"  # 铜色
        },
        "流失风险用户": {
            "description": "长时间未消费，价值下降，有流失风险",
            "color": "#808080"  # 灰色
        }
    }

    def __init__(self, db: Session):
        self.db = db
        self.reference_date = datetime.now()

    def calculate_rfm(self) -> pd.DataFrame:
        """计算RFM指标"""
        # 获取所有用户
        users = self.db.query(User).all()
        user_ids = [u.user_id for u in users]

        # 获取订单数据
        orders = self.db.query(Order).filter(
            Order.user_id.in_(user_ids),
            Order.is_deleted == False
        ).all()

        # 获取行为数据（用于计算互动频率）
        behaviors = self.db.query(UserBehavior).filter(
            UserBehavior.user_id.in_(user_ids)
        ).all()

        # 构建DataFrame
        order_df = pd.DataFrame([{
            "user_id": o.user_id,
            "order_time": o.order_time,
            "actual_amount": o.actual_amount
        } for o in orders])

        behavior_df = pd.DataFrame([{
            "user_id": b.user_id,
            "behavior_time": b.behavior_time,
            "behavior_type": b.behavior_type
        } for b in behaviors])

        # 计算RFM
        rfm_data = []

        for user_id in user_ids:
            user_orders = order_df[order_df["user_id"] == user_id] if len(order_df) > 0 else pd.DataFrame()
            user_behaviors = behavior_df[behavior_df["user_id"] == user_id] if len(behavior_df) > 0 else pd.DataFrame()

            # Recency: 最近一次消费距今天数
            if len(user_orders) > 0:
                last_order_time = user_orders["order_time"].max()
                recency = (self.reference_date - last_order_time).days
                first_order_time = user_orders["order_time"].min()
                # 计算平均下单间隔
                order_times = user_orders["order_time"].sort_values()
                intervals = order_times.diff().dropna()
                avg_interval = intervals.dt.days.mean() if len(intervals) > 0 else 0
            else:
                last_order_time = None
                recency = 999  # 从未消费
                first_order_time = None
                avg_interval = 0

            # Frequency: 消费频率（订单数）
            frequency = len(user_orders)

            # Monetary: 消费金额
            monetary = user_orders["actual_amount"].sum() if len(user_orders) > 0 else 0

            # Scene Contribution: 场景贡献度（简化版：购买行为占比）
            total_behaviors = len(user_behaviors)
            purchase_behaviors = len(user_behaviors[user_behaviors["behavior_type"] == "purchase"]) if total_behaviors > 0 else 0
            scene_contribution = purchase_behaviors / total_behaviors if total_behaviors > 0 else 0

            # Interaction Frequency: 互动频率（浏览+收藏+加购次数）
            interaction_types = ["browse", "collect", "add_cart"]
            interaction_frequency = len(user_behaviors[
                user_behaviors["behavior_type"].isin(interaction_types)
            ]) if total_behaviors > 0 else 0

            rfm_data.append({
                "user_id": user_id,
                "recency": recency,
                "frequency": frequency,
                "monetary": monetary,
                "scene_contribution": scene_contribution,
                "interaction_frequency": interaction_frequency,
                "last_order_date": last_order_time,
                "first_order_date": first_order_time,
                "avg_order_interval": avg_interval
            })

        return pd.DataFrame(rfm_data)

    def score_rfm(self, rfm_df: pd.DataFrame) -> pd.DataFrame:
        """对RFM各指标进行评分（1-5分）"""
        df = rfm_df.copy()

        # Recency评分（越小越好，所以反向）
        df["recency_score"] = pd.cut(
            df["recency"],
            bins=[-1, 7, 30, 90, 180, float("inf")],
            labels=[5, 4, 3, 2, 1]
        ).astype(float)

        # Frequency评分（越大越好）
        df["frequency_score"] = pd.cut(
            df["frequency"],
            bins=[-1, 1, 3, 6, 10, float("inf")],
            labels=[1, 2, 3, 4, 5]
        ).astype(float)

        # Monetary评分（越大越好）
        monetary_quantiles = df["monetary"].quantile([0.2, 0.4, 0.6, 0.8])
        # 处理重复的分位数
        unique_quantiles = sorted(set(monetary_quantiles.values.tolist()))
        # 确保有足够的分位点
        while len(unique_quantiles) < 4:
            unique_quantiles.append(unique_quantiles[-1] + 1 if unique_quantiles else 1)
        bins = [-1] + unique_quantiles[:4] + [float("inf")]
        df["monetary_score"] = pd.cut(
            df["monetary"],
            bins=bins,
            labels=[1, 2, 3, 4, 5],
            duplicates='drop'
        ).astype(float)

        # Scene评分（越大越好）
        df["scene_score"] = pd.cut(
            df["scene_contribution"],
            bins=[-1, 0.05, 0.1, 0.2, 0.3, float("inf")],
            labels=[1, 2, 3, 4, 5]
        ).astype(float)

        # Interaction评分（越大越好）
        df["interaction_score"] = pd.cut(
            df["interaction_frequency"],
            bins=[-1, 5, 20, 50, 100, float("inf")],
            labels=[1, 2, 3, 4, 5]
        ).astype(float)

        # 填充NaN
        df = df.fillna(1)

        # 计算总分（加权）
        weights = {
            "recency": 0.25,
            "frequency": 0.25,
            "monetary": 0.25,
            "scene": 0.125,
            "interaction": 0.125
        }

        df["total_score"] = (
            df["recency_score"] * weights["recency"] +
            df["frequency_score"] * weights["frequency"] +
            df["monetary_score"] * weights["monetary"] +
            df["scene_score"] * weights["scene"] +
            df["interaction_score"] * weights["interaction"]
        )

        # 确定用户等级
        df["rfm_level"] = df["total_score"].apply(self._get_level)

        return df

    def _get_level(self, total_score: float) -> str:
        """根据总分确定用户等级"""
        if total_score >= 4.5:
            return "核心高价值用户"
        elif total_score >= 3.5:
            return "重点发展用户"
        elif total_score >= 2.5:
            return "一般维系用户"
        else:
            return "流失风险用户"

    def get_level_description(self, level: str) -> str:
        """获取等级描述"""
        return self.LEVELS.get(level, {}).get("description", "")

    def run(self) -> Tuple[pd.DataFrame, Dict]:
        """运行完整RFM分析"""
        # 计算RFM指标
        rfm_df = self.calculate_rfm()

        # 评分
        scored_df = self.score_rfm(rfm_df)

        # 统计各等级分布
        level_dist = scored_df["rfm_level"].value_counts().to_dict()

        # 计算各等级平均指标
        level_stats = {}
        for level in self.LEVELS.keys():
            level_data = scored_df[scored_df["rfm_level"] == level]
            if len(level_data) > 0:
                level_stats[level] = {
                    "user_count": len(level_data),
                    "avg_recency": level_data["recency"].mean(),
                    "avg_frequency": level_data["frequency"].mean(),
                    "avg_monetary": level_data["monetary"].mean(),
                    "avg_total_score": level_data["total_score"].mean()
                }
            else:
                level_stats[level] = {
                    "user_count": 0,
                    "avg_recency": 0,
                    "avg_frequency": 0,
                    "avg_monetary": 0,
                    "avg_total_score": 0
                }

        return scored_df, {"level_distribution": level_dist, "level_stats": level_stats}

    def save_results(self, scored_df: pd.DataFrame) -> int:
        """保存RFM结果到数据库"""
        # 清除旧数据
        self.db.query(UserRFMScore).delete()

        count = 0
        for _, row in scored_df.iterrows():
            # 处理日期字段 - pandas会将None转换为nan或特定值
            last_order = row["last_order_date"]
            first_order = row["first_order_date"]

            # 检查是否是有效的日期，如果不是就设为None
            try:
                if pd.isna(last_order) or not isinstance(last_order, datetime):
                    last_order = None
            except:
                last_order = None

            try:
                if pd.isna(first_order) or not isinstance(first_order, datetime):
                    first_order = None
            except:
                first_order = None

            rfm_score = UserRFMScore(
                user_id=int(row["user_id"]),
                recency=int(row["recency"]),
                recency_score=int(row["recency_score"]),
                frequency=int(row["frequency"]),
                frequency_score=int(row["frequency_score"]),
                monetary=float(row["monetary"]),
                monetary_score=int(row["monetary_score"]),
                scene_contribution=float(row["scene_contribution"]),
                scene_score=int(row["scene_score"]),
                interaction_frequency=int(row["interaction_frequency"]),
                interaction_score=int(row["interaction_score"]),
                total_score=float(row["total_score"]),
                rfm_level=row["rfm_level"],
                level_description=self.get_level_description(row["rfm_level"]),
                last_order_date=last_order,
                first_order_date=first_order,
                avg_order_interval=float(row["avg_order_interval"])
            )
            self.db.add(rfm_score)
            count += 1

        self.db.commit()
        return count

    def get_results(self) -> List[Dict]:
        """获取RFM结果"""
        rfm_scores = self.db.query(UserRFMScore).all()
        return [{
            "user_id": r.user_id,
            "recency": r.recency,
            "recency_score": r.recency_score,
            "frequency": r.frequency,
            "frequency_score": r.frequency_score,
            "monetary": r.monetary,
            "monetary_score": r.monetary_score,
            "scene_contribution": r.scene_contribution,
            "scene_score": r.scene_score,
            "interaction_frequency": r.interaction_frequency,
            "interaction_score": r.interaction_score,
            "total_score": r.total_score,
            "rfm_level": r.rfm_level,
            "level_description": r.level_description
        } for r in rfm_scores]
