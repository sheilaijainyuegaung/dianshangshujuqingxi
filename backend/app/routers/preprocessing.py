"""
数据预处理路由
"""
import pandas as pd
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Dict, List
from datetime import datetime

from app.database import get_db
from app.models import User, Product, Order, OrderItem, UserBehavior

router = APIRouter(prefix="/preprocessing", tags=["数据预处理"])


def get_table_data(db: Session, table_type: str) -> pd.DataFrame:
    """获取表数据"""
    model_map = {
        "users": User,
        "products": Product,
        "orders": Order,
        "order_items": OrderItem,
        "behaviors": UserBehavior
    }

    model = model_map.get(table_type)
    if not model:
        return None

    items = db.query(model).all()
    columns = [col.name for col in model.__table__.columns]

    data = []
    for item in items:
        row = {col: getattr(item, col) for col in columns}
        data.append(row)

    return pd.DataFrame(data)


@router.post("/clean")
def clean_data(
    table_type: str,
    operations: List[str],
    db: Session = Depends(get_db)
) -> Dict:
    """执行数据清洗"""
    try:
        df = get_table_data(db, table_type)

        if df is None or len(df) == 0:
            return {"success": False, "message": "表不存在或数据为空"}

        original_count = len(df)
        stats = {
            "removed_duplicates": 0,
            "filled_missing": 0,
            "handled_outliers": 0,
            "standardized": 0
        }

        # 1. 去重
        if "remove_duplicates" in operations:
            before = len(df)
            df = df.drop_duplicates()
            stats["removed_duplicates"] = before - len(df)

        # 2. 缺失值处理
        if "handle_missing" in operations:
            for col in df.columns:
                null_count = df[col].isna().sum()
                if null_count > 0:
                    if df[col].dtype in ["int64", "float64"]:
                        df[col] = df[col].fillna(0)
                    else:
                        df[col] = df[col].fillna("未知")
                    stats["filled_missing"] += null_count

        # 3. 异常值处理
        if "handle_outliers" in operations:
            numeric_cols = df.select_dtypes(include=["int64", "float64"]).columns
            for col in numeric_cols:
                if col in ["price", "amount", "quantity", "age"]:
                    Q1 = df[col].quantile(0.25)
                    Q3 = df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower = Q1 - 1.5 * IQR
                    upper = Q3 + 1.5 * IQR
                    outliers = ((df[col] < lower) | (df[col] > upper)).sum()
                    df = df[(df[col] >= lower) & (df[col] <= upper)]
                    stats["handled_outliers"] += outliers

        # 4. 标准化
        if "standardize" in operations:
            # 标准化文本字段
            text_cols = df.select_dtypes(include=["object"]).columns
            for col in text_cols:
                df[col] = df[col].str.strip()
            stats["standardized"] = len(text_cols)

        after_clean_count = len(df)

        # 同步到数据库
        _sync_to_database(db, table_type, df)

        return {
            "success": True,
            "original_count": original_count,
            "after_clean_count": after_clean_count,
            "clean_stats": stats
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


def _sync_to_database(db: Session, table_type: str, df: pd.DataFrame):
    """同步清洗后的数据到数据库"""
    model_map = {
        "users": User,
        "products": Product,
        "orders": Order,
        "order_items": OrderItem,
        "behaviors": UserBehavior
    }

    model = model_map.get(table_type)
    if not model:
        return

    # 清空原表
    db.query(model).delete()

    # 重新插入
    for _, row in df.iterrows():
        try:
            data = row.to_dict()
            # 移除NaN
            data = {k: (v if pd.notna(v) else None) for k, v in data.items()}
            obj = model(**data)
            db.add(obj)
        except Exception:
            pass

    db.commit()


@router.post("/generate-features")
def generate_features(
    user_id: int = None,
    db: Session = Depends(get_db)
) -> Dict:
    """生成用户特征"""
    try:
        from app.algorithms.profiler import ProfileBuilder

        builder = ProfileBuilder(db)

        if user_id:
            # 为单个用户生成
            profile = builder.build_profile(user_id)
            builder.save_profile(profile)
            return {"success": True, "message": f"用户 {user_id} 画像生成完成"}
        else:
            # 为所有用户生成
            count = builder.build_all_profiles()
            return {"success": True, "message": f"完成 {count} 个用户画像生成"}


    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/feature-preview")
def preview_features(
    user_id: int = None,
    db: Session = Depends(get_db)
) -> Dict:
    """预览特征数据"""
    try:
        from app.algorithms.profiler import ProfileBuilder

        builder = ProfileBuilder(db)

        if user_id:
            profile = builder.build_profile(user_id)
            return {
                "success": True,
                "user_id": user_id,
                "features": profile
            }
        else:
            # 获取前5个用户的特征
            users = db.query(User).limit(5).all()
            previews = []
            for user in users:
                profile = builder.build_profile(user.user_id)
                if profile:
                    previews.append(profile)

            return {
                "success": True,
                "previews": previews
            }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/data-quality")
def check_data_quality(db: Session = Depends(get_db)) -> Dict:
    """数据质量检查"""
    try:
        quality_report = {}

        for table_type, model in [
            ("users", User),
            ("products", Product),
            ("orders", Order),
            ("behaviors", UserBehavior)
        ]:
            total = db.query(model).count()
            columns = [col.name for col in model.__table__.columns]

            null_counts = {}
            for col in columns:
                null_count = db.query(func.count()).filter(
                    getattr(model, col) == None
                ).scalar()
                null_counts[col] = null_count

            quality_report[table_type] = {
                "total": total,
                "null_counts": null_counts
            }

        return {
            "success": True,
            "quality_report": quality_report
        }

    except Exception as e:
        return {"success": False, "message": str(e)}
