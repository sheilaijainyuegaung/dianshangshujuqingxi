"""
用户画像构建算法
基于规则和统计特征生成用户标签
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from app.models import User, Order, OrderItem, UserBehavior, UserProfile


class ProfileBuilder:
    """用户画像构建器"""

    def __init__(self, db: Session):
        self.db = db

    def build_profile(self, user_id: int) -> Dict:
        """为单个用户构建画像"""
        user = self.db.query(User).filter(User.user_id == user_id).first()
        if not user:
            return None

        # 获取用户数据
        orders = self.db.query(Order).filter(
            Order.user_id == user_id,
            Order.is_deleted == False
        ).all()

        behaviors = self.db.query(UserBehavior).filter(
            UserBehavior.user_id == user_id
        ).all()

        # 计算统计特征
        stats = self._calculate_stats(user, orders, behaviors)

        # 生成标签
        tags = self._generate_tags(user, orders, behaviors, stats)

        # 构建画像
        profile = {
            "user_id": user_id,
            "username": user.username,
            "gender": user.gender,
            "age_group": self._get_age_group(user.age),
            "province": user.province,
            "activity_level": tags["activity_level"],
            "consumption_frequency": tags["consumption_frequency"],
            "avg_order_amount": stats["avg_order_amount"],
            "price_level": tags["price_level"],
            "favorite_category": tags["favorite_category"],
            "favorite_brand": tags["favorite_brand"],
            "price_sensitivity": tags["price_sensitivity"],
            "preferred_time_slot": tags["preferred_time_slot"],
            "total_orders": stats["total_orders"],
            "total_spent": stats["total_spent"],
            "total_browse": stats["total_browse"],
            "total_collect": stats["total_collect"],
            "total_cart": stats["total_cart"],
            "conversion_rate": stats["conversion_rate"],
            "tags": tags["all_tags"],
            "generate_time": datetime.now()
        }

        return profile

    def _calculate_stats(self, user: User, orders: List, behaviors: List) -> Dict:
        """计算用户统计特征"""
        total_orders = len(orders)
        total_spent = sum(o.actual_amount for o in orders)
        avg_order_amount = total_spent / total_orders if total_orders > 0 else 0

        # 行为统计
        browse_count = sum(1 for b in behaviors if b.behavior_type == "browse")
        collect_count = sum(1 for b in behaviors if b.behavior_type == "collect")
        cart_count = sum(1 for b in behaviors if b.behavior_type == "add_cart")
        purchase_count = sum(1 for b in behaviors if b.behavior_type == "purchase")

        # 转化率 = 购买次数 / (浏览次数 + 加购次数)
        total_intent = browse_count + cart_count
        conversion_rate = purchase_count / total_intent if total_intent > 0 else 0

        # 最近活跃时间
        last_active = None
        if behaviors:
            last_active = max(b.behavior_time for b in behaviors)

        # 偏好品类
        category_counts = {}
        for item in behaviors:
            if item.category:
                category_counts[item.category] = category_counts.get(item.category, 0) + 1

        favorite_category = max(category_counts, key=category_counts.get) if category_counts else None

        # 偏好品牌
        brand_counts = {}
        for item in behaviors:
            if item.brand:
                brand_counts[item.brand] = brand_counts.get(item.brand, 0) + 1

        favorite_brand = max(brand_counts, key=brand_counts.get) if brand_counts else None

        # 价格敏感度（通过行为判断：是否常等活动商品）
        price_sensitive_count = sum(1 for b in behaviors if b.behavior_type in ["collect", "add_cart"] and b.price and b.price < 100)
        price_sensitivity_score = price_sensitive_count / len(behaviors) if behaviors else 0

        # 偏好时段
        hour_counts = {"morning": 0, "afternoon": 0, "evening": 0}
        for b in behaviors:
            if b.behavior_time:
                hour = b.behavior_time.hour
                if 6 <= hour < 12:
                    hour_counts["morning"] += 1
                elif 12 <= hour < 18:
                    hour_counts["afternoon"] += 1
                else:
                    hour_counts["evening"] += 1

        preferred_time_slot = max(hour_counts, key=hour_counts.get) if hour_counts else "evening"

        return {
            "total_orders": total_orders,
            "total_spent": total_spent,
            "avg_order_amount": avg_order_amount,
            "total_browse": browse_count,
            "total_collect": collect_count,
            "total_cart": cart_count,
            "total_purchase": purchase_count,
            "conversion_rate": min(conversion_rate, 1.0),
            "last_active": last_active,
            "favorite_category": favorite_category,
            "favorite_brand": favorite_brand,
            "price_sensitivity_score": price_sensitivity_score,
            "preferred_time_slot": preferred_time_slot,
            "category_counts": category_counts
        }

    def _generate_tags(self, user: User, orders: List, behaviors: List, stats: Dict) -> Dict:
        """生成用户标签"""
        tags = {"all_tags": []}

        # 1. 活跃度标签
        days_since_last_active = None
        if stats["last_active"]:
            days_since_last_active = (datetime.now() - stats["last_active"]).days

        if days_since_last_active is None or days_since_last_active > 90:
            activity_level = "沉睡"
        elif days_since_last_active > 30:
            activity_level = "低活跃"
        elif days_since_last_active > 7:
            activity_level = "中活跃"
        else:
            activity_level = "高活跃"
        tags["activity_level"] = activity_level
        tags["all_tags"].append({
            "tag_name": "活跃度",
            "tag_value": activity_level,
            "tag_source": f"基于最近活跃时间 {days_since_last_active} 天前",
            "confidence": 0.9
        })

        # 2. 消费频率标签
        if stats["total_orders"] == 0:
            consumption_frequency = "偶尔"
        elif stats["total_orders"] <= 2:
            consumption_frequency = "低频"
        elif stats["total_orders"] <= 5:
            consumption_frequency = "中频"
        else:
            consumption_frequency = "高频"
        tags["consumption_frequency"] = consumption_frequency
        tags["all_tags"].append({
            "tag_name": "消费频率",
            "tag_value": consumption_frequency,
            "tag_source": f"累计订单 {stats['total_orders']} 笔",
            "confidence": 0.95
        })

        # 3. 客单价水平
        if stats["avg_order_amount"] >= 500:
            price_level = "高"
        elif stats["avg_order_amount"] >= 200:
            price_level = "中"
        else:
            price_level = "低"
        tags["price_level"] = price_level
        tags["all_tags"].append({
            "tag_name": "客单价水平",
            "tag_value": price_level,
            "tag_source": f"平均客单价 ¥{stats['avg_order_amount']:.2f}",
            "confidence": 0.95
        })

        # 4. 偏好品类
        tags["favorite_category"] = stats["favorite_category"]
        if stats["favorite_category"]:
            tags["all_tags"].append({
                "tag_name": "偏好品类",
                "tag_value": stats["favorite_category"],
                "tag_source": f"行为记录中出现 {stats['category_counts'].get(stats['favorite_category'], 0)} 次",
                "confidence": 0.85
            })

        # 5. 偏好品牌
        tags["favorite_brand"] = stats["favorite_brand"]
        if stats["favorite_brand"]:
            tags["all_tags"].append({
                "tag_name": "偏好品牌",
                "tag_value": stats["favorite_brand"],
                "tag_source": "基于用户行为记录统计",
                "confidence": 0.8
            })

        # 6. 价格敏感度
        if stats["price_sensitivity_score"] >= 0.6:
            price_sensitivity = "高"
        elif stats["price_sensitivity_score"] >= 0.3:
            price_sensitivity = "中"
        else:
            price_sensitivity = "低"
        tags["price_sensitivity"] = price_sensitivity
        tags["all_tags"].append({
            "tag_name": "价格敏感度",
            "tag_value": price_sensitivity,
            "tag_source": f"基于收藏/加购但未购买行为占比 {stats['price_sensitivity_score']:.1%}",
            "confidence": 0.75
        })

        # 7. 偏好时段
        time_slot_map = {
            "morning": "上午 (6:00-12:00)",
            "afternoon": "下午 (12:00-18:00)",
            "evening": "晚上 (18:00-次日6:00)"
        }
        tags["preferred_time_slot"] = time_slot_map.get(stats["preferred_time_slot"], "晚上")
        tags["all_tags"].append({
            "tag_name": "偏好时段",
            "tag_value": tags["preferred_time_slot"],
            "tag_source": "基于用户行为时间分布统计",
            "confidence": 0.8
        })

        return tags

    def _get_age_group(self, age: Optional[int]) -> Optional[str]:
        """根据年龄计算年龄段"""
        if not age:
            return None
        if age < 18:
            return "18岁以下"
        elif age < 25:
            return "18-24岁"
        elif age < 35:
            return "25-34岁"
        elif age < 45:
            return "35-44岁"
        elif age < 55:
            return "45-54岁"
        else:
            return "55岁以上"

    def save_profile(self, profile: Dict) -> UserProfile:
        """保存用户画像到数据库"""
        # 检查是否已存在
        existing = self.db.query(UserProfile).filter(
            UserProfile.user_id == profile["user_id"]
        ).first()

        # 过滤掉不存在的字段
        valid_fields = {col.name for col in UserProfile.__table__.columns}
        filtered_profile = {k: v for k, v in profile.items() if k in valid_fields}

        if existing:
            # 更新
            for key, value in filtered_profile.items():
                if hasattr(existing, key):
                    setattr(existing, key, value)
            existing.update_time = datetime.now()
        else:
            # 创建
            existing = UserProfile(**filtered_profile)
            self.db.add(existing)

        self.db.commit()
        self.db.refresh(existing)
        return existing

    def build_all_profiles(self) -> int:
        """为所有用户构建画像"""
        users = self.db.query(User).all()
        count = 0
        for user in users:
            profile = self.build_profile(user.user_id)
            if profile:
                self.save_profile(profile)
                count += 1
        return count
