"""
系统路由 - 数据库初始化和演示数据生成
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
import subprocess
import sys
import os

from app.database import get_db

router = APIRouter(prefix="/system", tags=["系统管理"])


@router.post("/init-data")
def init_database():
    """初始化数据库和演示数据"""
    try:
        # 获取backend目录
        backend_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        # 运行seed_data.py
        result = subprocess.run(
            [sys.executable, "seed_data.py", "--drop"],
            cwd=backend_dir,
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            return {"success": True, "message": "数据初始化成功"}
        else:
            return {"success": False, "message": f"初始化失败: {result.stderr}"}
    except Exception as e:
        return {"success": False, "message": str(e)}


@router.post("/run-algorithm/{algorithm_name}")
def run_algorithm(algorithm_name: str, db: Session = Depends(get_db)):
    """运行指定算法"""
    try:
        if algorithm_name == "profile":
            from app.algorithms.profiler import ProfileBuilder
            builder = ProfileBuilder(db)
            count = builder.build_all_profiles()
            return {"success": True, "message": f"生成 {count} 个用户画像"}

        elif algorithm_name == "segment":
            from app.algorithms.cluster import UserCluster
            cluster = UserCluster(db)
            result = cluster.train(n_clusters=5)
            cluster.save_segments(result["segment_names"])
            return {"success": True, "message": f"聚类完成，分为 {result['total_users']} 个群体"}

        elif algorithm_name == "rfm":
            from app.algorithms.rfm import ImprovedRFM
            rfm = ImprovedRFM(db)
            scored_df, stats = rfm.run()
            count = rfm.save_results(scored_df)
            return {"success": True, "message": f"RFM分析完成，计算了 {count} 个用户"}

        elif algorithm_name == "prediction":
            from app.algorithms.lstm_model import LSTMPredictor
            predictor = LSTMPredictor(db)
            predictions = predictor.predict()
            count = predictor.save_predictions(predictions)
            return {"success": True, "message": f"预测完成，预测了 {count} 个用户"}

        elif algorithm_name == "strategy":
            from app.algorithms.strategy_generator import StrategyGenerator
            generator = StrategyGenerator(db)
            count = generator.generate_all_strategies()
            return {"success": True, "message": f"策略生成完成，生成了 {count} 个策略"}

        elif algorithm_name == "all":
            # 运行所有算法
            from app.algorithms.profiler import ProfileBuilder
            from app.algorithms.cluster import UserCluster
            from app.algorithms.rfm import ImprovedRFM
            from app.algorithms.lstm_model import LSTMPredictor
            from app.algorithms.strategy_generator import StrategyGenerator

            # 画像
            builder = ProfileBuilder(db)
            profile_count = builder.build_all_profiles()

            # 分群
            cluster = UserCluster(db)
            cluster_result = cluster.train(n_clusters=5)
            cluster.save_segments(cluster_result["segment_names"])

            # RFM
            rfm = ImprovedRFM(db)
            scored_df, _ = rfm.run()
            rfm.save_results(scored_df)

            # 预测
            predictor = LSTMPredictor(db)
            predictions = predictor.predict()
            pred_count = predictor.save_predictions(predictions)

            # 策略
            generator = StrategyGenerator(db)
            strategy_count = generator.generate_all_strategies()

            return {
                "success": True,
                "message": f"全部算法执行完成: {profile_count}个画像, {cluster_result['total_users']}个分群, {pred_count}个预测, {strategy_count}个策略"
            }

        else:
            return {"success": False, "message": f"未知算法: {algorithm_name}"}

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/status")
def get_status(db: Session = Depends(get_db)):
    """获取系统状态"""
    from app.models import User, Product, Order, UserBehavior, UserProfile, UserSegment, UserRFMScore, UserPrediction, MarketingStrategy

    return {
        "success": True,
        "status": {
            "users": db.query(User).count(),
            "products": db.query(Product).count(),
            "orders": db.query(Order).count(),
            "behaviors": db.query(UserBehavior).count(),
            "profiles": db.query(UserProfile).count(),
            "segments": db.query(UserSegment).count(),
            "rfm_scores": db.query(UserRFMScore).count(),
            "predictions": db.query(UserPrediction).count(),
            "strategies": db.query(MarketingStrategy).count()
        }
    }
