"""
用户分群算法 - KMeans聚类
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from typing import Dict, List, Tuple, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from app.models import User, UserProfile, UserSegment


class UserCluster:
    """用户聚类分群"""

    # 预设分群名称模板
    SEGMENT_NAMES = {
        0: "高价值活跃用户",
        1: "高浏览低转化用户",
        2: "价格敏感型用户",
        3: "沉睡待唤醒用户",
        4: "中等价值用户",
        5: "潜力新用户",
        6: "忠诚VIP用户",
        7: "随机消费用户"
    }

    SEGMENT_DESCRIPTIONS = {
        0: "消费金额高、下单频率高、活跃度高，是平台核心用户群体",
        1: "浏览和加购行为频繁但转化率较低，需要优化推荐和促销策略",
        2: "对价格敏感度高，倾向于购买高性价比商品，关注优惠活动",
        3: "长时间未活跃，可能已流失或被竞品吸引，需要召回",
        4: "各项指标处于中等水平，有提升空间",
        5: "注册时间较短，消费和互动行为较少，有培养价值",
        6: "累计消费金额最高，购买频次高，是平台的忠实VIP",
        7: "消费行为规律性不强，需要通过个性化推荐引导"
    }

    def __init__(self, db: Session):
        self.db = db
        self.scaler = StandardScaler()
        self.model = None
        self.n_clusters = 5

    def prepare_features(self) -> pd.DataFrame:
        """准备聚类特征"""
        # 从数据库获取用户画像数据
        profiles = self.db.query(UserProfile).all()

        data = []
        for p in profiles:
            data.append({
                "user_id": p.user_id,
                "total_orders": p.total_orders or 0,
                "total_spent": p.total_spent or 0,
                "avg_order_amount": p.avg_order_amount or 0,
                "total_browse": p.total_browse or 0,
                "total_collect": p.total_collect or 0,
                "total_cart": p.total_cart or 0,
                "conversion_rate": p.conversion_rate or 0
            })

        df = pd.DataFrame(data)

        if len(df) == 0:
            # 如果没有画像数据，生成模拟特征
            users = self.db.query(User).all()
            data = []
            for u in users:
                data.append({
                    "user_id": u.user_id,
                    "total_orders": int(u.total_spent / 200) if u.total_spent > 0 else 0,
                    "total_spent": u.total_spent,
                    "avg_order_amount": u.total_spent / max(int(u.total_spent / 200), 1) if u.total_spent > 0 else 0,
                    "total_browse": np.random.randint(10, 500),
                    "total_collect": np.random.randint(0, 50),
                    "total_cart": np.random.randint(0, 30),
                    "conversion_rate": np.random.uniform(0.01, 0.3)
                })
            df = pd.DataFrame(data)

        return df

    def calculate_extended_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算扩展特征"""
        # 活动评分的计算频率加权
        df["activity_score"] = (
            df["total_browse"] * 0.1 +
            df["total_collect"] * 0.3 +
            df["total_cart"] * 0.3 +
            df["total_orders"] * 1.0
        )

        # 品类多样性（简化版：用订单数和浏览品类数的比值估算）
        df["category_diversity"] = np.minimum(df["total_orders"] / 5, 1.0)

        # 价格敏感度（用转化率和客单价的对比估算）
        df["price_sensitivity"] = 1 - (df["conversion_rate"] * df["avg_order_amount"] / 100)

        return df

    def find_optimal_k(self, X: np.ndarray, max_k: int = 8) -> int:
        """使用轮廓系数找最优K值"""
        best_k = 2
        best_score = -1

        for k in range(2, min(max_k + 1, len(X))):
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = kmeans.fit_predict(X)

            score = silhouette_score(X, labels)
            if score > best_score:
                best_score = score
                best_k = k

        return best_k

    def train(self, n_clusters: int = 5) -> Dict:
        """训练聚类模型"""
        self.n_clusters = n_clusters

        # 准备特征
        df = self.prepare_features()
        df = self.calculate_extended_features(df)

        # 选择聚类特征
        feature_cols = [
            "total_orders", "total_spent", "avg_order_amount",
            "activity_score", "category_diversity", "price_sensitivity",
            "conversion_rate"
        ]

        X = df[feature_cols].values

        # 标准化
        X_scaled = self.scaler.fit_transform(X)

        # 训练模型
        self.model = KMeans(n_clusters=self.n_clusters, random_state=42, n_init=10)
        self.labels = self.model.fit_predict(X_scaled)

        df["cluster"] = self.labels

        # 计算各簇特征
        cluster_stats = []
        for i in range(self.n_clusters):
            cluster_df = df[df["cluster"] == i]
            stats = {
                "cluster_label": i,
                "user_count": len(cluster_df),
                "avg_order_amount": cluster_df["avg_order_amount"].mean(),
                "avg_order_frequency": cluster_df["total_orders"].mean(),
                "avg_activity_score": cluster_df["activity_score"].mean(),
                "avg_category_diversity": cluster_df["category_diversity"].mean(),
                "avg_price_sensitivity": cluster_df["price_sensitivity"].mean()
            }
            cluster_stats.append(stats)

        # 为每个簇生成名称
        segment_names = self._assign_segment_names(cluster_stats)

        return {
            "total_users": len(df),
            "cluster_stats": cluster_stats,
            "segment_names": segment_names,
            "feature_importance": feature_cols
        }

    def _assign_segment_names(self, cluster_stats: List[Dict]) -> Dict[int, str]:
        """根据簇特征自动分配分群名称"""
        if len(cluster_stats) <= len(self.SEGMENT_NAMES):
            # 直接映射
            return {s["cluster_label"]: self.SEGMENT_NAMES[i] for i, s in enumerate(cluster_stats)}

        # 更智能的命名逻辑
        names = {}
        sorted_stats = sorted(cluster_stats, key=lambda x: (
            x["avg_order_amount"] * x["avg_activity_score"]
        ), reverse=True)

        # 最高价值用户
        names[sorted_stats[0]["cluster_label"]] = "高价值活跃用户"

        # 最高浏览低转化
        low_conv = [s for s in cluster_stats if s["avg_activity_score"] > 50 and s["avg_order_amount"] < 200]
        if low_conv:
            names[low_conv[0]["cluster_label"]] = "高浏览低转化用户"

        # 价格敏感型
        high_sens = [s for s in cluster_stats if s["avg_price_sensitivity"] > 0.7]
        if high_sens:
            names[high_sens[0]["cluster_label"]] = "价格敏感型用户"

        # 沉睡用户
        low_activity = [s for s in cluster_stats if s["avg_activity_score"] < 10]
        if low_activity:
            names[low_activity[0]["cluster_label"]] = "沉睡待唤醒用户"

        # 中等价值
        medium = [s for s in cluster_stats if s not in [names.get(k) for k in names.keys()]]
        for i, s in enumerate(medium[:2]):
            names[s["cluster_label"]] = list(self.SEGMENT_NAMES.values())[i + 4]

        # 剩余的用通用名称
        used = set(names.keys())
        for s in cluster_stats:
            if s["cluster_label"] not in used:
                names[s["cluster_label"]] = f"用户群_{s['cluster_label']}"

        return names

    def save_segments(self, segment_names: Dict[int, str]) -> int:
        """保存分群结果到数据库"""
        # 获取用户画像
        profiles = self.db.query(UserProfile).all()
        profile_dict = {p.user_id: p for p in profiles}

        # 清除旧分群
        self.db.query(UserSegment).delete()

        # 重新获取数据并保存
        df = self.prepare_features()
        df = self.calculate_extended_features(df)

        # 确保模型已训练
        if self.model is None:
            self.train(self.n_clusters)

        feature_cols = ["total_orders", "total_spent", "avg_order_amount",
                        "activity_score", "category_diversity", "price_sensitivity",
                        "conversion_rate"]
        X = df[feature_cols].values
        X_scaled = self.scaler.transform(X)
        labels = self.model.predict(X_scaled)

        count = 0
        for idx, row in df.iterrows():
            user_id = int(row["user_id"])
            cluster_label = int(labels[idx])

            profile = profile_dict.get(user_id)

            segment = UserSegment(
                user_id=user_id,
                segment_name=segment_names.get(cluster_label, f"用户群_{cluster_label}"),
                segment_description=self.SEGMENT_DESCRIPTIONS.get(cluster_label, ""),
                cluster_label=cluster_label,
                avg_order_amount=row["avg_order_amount"],
                order_frequency=row["total_orders"],
                activity_score=row["activity_score"],
                category_diversity=row["category_diversity"],
                price_sensitivity=row["price_sensitivity"],
                segment_stats_json=str({
                    "total_orders": int(row["total_orders"]),
                    "total_spent": float(row["total_spent"]),
                    "avg_order_amount": float(row["avg_order_amount"]),
                    "activity_score": float(row["activity_score"])
                })
            )
            self.db.add(segment)
            count += 1

        self.db.commit()
        return count

    def get_segment_results(self) -> Dict:
        """获取分群结果"""
        segments = self.db.query(UserSegment).all()

        # 按分群聚合
        segment_groups = {}
        for s in segments:
            if s.segment_name not in segment_groups:
                segment_groups[s.segment_name] = {
                    "cluster_label": s.cluster_label,
                    "segment_name": s.segment_name,
                    "segment_description": s.segment_description,
                    "user_count": 0,
                    "users": []
                }
            segment_groups[s.segment_name]["user_count"] += 1
            segment_groups[s.segment_name]["users"].append(s.user_id)

        return {
            "total_users": len(segments),
            "segments": list(segment_groups.values())
        }

    @property
    def labels_(self):
        """获取聚类标签"""
        if not hasattr(self, '_labels'):
            # 重新计算
            df = self.prepare_features()
            df = self.calculate_extended_features(df)
            feature_cols = ["total_orders", "total_spent", "avg_order_amount",
                           "activity_score", "category_diversity", "price_sensitivity"]
            X = df[feature_cols].values
            X_scaled = self.scaler.fit_transform(X)
            self._labels = self.model.predict(X_scaled) if self.model else []
        return self._labels
