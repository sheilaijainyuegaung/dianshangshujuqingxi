"""
营销策略路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, List, Optional

from app.database import get_db
from app.models import User, MarketingStrategy

router = APIRouter(prefix="/strategies", tags=["营销策略"])


@router.post("/generate")
def generate_strategies(
    user_id: int = None,
    segment_name: str = None,
    db: Session = Depends(get_db)
) -> Dict:
    """生成营销策略"""
    try:
        from app.algorithms.strategy_generator import StrategyGenerator

        generator = StrategyGenerator(db)

        if user_id:
            strategy = generator.generate_strategy(user_id)
            if strategy:
                # 保存
                existing = db.query(MarketingStrategy).filter(
                    MarketingStrategy.user_id == user_id
                ).first()
                if existing:
                    for key, value in strategy.items():
                        setattr(existing, key, value)
                else:
                    strategy_obj = MarketingStrategy(**strategy)
                    db.add(strategy_obj)
                db.commit()

            return {
                "success": True,
                "message": f"用户 {user_id} 策略生成完成",
                "strategy": strategy
            }
        else:
            count = generator.generate_all_strategies()
            return {
                "success": True,
                "message": f"策略生成完成，共 {count} 个用户"
            }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/list")
def list_strategies(
    page: int = 1,
    page_size: int = 20,
    segment_name: str = None,
    operation_goal: str = None,
    channel: str = None,
    db: Session = Depends(get_db)
) -> Dict:
    """获取策略列表"""
    try:
        query = db.query(MarketingStrategy, User.username).join(
            User, MarketingStrategy.user_id == User.user_id
        )

        if segment_name:
            query = query.filter(MarketingStrategy.segment_name == segment_name)
        if operation_goal:
            query = query.filter(MarketingStrategy.operation_goal == operation_goal)
        if channel:
            query = query.filter(MarketingStrategy.recommended_channel == channel)

        total = query.count()

        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()

        strategies = []
        for strategy, username in items:
            strategies.append({
                "user_id": strategy.user_id,
                "username": username,
                "segment_name": strategy.segment_name,
                "rfm_level": strategy.rfm_level,
                "recommended_channel": strategy.recommended_channel,
                "recommended_time": strategy.recommended_time,
                "recommended_category": strategy.recommended_category,
                "discount_type": strategy.discount_type,
                "discount_strategy": strategy.discount_strategy,
                "suggested_discount": strategy.suggested_discount,
                "operation_goal": strategy.operation_goal,
                "strategy_rationale": strategy.strategy_rationale,
                "expected_ctr": strategy.expected_ctr,
                "expected_cvr": strategy.expected_cvr,
                "expected_roi": strategy.expected_roi,
                "priority": strategy.priority,
                "generate_time": strategy.generate_time
            })

        return {
            "success": True,
            "total": total,
            "page": page,
            "page_size": page_size,
            "strategies": strategies
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/detail/{user_id}")
def get_strategy_detail(user_id: int, db: Session = Depends(get_db)) -> Dict:
    """获取用户策略详情"""
    try:
        strategy = db.query(MarketingStrategy).filter(
            MarketingStrategy.user_id == user_id
        ).first()

        if not strategy:
            return {"success": False, "message": "策略不存在"}

        user = db.query(User).filter(User.user_id == user_id).first()

        return {
            "success": True,
            "strategy": {
                "user_id": strategy.user_id,
                "username": user.username if user else None,
                "segment_name": strategy.segment_name,
                "rfm_level": strategy.rfm_level,
                "recommended_channel": strategy.recommended_channel,
                "recommended_time": strategy.recommended_time,
                "recommended_category": strategy.recommended_category,
                "recommended_products": strategy.recommended_products_json if strategy.recommended_products_json else [],
                "discount_type": strategy.discount_type,
                "discount_strategy": strategy.discount_strategy,
                "suggested_discount": strategy.suggested_discount,
                "operation_goal": strategy.operation_goal,
                "strategy_rationale": strategy.strategy_rationale,
                "expected_ctr": strategy.expected_ctr,
                "expected_cvr": strategy.expected_cvr,
                "expected_roi": strategy.expected_roi,
                "priority": strategy.priority
            }
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/segment-summary")
def get_segment_summary(db: Session = Depends(get_db)) -> Dict:
    """获取分群策略摘要"""
    try:
        from app.algorithms.strategy_generator import StrategyGenerator

        generator = StrategyGenerator(db)
        summaries = generator.get_segment_summary()

        return {
            "success": True,
            "summaries": summaries
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/channel-distribution")
def get_channel_distribution(db: Session = Depends(get_db)) -> Dict:
    """获取渠道分布"""
    try:
        dist = db.query(
            MarketingStrategy.recommended_channel,
            func.count(MarketingStrategy.strategy_id)
        ).group_by(MarketingStrategy.recommended_channel).all()

        return {
            "success": True,
            "distribution": {
                "labels": [d[0] for d in dist],
                "values": [d[1] for d in dist]
            }
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/goal-distribution")
def get_goal_distribution(db: Session = Depends(get_db)) -> Dict:
    """获取运营目标分布"""
    try:
        dist = db.query(
            MarketingStrategy.operation_goal,
            func.count(MarketingStrategy.strategy_id)
        ).group_by(MarketingStrategy.operation_goal).all()

        return {
            "success": True,
            "distribution": {
                "labels": [d[0] for d in dist],
                "values": [d[1] for d in dist]
            }
        }

    except Exception as e:
        return {"success": False, "message": str(e)}
