"""
实验分析路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, List
from datetime import datetime

from app.database import get_db
from app.models import ExperimentResult, Campaign

router = APIRouter(prefix="/experiments", tags=["实验分析"])


@router.get("/list")
def list_experiments(
    page: int = 1,
    page_size: int = 20,
    status: str = None,
    db: Session = Depends(get_db)
) -> Dict:
    """获取实验列表"""
    try:
        query = db.query(ExperimentResult)

        if status:
            query = query.filter(ExperimentResult.status == status)

        total = query.count()

        offset = (page - 1) * page_size
        items = query.order_by(ExperimentResult.create_time.desc()).offset(offset).limit(page_size).all()

        experiments = []
        for exp in items:
            experiments.append({
                "experiment_id": exp.experiment_id,
                "experiment_name": exp.experiment_name,
                "group_a_name": exp.group_a_name,
                "group_b_name": exp.group_b_name,
                "group_a_size": exp.group_a_size,
                "group_b_size": exp.group_b_size,
                "group_a_ctr": exp.group_a_ctr,
                "group_b_ctr": exp.group_b_ctr,
                "group_a_cvr": exp.group_a_cvr,
                "group_b_cvr": exp.group_b_cvr,
                "group_a_roi": exp.group_a_roi,
                "group_b_roi": exp.group_b_roi,
                "uplift_ctr": exp.uplift_ctr,
                "uplift_cvr": exp.uplift_cvr,
                "uplift_roi": exp.uplift_roi,
                "is_significant": bool(exp.is_significant),
                "status": exp.status,
                "conclusion": exp.conclusion,
                "recommendation": exp.recommendation,
                "create_time": exp.create_time
            })

        return {
            "success": True,
            "total": total,
            "page": page,
            "page_size": page_size,
            "experiments": experiments
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/detail/{experiment_id}")
def get_experiment_detail(experiment_id: int, db: Session = Depends(get_db)) -> Dict:
    """获取实验详情"""
    try:
        exp = db.query(ExperimentResult).filter(
            ExperimentResult.experiment_id == experiment_id
        ).first()

        if not exp:
            return {"success": False, "message": "实验不存在"}

        return {
            "success": True,
            "experiment": {
                "experiment_id": exp.experiment_id,
                "experiment_name": exp.experiment_name,
                "group_a_name": exp.group_a_name,
                "group_b_name": exp.group_b_name,
                "group_a_size": exp.group_a_size,
                "group_b_size": exp.group_b_size,
                "group_a_ctr": exp.group_a_ctr,
                "group_b_ctr": exp.group_b_ctr,
                "group_a_cvr": exp.group_a_cvr,
                "group_b_cvr": exp.group_b_cvr,
                "group_a_repurchase_rate": exp.group_a_repurchase_rate,
                "group_b_repurchase_rate": exp.group_b_repurchase_rate,
                "group_a_avg_order_amount": exp.group_a_avg_order_amount,
                "group_b_avg_order_amount": exp.group_b_avg_order_amount,
                "group_a_revenue": exp.group_a_revenue,
                "group_b_revenue": exp.group_b_revenue,
                "group_a_roi": exp.group_a_roi,
                "group_b_roi": exp.group_b_roi,
                "uplift_ctr": exp.uplift_ctr,
                "uplift_cvr": exp.uplift_cvr,
                "uplift_repurchase": exp.uplift_repurchase,
                "uplift_roi": exp.uplift_roi,
                "p_value": exp.p_value,
                "confidence_level": exp.confidence_level,
                "is_significant": bool(exp.is_significant),
                "status": exp.status,
                "conclusion": exp.conclusion,
                "recommendation": exp.recommendation,
                "start_time": exp.start_time,
                "end_time": exp.end_time
            }
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/comparison-chart/{experiment_id}")
def get_experiment_comparison(experiment_id: int, db: Session = Depends(get_db)) -> Dict:
    """获取实验对比图表数据"""
    try:
        exp = db.query(ExperimentResult).filter(
            ExperimentResult.experiment_id == experiment_id
        ).first()

        if not exp:
            return {"success": False, "message": "实验不存在"}

        # 指标对比数据
        metrics = ["CTR", "CVR", "复购率", "ROI", "客单价"]
        group_a_values = [
            exp.group_a_ctr * 100,
            exp.group_a_cvr * 100,
            exp.group_a_repurchase_rate * 100,
            exp.group_a_roi,
            exp.group_a_avg_order_amount
        ]
        group_b_values = [
            exp.group_b_ctr * 100,
            exp.group_b_cvr * 100,
            exp.group_b_repurchase_rate * 100,
            exp.group_b_roi,
            exp.group_b_avg_order_amount
        ]

        # 增量数据
        uplift_data = [
            exp.uplift_ctr * 100,
            exp.uplift_cvr * 100,
            exp.uplift_repurchase * 100,
            exp.uplift_roi,
            0  # 客单价无增量
        ]

        return {
            "success": True,
            "comparison": {
                "metrics": metrics,
                "group_a": group_a_values,
                "group_b": group_b_values,
                "uplift": uplift_data
            },
            "summary": {
                "significant": bool(exp.is_significant),
                "winner": "B组" if exp.uplift_cvr > 0 else ("A组" if exp.uplift_cvr < 0 else "无显著差异"),
                "recommendation": exp.recommendation
            }
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.post("/init-demo")
def init_demo_experiments(db: Session = Depends(get_db)) -> Dict:
    """初始化演示实验数据"""
    try:
        # 清除旧数据
        db.query(ExperimentResult).delete()

        demo_experiments = [
            {
                "experiment_name": "优惠券面额A/B测试",
                "group_a_name": "10元无门槛券",
                "group_b_name": "20元满100可用券",
                "group_a_size": 5000,
                "group_b_size": 5000,
                "group_a_ctr": 0.12,
                "group_b_ctr": 0.15,
                "group_a_cvr": 0.03,
                "group_b_cvr": 0.045,
                "group_a_repurchase_rate": 0.15,
                "group_b_repurchase_rate": 0.22,
                "group_a_avg_order_amount": 85.5,
                "group_b_avg_order_amount": 128.3,
                "group_a_revenue": 1282500,
                "group_b_revenue": 2886750,
                "group_a_roi": 2.5,
                "group_b_roi": 3.8,
                "uplift_ctr": 0.025,
                "uplift_cvr": 0.015,
                "uplift_repurchase": 0.07,
                "uplift_roi": 1.3,
                "p_value": 0.023,
                "is_significant": 1,
                "status": "finished",
                "conclusion": "B组高面额优惠券策略表现显著优于A组",
                "recommendation": "建议采用20元满100可用券策略"
            },
            {
                "experiment_name": "推送时间A/B测试",
                "group_a_name": "上午10点推送",
                "group_b_name": "晚上8点推送",
                "group_a_size": 3000,
                "group_b_size": 3000,
                "group_a_ctr": 0.08,
                "group_b_ctr": 0.18,
                "group_a_cvr": 0.02,
                "group_b_cvr": 0.038,
                "group_a_repurchase_rate": 0.1,
                "group_b_repurchase_rate": 0.18,
                "group_a_avg_order_amount": 92.3,
                "group_b_avg_order_amount": 105.6,
                "group_a_revenue": 553800,
                "group_b_revenue": 1140480,
                "group_a_roi": 1.8,
                "group_b_roi": 2.9,
                "uplift_ctr": 0.10,
                "uplift_cvr": 0.018,
                "uplift_repurchase": 0.08,
                "uplift_roi": 1.1,
                "p_value": 0.015,
                "is_significant": 1,
                "status": "finished",
                "conclusion": "晚上8点推送的打开率和转化率显著高于上午10点",
                "recommendation": "建议将推送时间调整为晚上8点"
            },
            {
                "experiment_name": "首页布局A/B测试",
                "group_a_name": "爆款推荐优先",
                "group_b_name": "个性化推荐优先",
                "group_a_size": 4000,
                "group_b_size": 4000,
                "group_a_ctr": 0.22,
                "group_b_ctr": 0.28,
                "group_a_cvr": 0.05,
                "group_b_cvr": 0.072,
                "group_a_repurchase_rate": 0.2,
                "group_b_repurchase_rate": 0.28,
                "group_a_avg_order_amount": 110.5,
                "group_b_avg_order_amount": 125.8,
                "group_a_revenue": 4410000,
                "group_b_revenue": 5796800,
                "group_a_roi": 3.2,
                "group_b_roi": 4.1,
                "uplift_ctr": 0.06,
                "uplift_cvr": 0.022,
                "uplift_repurchase": 0.08,
                "uplift_roi": 0.9,
                "p_value": 0.008,
                "is_significant": 1,
                "status": "finished",
                "conclusion": "个性化推荐优先的布局效果更好",
                "recommendation": "建议采用个性化推荐优先的首页布局"
            }
        ]

        for exp_data in demo_experiments:
            exp = ExperimentResult(**exp_data)
            db.add(exp)

        db.commit()

        return {
            "success": True,
            "message": f"成功创建 {len(demo_experiments)} 个演示实验"
        }

    except Exception as e:
        db.rollback()
        return {"success": False, "message": str(e)}
