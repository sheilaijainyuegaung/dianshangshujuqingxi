"""
导出功能路由
"""
import pandas as pd
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
import io
import csv

from app.database import get_db
from app.models import (
    User, UserProfile, UserSegment, UserRFMScore,
    UserPrediction, MarketingStrategy, Order, Product
)

router = APIRouter(prefix="/export", tags=["导出"])


@router.get("/profiles")
def export_profiles(
    format: str = "csv",
    db: Session = Depends(get_db)
) -> StreamingResponse:
    """导出用户画像"""
    items = db.query(UserProfile, User.username).join(
        User, UserProfile.user_id == User.user_id
    ).all()

    data = []
    for profile, username in items:
        data.append({
            "用户ID": profile.user_id,
            "用户名": username,
            "性别": profile.gender,
            "年龄段": profile.age_group,
            "省份": profile.province,
            "活跃度": profile.activity_level,
            "消费频率": profile.consumption_frequency,
            "平均客单价": profile.avg_order_amount,
            "客单价水平": profile.price_level,
            "偏好品类": profile.favorite_category,
            "偏好品牌": profile.favorite_brand,
            "价格敏感度": profile.price_sensitivity,
            "偏好时段": profile.preferred_time_slot,
            "累计订单数": profile.total_orders,
            "累计消费": profile.total_spent,
            "浏览次数": profile.total_browse,
            "收藏次数": profile.total_collect,
            "加购次数": profile.total_cart,
            "转化率": profile.conversion_rate
        })

    df = pd.DataFrame(data)

    if format == "csv":
        output = io.StringIO()
        df.to_csv(output, index=False, encoding="utf-8-sig")
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=user_profiles.csv"}
        )
    else:
        output = io.BytesIO()
        df.to_excel(output, index=False, engine="openpyxl")
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=user_profiles.xlsx"}
        )


@router.get("/segments")
def export_segments(
    format: str = "csv",
    db: Session = Depends(get_db)
) -> StreamingResponse:
    """导出用户分群"""
    items = db.query(UserSegment, User.username).join(
        User, UserSegment.user_id == User.user_id
    ).all()

    data = []
    for segment, username in items:
        data.append({
            "用户ID": segment.user_id,
            "用户名": username,
            "分群名称": segment.segment_name,
            "分群描述": segment.segment_description,
            "聚类标签": segment.cluster_label,
            "平均客单价": segment.avg_order_amount,
            "下单频率": segment.order_frequency,
            "活跃度得分": segment.activity_score,
            "品类多样性": segment.category_diversity,
            "价格敏感度": segment.price_sensitivity
        })

    df = pd.DataFrame(data)

    if format == "csv":
        output = io.StringIO()
        df.to_csv(output, index=False, encoding="utf-8-sig")
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=user_segments.csv"}
        )
    else:
        output = io.BytesIO()
        df.to_excel(output, index=False, engine="openpyxl")
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=user_segments.xlsx"}
        )


@router.get("/rfm")
def export_rfm(
    format: str = "csv",
    db: Session = Depends(get_db)
) -> StreamingResponse:
    """导出RFM分析结果"""
    items = db.query(UserRFMScore, User.username).join(
        User, UserRFMScore.user_id == User.user_id
    ).all()

    data = []
    for rfm, username in items:
        data.append({
            "用户ID": rfm.user_id,
            "用户名": username,
            "最近消费天数": rfm.recency,
            "R评分": rfm.recency_score,
            "消费频率": rfm.frequency,
            "F评分": rfm.frequency_score,
            "消费金额": rfm.monetary,
            "M评分": rfm.monetary_score,
            "场景贡献度": rfm.scene_contribution,
            "S评分": rfm.scene_score,
            "互动频率": rfm.interaction_frequency,
            "I评分": rfm.interaction_score,
            "总分": rfm.total_score,
            "用户等级": rfm.rfm_level,
            "等级说明": rfm.level_description
        })

    df = pd.DataFrame(data)

    if format == "csv":
        output = io.StringIO()
        df.to_csv(output, index=False, encoding="utf-8-sig")
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=user_rfm.csv"}
        )
    else:
        output = io.BytesIO()
        df.to_excel(output, index=False, engine="openpyxl")
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=user_rfm.xlsx"}
        )


@router.get("/strategies")
def export_strategies(
    format: str = "csv",
    db: Session = Depends(get_db)
) -> StreamingResponse:
    """导出营销策略"""
    items = db.query(MarketingStrategy, User.username).join(
        User, MarketingStrategy.user_id == User.user_id
    ).all()

    data = []
    for strategy, username in items:
        data.append({
            "用户ID": strategy.user_id,
            "用户名": username,
            "所属分群": strategy.segment_name,
            "RFM等级": strategy.rfm_level,
            "推荐触达渠道": strategy.recommended_channel,
            "推荐触达时间": strategy.recommended_time,
            "推荐品类": strategy.recommended_category,
            "优惠类型": strategy.discount_type,
            "优惠策略": strategy.discount_strategy,
            "建议折扣": strategy.suggested_discount,
            "运营目标": strategy.operation_goal,
            "策略说明": strategy.strategy_rationale,
            "预期点击率": strategy.expected_ctr,
            "预期转化率": strategy.expected_cvr,
            "预期ROI": strategy.expected_roi,
            "优先级": strategy.priority
        })

    df = pd.DataFrame(data)

    if format == "csv":
        output = io.StringIO()
        df.to_csv(output, index=False, encoding="utf-8-sig")
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=marketing_strategies.csv"}
        )
    else:
        output = io.BytesIO()
        df.to_excel(output, index=False, engine="openpyxl")
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=marketing_strategies.xlsx"}
        )


@router.get("/orders")
def export_orders(
    format: str = "csv",
    status: Optional[str] = None,
    db: Session = Depends(get_db)
) -> StreamingResponse:
    """导出订单数据"""
    query = db.query(Order, User.username).join(
        User, Order.user_id == User.user_id
    )

    if status:
        query = query.filter(Order.status == status)

    items = query.all()

    data = []
    for order, username in items:
        data.append({
            "订单ID": order.order_id,
            "订单号": order.order_no,
            "用户名": username,
            "用户ID": order.user_id,
            "订单总额": order.total_amount,
            "优惠金额": order.discount_amount,
            "实付金额": order.actual_amount,
            "订单状态": order.status,
            "支付方式": order.payment_method,
            "下单时间": order.order_time,
            "支付时间": order.payment_time
        })

    df = pd.DataFrame(data)

    if format == "csv":
        output = io.StringIO()
        df.to_csv(output, index=False, encoding="utf-8-sig")
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=orders.csv"}
        )
    else:
        output = io.BytesIO()
        df.to_excel(output, index=False, engine="openpyxl")
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            headers={"Content-Disposition": "attachment; filename=orders.xlsx"}
        )
