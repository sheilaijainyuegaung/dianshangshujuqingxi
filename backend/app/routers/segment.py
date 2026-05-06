"""
用户分群路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, List

from app.database import get_db
from app.models import User, UserSegment, UserProfile

router = APIRouter(prefix="/segments", tags=["用户分群"])


@router.post("/cluster")
def perform_clustering(
    n_clusters: int = 5,
    db: Session = Depends(get_db)
) -> Dict:
    """执行用户聚类分群"""
    try:
        from app.algorithms.cluster import UserCluster

        cluster = UserCluster(db)

        # 执行聚类
        result = cluster.train(n_clusters=n_clusters)

        # 保存分群结果
        count = cluster.save_segments(result["segment_names"])

        return {
            "success": True,
            "message": f"聚类完成，共 {result['total_users']} 用户分为 {n_clusters} 个群体",
            "total_users": result["total_users"],
            "cluster_count": n_clusters,
            "cluster_stats": result["cluster_stats"]
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/list")
def list_segments(
    page: int = 1,
    page_size: int = 20,
    segment_name: str = None,
    db: Session = Depends(get_db)
) -> Dict:
    """获取分群列表"""
    try:
        query = db.query(UserSegment, User.username).join(
            User, UserSegment.user_id == User.user_id
        )

        if segment_name:
            query = query.filter(UserSegment.segment_name == segment_name)

        total = query.count()

        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()

        segments = []
        for segment, username in items:
            segments.append({
                "user_id": segment.user_id,
                "username": username,
                "segment_name": segment.segment_name,
                "segment_description": segment.segment_description,
                "cluster_label": segment.cluster_label,
                "avg_order_amount": segment.avg_order_amount,
                "order_frequency": segment.order_frequency,
                "activity_score": segment.activity_score,
                "category_diversity": segment.category_diversity,
                "price_sensitivity": segment.price_sensitivity,
                "generate_time": segment.generate_time
            })

        return {
            "success": True,
            "total": total,
            "page": page,
            "page_size": page_size,
            "segments": segments
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/stats")
def get_segment_stats(db: Session = Depends(get_db)) -> Dict:
    """获取分群统计"""
    try:
        # 按分群聚合
        segment_groups = db.query(
            UserSegment.segment_name,
            UserSegment.cluster_label,
            UserSegment.segment_description,
            func.count(UserSegment.user_id).label("user_count"),
            func.avg(UserSegment.avg_order_amount).label("avg_order_amount"),
            func.avg(UserSegment.order_frequency).label("avg_order_frequency"),
            func.avg(UserSegment.activity_score).label("avg_activity_score"),
            func.avg(UserSegment.category_diversity).label("avg_category_diversity"),
            func.avg(UserSegment.price_sensitivity).label("avg_price_sensitivity")
        ).group_by(UserSegment.segment_name).all()

        total_users = db.query(UserSegment).count()

        segment_stats = []
        for sg in segment_groups:
            percentage = (sg.user_count / total_users * 100) if total_users > 0 else 0
            segment_stats.append({
                "cluster_label": sg.cluster_label,
                "segment_name": sg.segment_name,
                "segment_description": sg.segment_description or "",
                "user_count": sg.user_count,
                "percentage": round(percentage, 2),
                "avg_order_amount": round(float(sg.avg_order_amount or 0), 2),
                "avg_order_frequency": round(float(sg.avg_order_frequency or 0), 2),
                "avg_activity_score": round(float(sg.avg_activity_score or 0), 2),
                "avg_category_diversity": round(float(sg.avg_category_diversity or 0), 2),
                "avg_price_sensitivity": round(float(sg.avg_price_sensitivity or 0), 2)
            })

        # 分群分布
        segment_dist = {s.segment_name: s.user_count for s in segment_groups}

        return {
            "success": True,
            "total_users": total_users,
            "segment_stats": segment_stats,
            "segment_distribution": segment_dist
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/radar/{segment_name}")
def get_segment_radar(segment_name: str, db: Session = Depends(get_db)) -> Dict:
    """获取分群雷达图数据"""
    try:
        # 获取指定分群的平均特征
        stats = db.query(
            func.avg(UserSegment.avg_order_amount).label("avg_amount"),
            func.avg(UserSegment.order_frequency).label("avg_freq"),
            func.avg(UserSegment.activity_score).label("avg_activity"),
            func.avg(UserSegment.category_diversity).label("avg_diversity"),
            func.avg(UserSegment.price_sensitivity).label("avg_sensitivity")
        ).filter(UserSegment.segment_name == segment_name).first()

        # 归一化到0-100
        max_values = {
            "avg_order_amount": 1000,
            "order_frequency": 20,
            "activity_score": 500,
            "category_diversity": 1,
            "price_sensitivity": 1
        }

        return {
            "success": True,
            "segment_name": segment_name,
            "radar_data": {
                "avg_order_amount": min(round(float(stats.avg_amount or 0) / max_values["avg_order_amount"] * 100, 2), 100),
                "order_frequency": min(round(float(stats.avg_freq or 0) / max_values["order_frequency"] * 100, 2), 100),
                "activity_score": min(round(float(stats.avg_activity or 0) / max_values["activity_score"] * 100, 2), 100),
                "category_diversity": min(round(float(stats.avg_diversity or 0) / max_values["category_diversity"] * 100, 2), 100),
                "price_sensitivity": min(round(float(stats.avg_sensitivity or 0) / max_values["price_sensitivity"] * 100, 2), 100)
            }
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/distribution-chart")
def get_segment_distribution_chart(db: Session = Depends(get_db)) -> Dict:
    """获取分群分布图表数据"""
    try:
        # 各分群用户数量
        segment_counts = db.query(
            UserSegment.segment_name,
            func.count(UserSegment.user_id).label("count")
        ).group_by(UserSegment.segment_name).all()

        # 各分群的平均指标
        segment_metrics = db.query(
            UserSegment.segment_name,
            func.avg(UserSegment.avg_order_amount).label("avg_amount"),
            func.avg(UserSegment.order_frequency).label("avg_freq"),
            func.avg(UserSegment.activity_score).label("avg_activity")
        ).group_by(UserSegment.segment_name).all()

        return {
            "success": True,
            "distribution": {
                "labels": [s[0] for s in segment_counts],
                "values": [s[1] for s in segment_counts]
            },
            "metrics": [{
                "name": m[0],
                "avg_order_amount": round(float(m[1] or 0), 2),
                "avg_order_frequency": round(float(m[2] or 0), 2),
                "avg_activity_score": round(float(m[3] or 0), 2)
            } for m in segment_metrics]
        }

    except Exception as e:
        return {"success": False, "message": str(e)}
