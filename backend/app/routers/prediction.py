"""
消费倾向预测路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, List, Optional

from app.database import get_db
from app.models import User, UserPrediction

router = APIRouter(prefix="/predictions", tags=["消费倾向预测"])


@router.post("/train")
def train_model(
    epochs: int = 10,
    batch_size: int = 32,
    test_size: float = 0.2,
    db: Session = Depends(get_db)
) -> Dict:
    """训练预测模型"""
    try:
        from app.algorithms.lstm_model import LSTMPredictor

        predictor = LSTMPredictor(db)
        result = predictor.train(
            epochs=epochs,
            batch_size=batch_size,
            test_size=test_size
        )

        return {
            "success": True,
            "message": "模型训练完成",
            "model_info": result
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.post("/predict")
def make_predictions(
    user_id: int = None,
    db: Session = Depends(get_db)
) -> Dict:
    """执行预测"""
    try:
        from app.algorithms.lstm_model import LSTMPredictor

        predictor = LSTMPredictor(db)
        predictions = predictor.predict(user_id)
        count = predictor.save_predictions(predictions)

        high_potential = sum(1 for p in predictions if p["purchase_probability"] >= 0.5)

        return {
            "success": True,
            "message": f"预测完成，共 {count} 个用户",
            "high_potential_users": high_potential,
            "predictions": predictions[:10]  # 返回前10个作为预览
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/list")
def list_predictions(
    page: int = 1,
    page_size: int = 20,
    churn_risk: str = None,
    activation: str = None,
    db: Session = Depends(get_db)
) -> Dict:
    """获取预测结果列表"""
    try:
        query = db.query(UserPrediction, User.username).join(
            User, UserPrediction.user_id == User.user_id
        )

        if churn_risk:
            query = query.filter(UserPrediction.churn_risk == churn_risk)
        if activation == "是":
            query = query.filter(UserPrediction.activation_suggestion == "是")

        total = query.count()

        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()

        predictions = []
        for pred, username in items:
            predictions.append({
                "user_id": pred.user_id,
                "username": username,
                "purchase_probability": pred.purchase_probability,
                "repurchase_probability": pred.repurchase_probability,
                "predicted_category": pred.predicted_category,
                "activation_suggestion": pred.activation_suggestion,
                "churn_risk": pred.churn_risk,
                "confidence": pred.confidence,
                "prediction_explanation": pred.prediction_explanation,
                "model_name": pred.model_name,
                "model_version": pred.model_version,
                "generate_time": pred.generate_time
            })

        return {
            "success": True,
            "total": total,
            "page": page,
            "page_size": page_size,
            "predictions": predictions
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/stats")
def get_prediction_stats(db: Session = Depends(get_db)) -> Dict:
    """获取预测统计"""
    try:
        # 流失风险分布
        churn_dist = db.query(
            UserPrediction.churn_risk,
            func.count(UserPrediction.prediction_id)
        ).group_by(UserPrediction.churn_risk).all()

        # 促活建议分布
        activation_dist = db.query(
            UserPrediction.activation_suggestion,
            func.count(UserPrediction.prediction_id)
        ).group_by(UserPrediction.activation_suggestion).all()

        # 购买概率分布
        prob_buckets = [
            (0, 0.2, "低购买意向"),
            (0.2, 0.4, "中等购买意向"),
            (0.4, 0.6, "较高购买意向"),
            (0.6, 1.0, "高购买意向")
        ]

        prob_dist = []
        for low, high, label in prob_buckets:
            count = db.query(func.count(UserPrediction.prediction_id)).filter(
                UserPrediction.purchase_probability >= low,
                UserPrediction.purchase_probability < high
            ).scalar()
            prob_dist.append({"label": label, "count": count})

        # 预测品类分布
        category_dist = db.query(
            UserPrediction.predicted_category,
            func.count(UserPrediction.prediction_id)
        ).filter(
            UserPrediction.predicted_category != None
        ).group_by(UserPrediction.predicted_category).all()

        return {
            "success": True,
            "churn_distribution": {
                "labels": [c[0] or "未知" for c in churn_dist],
                "values": [c[1] for c in churn_dist]
            },
            "activation_distribution": {
                "labels": [a[0] or "未知" for a in activation_dist],
                "values": [a[1] for a in activation_dist]
            },
            "probability_distribution": prob_dist,
            "category_distribution": {
                "labels": [c[0] for c in category_dist],
                "values": [c[1] for c in category_dist]
            }
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/high-potential")
def get_high_potential_users(
    limit: int = 20,
    db: Session = Depends(get_db)
) -> Dict:
    """获取高潜力用户"""
    try:
        items = db.query(UserPrediction, User.username).join(
            User, UserPrediction.user_id == User.user_id
        ).order_by(
            UserPrediction.purchase_probability.desc()
        ).limit(limit).all()

        users = []
        for pred, username in items:
            users.append({
                "user_id": pred.user_id,
                "username": username,
                "purchase_probability": pred.purchase_probability,
                "predicted_category": pred.predicted_category,
                "activation_suggestion": pred.activation_suggestion
            })

        return {
            "success": True,
            "high_potential_users": users
        }

    except Exception as e:
        return {"success": False, "message": str(e)}
