"""
RFM分析路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, List

from app.database import get_db
from app.models import User, UserRFMScore

router = APIRouter(prefix="/rfm", tags=["RFM分析"])


@router.post("/calculate")
def calculate_rfm(db: Session = Depends(get_db)) -> Dict:
    """执行RFM分析"""
    try:
        from app.algorithms.rfm import ImprovedRFM

        rfm_analyzer = ImprovedRFM(db)
        scored_df, stats = rfm_analyzer.run()
        count = rfm_analyzer.save_results(scored_df)

        return {
            "success": True,
            "message": f"RFM分析完成，共计算 {count} 个用户",
            "level_distribution": stats["level_distribution"]
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/list")
def list_rfm_scores(
    page: int = 1,
    page_size: int = 20,
    rfm_level: str = None,
    db: Session = Depends(get_db)
) -> Dict:
    """获取RFM评分列表"""
    try:
        query = db.query(UserRFMScore, User.username).join(
            User, UserRFMScore.user_id == User.user_id
        )

        if rfm_level:
            query = query.filter(UserRFMScore.rfm_level == rfm_level)

        total = query.count()

        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()

        scores = []
        for rfm, username in items:
            scores.append({
                "user_id": rfm.user_id,
                "username": username,
                "recency": rfm.recency,
                "recency_score": rfm.recency_score,
                "frequency": rfm.frequency,
                "frequency_score": rfm.frequency_score,
                "monetary": rfm.monetary,
                "monetary_score": rfm.monetary_score,
                "scene_contribution": rfm.scene_contribution,
                "scene_score": rfm.scene_score,
                "interaction_frequency": rfm.interaction_frequency,
                "interaction_score": rfm.interaction_score,
                "total_score": rfm.total_score,
                "rfm_level": rfm.rfm_level,
                "level_description": rfm.level_description
            })

        return {
            "success": True,
            "total": total,
            "page": page,
            "page_size": page_size,
            "scores": scores
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/levels")
def get_rfm_levels(db: Session = Depends(get_db)) -> Dict:
    """获取RFM等级统计"""
    try:
        levels = db.query(
            UserRFMScore.rfm_level,
            UserRFMScore.level_description,
            func.count(UserRFMScore.user_id).label("user_count"),
            func.avg(UserRFMScore.recency).label("avg_recency"),
            func.avg(UserRFMScore.frequency).label("avg_frequency"),
            func.avg(UserRFMScore.monetary).label("avg_monetary"),
            func.avg(UserRFMScore.total_score).label("avg_total_score")
        ).group_by(UserRFMScore.rfm_level).all()

        total_users = db.query(UserRFMScore).count()

        level_stats = []
        for level in levels:
            percentage = (level.user_count / total_users * 100) if total_users > 0 else 0
            level_stats.append({
                "level_name": level.rfm_level,
                "level_description": level.level_description or "",
                "user_count": level.user_count,
                "percentage": round(percentage, 2),
                "avg_recency": round(float(level.avg_recency or 0), 2),
                "avg_frequency": round(float(level.avg_frequency or 0), 2),
                "avg_monetary": round(float(level.avg_monetary or 0), 2),
                "avg_total_score": round(float(level.avg_total_score or 0), 2)
            })

        return {
            "success": True,
            "total_users": total_users,
            "levels": level_stats
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/distribution")
def get_rfm_distribution(db: Session = Depends(get_db)) -> Dict:
    """获取RFM分布"""
    try:
        # 等级分布
        level_dist = db.query(
            UserRFMScore.rfm_level,
            func.count(UserRFMScore.user_id)
        ).group_by(UserRFMScore.rfm_level).all()

        # 总分分布
        score_buckets = [
            (0, 2, "低分区"),
            (2, 3, "中低区"),
            (3, 4, "中高区"),
            (4, 5.1, "高分区")
        ]

        score_dist = []
        for low, high, label in score_buckets:
            count = db.query(func.count(UserRFMScore.rfm_id)).filter(
                UserRFMScore.total_score >= low,
                UserRFMScore.total_score < high
            ).scalar()
            score_dist.append({"label": label, "count": count})

        return {
            "success": True,
            "level_distribution": {
                "labels": [l[0] for l in level_dist],
                "values": [l[1] for l in level_dist]
            },
            "score_distribution": score_dist
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/top-users")
def get_top_rfm_users(
    level: str = None,
    limit: int = 10,
    db: Session = Depends(get_db)
) -> Dict:
    """获取RFM排名靠前的用户"""
    try:
        query = db.query(UserRFMScore, User.username).join(
            User, UserRFMScore.user_id == User.user_id
        )

        if level:
            query = query.filter(UserRFMScore.rfm_level == level)

        items = query.order_by(UserRFMScore.total_score.desc()).limit(limit).all()

        rankings = []
        for i, (rfm, username) in enumerate(items, 1):
            rankings.append({
                "rank": i,
                "user_id": rfm.user_id,
                "username": username,
                "total_score": rfm.total_score,
                "rfm_level": rfm.rfm_level,
                "monetary": rfm.monetary
            })

        return {
            "success": True,
            "rankings": rankings
        }

    except Exception as e:
        return {"success": False, "message": str(e)}
