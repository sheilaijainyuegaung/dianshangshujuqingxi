"""
营销策略自动生成算法
基于用户画像 + 分群 + RFM + 购买倾向自动生成营销建议
"""
import json
from typing import Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from app.models import (
    User, UserProfile, UserSegment, UserRFMScore,
    UserPrediction, MarketingStrategy, Product
)


class StrategyGenerator:
    """营销策略生成器"""

    # 触达渠道定义
    CHANNELS = {
        "高价值用户": ["APP推送", "短信", "专属客服"],
        "中等价值用户": ["APP推送", "邮件", "短信"],
        "低价值用户": ["邮件", "短信", "外呼"],
        "流失风险用户": ["短信", "外呼", "优惠券"],
        "普通用户": ["APP推送", "邮件", "短信"],
        "高活跃用户": ["APP推送", "短信", "专属客服"],
        "价格敏感型": ["短信", "优惠券", "邮件"]
    }

    # 触达时间定义
    TIME_SLOTS = {
        "上午 (6:00-12:00)": ["09:00-11:00"],
        "下午 (12:00-18:00)": ["14:00-16:00"],
        "晚上 (18:00-次日6:00)": ["19:00-21:00"]
    }

    # 运营目标映射
    OPERATION_GOALS = {
        "核心高价值用户": ["复购", "留存", "VIP专享"],
        "重点发展用户": ["转化", "复购", "升级"],
        "一般维系用户": ["促活", "复购", "转化"],
        "流失风险用户": ["促活", "召回", "复购"]
    }

    # 优惠策略模板
    DISCOUNT_STRATEGIES = {
        "高价值用户": [
            "VIP专属折扣",
            "积分加倍",
            "新品优先购买权",
            "专属客服服务"
        ],
        "价格敏感型": [
            "大额优惠券",
            "满减活动",
            "折扣专区",
            "限时秒杀"
        ],
        "高活跃用户": [
            "会员日专享",
            "积分兑换",
            "新品试用"
        ],
        "流失风险用户": [
            "召回优惠券",
            "流失用户专享价",
            "限时大额折扣",
            "唤醒短信"
        ],
        "普通用户": [
            "新人优惠",
            "满减活动",
            "节日促销"
        ]
    }

    # 品类推荐映射
    CATEGORY_RECOMMENDATIONS = {
        "高价值用户": ["轻奢品", "高端数码", "进口商品"],
        "价格敏感型": ["性价比商品", "促销商品", "必需品"],
        "高活跃用户": ["新品", "热门商品", "趋势品"],
        "流失风险用户": ["召回专区", "历史购买同类", "限时特惠"],
        "普通用户": ["热门商品", "推荐商品", "促销活动"]
    }

    def __init__(self, db: Session):
        self.db = db

    def generate_strategy(self, user_id: int) -> Optional[Dict]:
        """为单个用户生成营销策略"""
        # 获取用户数据
        user = self.db.query(User).filter(User.user_id == user_id).first()
        if not user:
            return None

        profile = self.db.query(UserProfile).filter(UserProfile.user_id == user_id).first()
        segment = self.db.query(UserSegment).filter(UserSegment.user_id == user_id).first()
        rfm = self.db.query(UserRFMScore).filter(UserRFMScore.user_id == user_id).first()
        prediction = self.db.query(UserPrediction).filter(UserPrediction.user_id == user_id).first()

        if not all([profile, segment, rfm]):
            # 数据不完整，使用默认策略
            return self._default_strategy(user_id)

        # 确定分群标签
        segment_tag = self._get_segment_tag(profile, segment, rfm)

        # 选择触达渠道
        channel = self._select_channel(segment_tag, rfm)

        # 选择触达时间
        time_slot = profile.preferred_time_slot or "晚上 (18:00-次日6:00)"
        recommended_time = self.TIME_SLOTS.get(time_slot, ["19:00-21:00"])[0]

        # 选择运营目标
        operation_goal = self._select_operation_goal(segment_tag, rfm, prediction)

        # 生成优惠策略
        discount_type, discount_strategy, suggested_discount = self._select_discount_strategy(
            segment_tag, profile, prediction
        )

        # 推荐品类
        recommended_category = self._select_category(
            segment_tag, profile, prediction
        )

        # 推荐商品
        recommended_products = self._get_recommended_products(
            recommended_category, user_id
        )

        # 生成策略解释
        rationale = self._generate_rationale(
            segment_tag, operation_goal, channel, discount_strategy
        )

        # 计算预期效果
        expected_ctr, expected_cvr, expected_roi = self._calculate_expected_effect(
            segment_tag, operation_goal
        )

        # 确定优先级
        priority = self._calculate_priority(segment_tag, rfm, prediction)

        return {
            "user_id": user_id,
            "segment_name": segment.segment_name,
            "rfm_level": rfm.rfm_level,
            "recommended_channel": channel,
            "recommended_time": recommended_time,
            "recommended_category": recommended_category,
            "recommended_products_json": json.dumps(recommended_products),
            "discount_type": discount_type,
            "discount_strategy": discount_strategy,
            "suggested_discount": suggested_discount,
            "operation_goal": operation_goal,
            "strategy_rationale": rationale,
            "expected_ctr": expected_ctr,
            "expected_cvr": expected_cvr,
            "expected_roi": expected_roi,
            "priority": priority
        }

    def _get_segment_tag(self, profile, segment, rfm) -> str:
        """确定用户分群标签"""
        tags = []

        # 基于RFM
        if rfm and rfm.rfm_level:
            tags.append(rfm.rfm_level)

        # 基于分群名称
        if segment and segment.segment_name:
            tags.append(segment.segment_name)

        # 基于活跃度
        if profile and profile.activity_level:
            tags.append(profile.activity_level)

        # 优先级判断
        if "核心" in str(tags):
            return "高价值用户"
        elif "沉睡" in str(tags) or "流失" in str(tags):
            return "流失风险用户"
        elif profile and profile.price_sensitivity == "高":
            return "价格敏感型"
        elif profile and profile.activity_level == "高活跃":
            return "高活跃用户"
        else:
            return "普通用户"

    def _select_channel(self, segment_tag: str, rfm) -> str:
        """选择触达渠道"""
        channels = self.CHANNELS.get(segment_tag, self.CHANNELS.get("普通用户", ["APP推送"]))

        # 高价值用户优先使用高质量渠道
        if segment_tag == "高价值用户" and rfm and rfm.total_score > 4:
            return channels[0]  # APP推送
        elif segment_tag == "流失风险用户":
            return channels[0]  # 短信

        return channels[0] if channels else "APP推送"

    def _select_operation_goal(self, segment_tag: str, rfm, prediction) -> str:
        """选择运营目标"""
        goals = self.OPERATION_GOALS.get(segment_tag, ["促活", "转化"])

        # 基于预测调整
        if prediction and prediction.activation_suggestion == "是":
            return "促活"

        # 基于RFM调整
        if rfm:
            if rfm.rfm_level == "核心高价值用户":
                return "复购"
            elif rfm.rfm_level == "流失风险用户":
                return "召回"
            elif rfm.rfm_level == "重点发展用户":
                return "转化"

        return goals[0]

    def _select_discount_strategy(self, segment_tag: str, profile, prediction) -> Tuple:
        """选择优惠策略"""
        strategies = self.DISCOUNT_STRATEGIES.get(
            segment_tag,
            self.DISCOUNT_STRATEGIES["普通用户"]
        )

        # 选择主要策略
        main_strategy = strategies[0] if strategies else "满减活动"

        # 确定折扣力度
        if segment_tag == "高价值用户":
            discount_type = "积分加倍"
            suggested_discount = 0  # 不直接打折
        elif segment_tag == "价格敏感型":
            discount_type = "大额优惠券"
            suggested_discount = 0.15  # 85折
        elif segment_tag == "流失风险用户":
            discount_type = "召回优惠券"
            suggested_discount = 0.25  # 75折
        else:
            discount_type = "满减活动"
            suggested_discount = 0.10  # 9折

        return discount_type, main_strategy, suggested_discount

    def _select_category(self, segment_tag: str, profile, prediction) -> str:
        """选择推荐品类"""
        categories = self.CATEGORY_RECOMMENDATIONS.get(
            segment_tag,
            self.CATEGORY_RECOMMENDATIONS["普通用户"]
        )

        # 基于用户偏好
        if profile and profile.favorite_category:
            return profile.favorite_category

        # 基于预测
        if prediction and prediction.predicted_category:
            return prediction.predicted_category

        return categories[0] if categories else "服饰"

    def _get_recommended_products(self, category: str, user_id: int) -> List[str]:
        """获取推荐商品列表"""
        products = self.db.query(Product).filter(
            Product.category == category,
            Product.is_active == True
        ).limit(5).all()

        if products:
            return [p.product_name for p in products]

        # 默认商品
        return ["热门推荐商品A", "热销商品B", "新品推荐C"]

    def _generate_rationale(self, segment_tag: str, operation_goal: str,
                           channel: str, discount_strategy: str) -> str:
        """生成策略解释"""
        rationales = []

        rationales.append(f"基于用户属于【{segment_tag}】群体")

        rationales.append(f"运营目标设定为【{operation_goal}】")

        rationales.append(f"优先通过【{channel}】触达用户")

        rationales.append(f"采用【{discount_strategy}】促进转化")

        return "；".join(rationales)

    def _calculate_expected_effect(self, segment_tag: str, operation_goal: str) -> Tuple:
        """计算预期效果"""
        # 基于历史数据统计的预期值
        baselines = {
            "高价值用户": (0.15, 0.08, 3.5),
            "价格敏感型": (0.12, 0.05, 2.8),
            "高活跃用户": (0.18, 0.10, 4.0),
            "流失风险用户": (0.08, 0.03, 2.0),
            "普通用户": (0.10, 0.05, 2.5)
        }

        return baselines.get(segment_tag, (0.10, 0.05, 2.5))

    def _calculate_priority(self, segment_tag: str, rfm, prediction) -> int:
        """计算策略优先级"""
        priority = 3  # 默认中等

        if segment_tag == "高价值用户":
            priority = 1
        elif segment_tag == "流失风险用户":
            priority = 2
        elif segment_tag == "普通用户":
            priority = 4

        # 基于预测调整
        if prediction and prediction.churn_risk == "高":
            priority = max(1, priority - 1)

        return priority

    def _default_strategy(self, user_id: int) -> Dict:
        """默认策略"""
        return {
            "user_id": user_id,
            "segment_name": "未分类",
            "rfm_level": "未知",
            "recommended_channel": "APP推送",
            "recommended_time": "19:00-21:00",
            "recommended_category": "服饰",
            "recommended_products_json": json.dumps(["热门商品A", "热销商品B"]),
            "discount_type": "满减活动",
            "discount_strategy": "新用户专享优惠",
            "suggested_discount": 0.10,
            "operation_goal": "促活",
            "strategy_rationale": "用户数据不完整，采用通用营销策略",
            "expected_ctr": 0.10,
            "expected_cvr": 0.05,
            "expected_roi": 2.5,
            "priority": 3
        }

    def generate_all_strategies(self) -> int:
        """为所有用户生成策略"""
        users = self.db.query(User).all()
        count = 0

        # 清除旧策略
        self.db.query(MarketingStrategy).delete()

        for user in users:
            strategy = self.generate_strategy(user.user_id)
            if strategy:
                marketing_strategy = MarketingStrategy(**strategy)
                self.db.add(marketing_strategy)
                count += 1

        self.db.commit()
        return count

    def get_strategies(self, user_id: Optional[int] = None,
                      segment_name: Optional[str] = None) -> List[Dict]:
        """获取策略结果"""
        query = self.db.query(MarketingStrategy)

        if user_id:
            query = query.filter(MarketingStrategy.user_id == user_id)
        if segment_name:
            query = query.filter(MarketingStrategy.segment_name == segment_name)

        strategies = query.all()

        return [{
            "user_id": s.user_id,
            "segment_name": s.segment_name,
            "rfm_level": s.rfm_level,
            "recommended_channel": s.recommended_channel,
            "recommended_time": s.recommended_time,
            "recommended_category": s.recommended_category,
            "recommended_products": json.loads(s.recommended_products_json) if s.recommended_products_json else [],
            "discount_type": s.discount_type,
            "discount_strategy": s.discount_strategy,
            "suggested_discount": s.suggested_discount,
            "operation_goal": s.operation_goal,
            "strategy_rationale": s.strategy_rationale,
            "expected_ctr": s.expected_ctr,
            "expected_cvr": s.expected_cvr,
            "expected_roi": s.expected_roi,
            "priority": s.priority
        } for s in strategies]

    def get_segment_summary(self) -> List[Dict]:
        """获取分群策略摘要"""
        strategies = self.db.query(MarketingStrategy).all()

        # 按分群聚合
        segment_data = {}
        for s in strategies:
            if s.segment_name not in segment_data:
                segment_data[s.segment_name] = {
                    "strategies": [],
                    "channels": [],
                    "goals": [],
                    "rois": []
                }
            segment_data[s.segment_name]["strategies"].append(s)
            segment_data[s.segment_name]["channels"].append(s.recommended_channel)
            segment_data[s.segment_name]["goals"].append(s.operation_goal)
            segment_data[s.segment_name]["rois"].append(s.expected_roi or 0)

        # 计算汇总
        summaries = []
        for seg_name, data in segment_data.items():
            from collections import Counter
            channel_counts = Counter(data["channels"])
            goal_counts = Counter(data["goals"])

            summaries.append({
                "segment_name": seg_name,
                "strategy_count": len(data["strategies"]),
                "top_channels": [c for c, _ in channel_counts.most_common(3)],
                "top_goals": [g for g, _ in goal_counts.most_common(3)],
                "avg_expected_roi": sum(data["rois"]) / len(data["rois"]) if data["rois"] else 0
            })

        return summaries
