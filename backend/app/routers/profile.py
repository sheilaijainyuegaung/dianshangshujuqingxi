"""
用户画像路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, List, Optional

from app.database import get_db
from app.models import User, UserProfile
from app.schemas.profile import ProfileResponse, ProfileTag

router = APIRouter(prefix="/profiles", tags=["用户画像"])


@router.post("/generate")
def generate_profiles(
    user_id: int = None,
    db: Session = Depends(get_db)
) -> Dict:
    """生成用户画像"""
    try:
        from app.algorithms.profiler import ProfileBuilder

        builder = ProfileBuilder(db)

        if user_id:
            profile = builder.build_profile(user_id)
            builder.save_profile(profile)
            return {
                "success": True,
                "message": f"用户 {user_id} 画像生成完成"
            }
        else:
            count = builder.build_all_profiles()
            return {
                "success": True,
                "message": f"完成 {count} 个用户画像生成"
            }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/list")
def list_profiles(
    page: int = 1,
    page_size: int = 20,
    activity_level: str = None,
    consumption_frequency: str = None,
    favorite_category: str = None,
    db: Session = Depends(get_db)
) -> Dict:
    """获取画像列表"""
    try:
        query = db.query(UserProfile, User.username).join(
            User, UserProfile.user_id == User.user_id
        )

        # 筛选
        if activity_level:
            query = query.filter(UserProfile.activity_level == activity_level)
        if consumption_frequency:
            query = query.filter(UserProfile.consumption_frequency == consumption_frequency)
        if favorite_category:
            query = query.filter(UserProfile.favorite_category == favorite_category)

        total = query.count()

        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()

        profiles = []
        for profile, username in items:
            # 构建标签列表
            tags = []
            if profile.activity_level:
                tags.append({
                    "tag_name": "活跃度",
                    "tag_value": profile.activity_level,
                    "tag_source": "基于用户行为数据分析",
                    "confidence": 0.9
                })
            if profile.consumption_frequency:
                tags.append({
                    "tag_name": "消费频率",
                    "tag_value": profile.consumption_frequency,
                    "tag_source": f"累计订单 {profile.total_orders} 笔",
                    "confidence": 0.95
                })
            if profile.favorite_category:
                tags.append({
                    "tag_name": "偏好品类",
                    "tag_value": profile.favorite_category,
                    "tag_source": "基于用户购买和浏览记录统计",
                    "confidence": 0.85
                })
            if profile.price_sensitivity:
                tags.append({
                    "tag_name": "价格敏感度",
                    "tag_value": profile.price_sensitivity,
                    "tag_source": "基于用户行为对比分析",
                    "confidence": 0.75
                })

            profiles.append({
                "user_id": profile.user_id,
                "username": username,
                "gender": profile.gender,
                "age_group": profile.age_group,
                "province": profile.province,
                "activity_level": profile.activity_level,
                "consumption_frequency": profile.consumption_frequency,
                "avg_order_amount": profile.avg_order_amount,
                "price_level": profile.price_level,
                "favorite_category": profile.favorite_category,
                "favorite_brand": profile.favorite_brand,
                "price_sensitivity": profile.price_sensitivity,
                "preferred_time_slot": profile.preferred_time_slot,
                "total_orders": profile.total_orders,
                "total_spent": profile.total_spent,
                "total_browse": profile.total_browse,
                "total_collect": profile.total_collect,
                "total_cart": profile.total_cart,
                "conversion_rate": profile.conversion_rate,
                "tags": tags,
                "generate_time": profile.generate_time
            })

        return {
            "success": True,
            "total": total,
            "page": page,
            "page_size": page_size,
            "profiles": profiles
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/detail/{user_id}")
def get_profile_detail(user_id: int, db: Session = Depends(get_db)) -> Dict:
    """获取用户画像详情"""
    try:
        profile = db.query(UserProfile).filter(
            UserProfile.user_id == user_id
        ).first()

        if not profile:
            return {"success": False, "message": "用户画像不存在"}

        user = db.query(User).filter(User.user_id == user_id).first()

        # 构建完整标签列表（包含解释）
        tags = []

        # 活跃度
        tags.append({
            "tag_name": "活跃度",
            "tag_value": profile.activity_level or "未知",
            "tag_source": f"最近活跃时间分析，距离今天约{profile.total_browse}次行为记录",
            "confidence": 0.9
        })

        # 消费频率
        tags.append({
            "tag_name": "消费频率",
            "tag_value": profile.consumption_frequency or "未知",
            "tag_source": f"累计下单 {profile.total_orders} 笔",
            "confidence": 0.95
        })

        # 客单价
        tags.append({
            "tag_name": "客单价水平",
            "tag_value": profile.price_level or "未知",
            "tag_source": f"平均客单价 ¥{profile.avg_order_amount:.2f}",
            "confidence": 0.95
        })

        # 偏好品类
        if profile.favorite_category:
            tags.append({
                "tag_name": "偏好品类",
                "tag_value": profile.favorite_category,
                "tag_source": "基于用户购买和浏览记录中出现频次最高的品类",
                "confidence": 0.85
            })

        # 价格敏感度
        tags.append({
            "tag_name": "价格敏感度",
            "tag_value": profile.price_sensitivity or "未知",
            "tag_source": "通过分析用户对促销活动的响应和购买决策判断",
            "confidence": 0.75
        })

        # 偏好时段
        if profile.preferred_time_slot:
            tags.append({
                "tag_name": "偏好时段",
                "tag_value": profile.preferred_time_slot,
                "tag_source": "统计用户行为发生时间分布",
                "confidence": 0.8
            })

        return {
            "success": True,
            "profile": {
                "user_id": profile.user_id,
                "username": user.username if user else None,
                "gender": profile.gender,
                "age_group": profile.age_group,
                "province": profile.province,
                "activity_level": profile.activity_level,
                "consumption_frequency": profile.consumption_frequency,
                "avg_order_amount": profile.avg_order_amount,
                "price_level": profile.price_level,
                "favorite_category": profile.favorite_category,
                "favorite_brand": profile.favorite_brand,
                "price_sensitivity": profile.price_sensitivity,
                "preferred_time_slot": profile.preferred_time_slot,
                "total_orders": profile.total_orders,
                "total_spent": profile.total_spent,
                "total_browse": profile.total_browse,
                "total_collect": profile.total_collect,
                "total_cart": profile.total_cart,
                "conversion_rate": profile.conversion_rate,
                "tags": tags,
                "generate_time": profile.generate_time
            }
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/distribution")
def get_profile_distribution(db: Session = Depends(get_db)) -> Dict:
    """获取画像分布统计"""
    try:
        # 活跃度分布
        activity_dist = db.query(
            UserProfile.activity_level,
            func.count(UserProfile.user_id)
        ).group_by(UserProfile.activity_level).all()

        # 消费频率分布
        frequency_dist = db.query(
            UserProfile.consumption_frequency,
            func.count(UserProfile.user_id)
        ).group_by(UserProfile.consumption_frequency).all()

        # 客单价分布
        price_level_dist = db.query(
            UserProfile.price_level,
            func.count(UserProfile.user_id)
        ).group_by(UserProfile.price_level).all()

        # 偏好品类分布
        category_dist = db.query(
            UserProfile.favorite_category,
            func.count(UserProfile.user_id)
        ).filter(
            UserProfile.favorite_category != None
        ).group_by(UserProfile.favorite_category).all()

        return {
            "success": True,
            "distribution": {
                "activity_level": {
                    "labels": [d[0] or "未知" for d in activity_dist],
                    "values": [d[1] for d in activity_dist]
                },
                "consumption_frequency": {
                    "labels": [d[0] or "未知" for d in frequency_dist],
                    "values": [d[1] for d in frequency_dist]
                },
                "price_level": {
                    "labels": [d[0] or "未知" for d in price_level_dist],
                    "values": [d[1] for d in price_level_dist]
                },
                "favorite_category": {
                    "labels": [d[0] for d in category_dist],
                    "values": [d[1] for d in category_dist]
                }
            }
        }

    except Exception as e:
        return {"success": False, "message": str(e)}
