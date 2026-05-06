"""
仪表盘路由 - 系统首页统计
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import Dict, List

from app.database import get_db
from app.models import (
    User, Product, Order, OrderItem, UserBehavior,
    UserProfile, UserSegment, UserRFMScore, Campaign
)

router = APIRouter(prefix="/dashboard", tags=["仪表盘"])


@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db)) -> Dict:
    """获取仪表盘关键指标"""
    # 用户统计
    total_users = db.query(User).count()
    active_users = db.query(User).filter(User.is_active == True).count()

    # 订单统计
    total_orders = db.query(Order).filter(Order.is_deleted == False).count()
    paid_orders = db.query(Order).filter(
        Order.is_deleted == False,
        Order.status == "paid"
    ).count()

    # 商品统计
    total_products = db.query(Product).filter(Product.is_active == True).count()

    # 计算关键指标
    total_revenue = db.query(func.sum(Order.actual_amount)).filter(
        Order.is_deleted == False,
        Order.status == "paid"
    ).scalar() or 0

    avg_order_amount = total_revenue / paid_orders if paid_orders > 0 else 0

    # 转化率
    all_behaviors = db.query(UserBehavior).count()
    purchase_behaviors = db.query(UserBehavior).filter(
        UserBehavior.behavior_type == "purchase"
    ).count()
    conversion_rate = purchase_behaviors / all_behaviors if all_behaviors > 0 else 0

    # 复购率
    repeat_buyers = db.query(Order.user_id).filter(
        Order.is_deleted == False,
        Order.status == "paid"
    ).group_by(Order.user_id).having(func.count(Order.order_id) > 1).count()
    total_buyers = db.query(func.count(func.distinct(Order.user_id))).filter(
        Order.is_deleted == False,
        Order.status == "paid"
    ).scalar() or 0
    repurchase_rate = repeat_buyers / total_buyers if total_buyers > 0 else 0

    return {
        "total_users": total_users,
        "active_users": active_users,
        "total_orders": total_orders,
        "paid_orders": paid_orders,
        "total_products": total_products,
        "total_revenue": float(total_revenue),
        "avg_order_amount": float(avg_order_amount),
        "conversion_rate": float(conversion_rate),
        "repurchase_rate": float(repurchase_rate)
    }


@router.get("/trends")
def get_trends(days: int = 30, db: Session = Depends(get_db)) -> Dict:
    """获取趋势数据"""
    now = datetime.now()
    start_date = now - timedelta(days=days)

    # 每日订单趋势
    daily_orders = db.query(
        func.date(Order.order_time).label("date"),
        func.count(Order.order_id).label("count"),
        func.sum(Order.actual_amount).label("amount")
    ).filter(
        Order.order_time >= start_date,
        Order.is_deleted == False
    ).group_by(func.date(Order.order_time)).all()

    # 每日用户活跃趋势
    daily_active = db.query(
        func.date(UserBehavior.behavior_time).label("date"),
        func.count(func.distinct(UserBehavior.user_id)).label("count")
    ).filter(
        UserBehavior.behavior_time >= start_date
    ).group_by(func.date(UserBehavior.behavior_time)).all()

    # 订单趋势图数据
    order_trend = [{
        "date": str(o.date),
        "order_count": o.count,
        "order_amount": float(o.amount or 0)
    } for o in daily_orders]

    # 用户活跃趋势数据
    active_trend = [{
        "date": str(a.date),
        "active_users": a.count
    } for a in daily_active]

    return {
        "order_trend": order_trend,
        "active_trend": active_trend
    }


@router.get("/distribution")
def get_distributions(db: Session = Depends(get_db)) -> Dict:
    """获取分布数据"""
    # 用户价值分布
    rfm_distribution = db.query(
        UserRFMScore.rfm_level,
        func.count(UserRFMScore.user_id)
    ).group_by(UserRFMScore.rfm_level).all()

    # 分群分布
    segment_distribution = db.query(
        UserSegment.segment_name,
        func.count(UserSegment.user_id)
    ).group_by(UserSegment.segment_name).all()

    # 品类销售分布
    category_sales = db.query(
        OrderItem.category,
        func.sum(OrderItem.subtotal).label("total")
    ).group_by(OrderItem.category).all()

    # 用户等级分布
    user_level_dist = db.query(
        User.user_level,
        func.count(User.user_id)
    ).group_by(User.user_level).all()

    return {
        "rfm_distribution": {
            "labels": [r[0] or "未知" for r in rfm_distribution],
            "values": [r[1] for r in rfm_distribution]
        },
        "segment_distribution": {
            "labels": [s[0] or "未知" for s in segment_distribution],
            "values": [s[1] for s in segment_distribution]
        },
        "category_sales": {
            "labels": [c[0] for c in category_sales],
            "values": [float(c[1] or 0) for c in category_sales]
        },
        "user_level_distribution": {
            "labels": [u[0] for u in user_level_dist],
            "values": [u[1] for u in user_level_dist]
        }
    }


@router.get("/recent-orders")
def get_recent_orders(limit: int = 10, db: Session = Depends(get_db)) -> List[Dict]:
    """获取最近订单"""
    orders = db.query(Order, User.username).join(
        User, Order.user_id == User.user_id
    ).filter(
        Order.is_deleted == False
    ).order_by(Order.order_time.desc()).limit(limit).all()

    return [{
        "order_id": o[0].order_id,
        "order_no": o[0].order_no,
        "username": o[1],
        "actual_amount": float(o[0].actual_amount),
        "status": o[0].status,
        "order_time": o[0].order_time
    } for o in orders]


@router.get("/top-products")
def get_top_products(limit: int = 10, db: Session = Depends(get_db)) -> List[Dict]:
    """获取热销商品"""
    products = db.query(
        Product,
        func.sum(OrderItem.quantity).label("total_sales")
    ).join(
        OrderItem, Product.product_id == OrderItem.product_id
    ).group_by(Product.product_id).order_by(
        func.sum(OrderItem.quantity).desc()
    ).limit(limit).all()

    return [{
        "product_id": p[0].product_id,
        "product_name": p[0].product_name,
        "category": p[0].category,
        "price": float(p[0].price),
        "sales_count": int(p[1] or 0)
    } for p in products]


@router.get("/campaign-stats")
def get_campaign_stats(db: Session = Depends(get_db)) -> List[Dict]:
    """获取营销活动统计"""
    campaigns = db.query(Campaign).all()

    return [{
        "campaign_id": c.campaign_id,
        "campaign_name": c.campaign_name,
        "campaign_type": c.campaign_type,
        "status": c.status,
        "exposure_count": c.exposure_count,
        "click_count": c.click_count,
        "conversion_count": c.conversion_count,
        "ctr": c.click_count / c.exposure_count if c.exposure_count > 0 else 0,
        "cvr": c.conversion_count / c.click_count if c.click_count > 0 else 0,
        "revenue": float(c.revenue)
    } for c in campaigns]
