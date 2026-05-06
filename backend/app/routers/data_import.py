"""
数据导入路由
"""
import pandas as pd
import json
from fastapi import APIRouter, Depends, UploadFile, File, Form
from sqlalchemy.orm import Session
from typing import Optional, List, Dict
from datetime import datetime

from app.database import get_db
from app.models import User, Product, Order, OrderItem, UserBehavior

router = APIRouter(prefix="/data", tags=["数据导入"])

# 支持的文件类型
VALID_EXTENSIONS = {".csv", ".xlsx", ".xls"}


def validate_file(filename: str) -> bool:
    """验证文件扩展名"""
    return any(filename.endswith(ext) for ext in VALID_EXTENSIONS)


def parse_file(file_path: str, table_type: str) -> pd.DataFrame:
    """解析文件为DataFrame"""
    if file_path.endswith(".csv"):
        df = pd.read_csv(file_path)
    else:
        df = pd.read_excel(file_path)

    # 标准化列名
    df.columns = df.columns.str.lower().str.strip()

    return df


@router.post("/import")
def import_data(
    table_type: str = Form(...),
    file: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
) -> Dict:
    """导入数据"""
    try:
        if file:
            # 保存上传文件
            import io
            contents = file.file.read()

            if file.filename.endswith(".csv"):
                df = pd.read_csv(io.StringIO(contents.decode("utf-8")))
            else:
                df = pd.read_excel(io.BytesIO(contents))
        else:
            return {"success": False, "message": "请上传文件"}

        # 标准化列名
        df.columns = df.columns.str.lower().str.strip()

        count = 0

        if table_type == "users":
            for _, row in df.iterrows():
                user = User(
                    username=row.get("username", f"user_{row.name}"),
                    gender=row.get("gender"),
                    age=int(row["age"]) if pd.notna(row.get("age")) else None,
                    province=row.get("province"),
                    city=row.get("city"),
                    total_spent=float(row["total_spent"]) if pd.notna(row.get("total_spent")) else 0
                )
                db.add(user)
                count += 1

        elif table_type == "products":
            for _, row in df.iterrows():
                product = Product(
                    product_name=row.get("product_name", "未命名商品"),
                    category=row.get("category", "未分类"),
                    sub_category=row.get("sub_category"),
                    brand=row.get("brand"),
                    price=float(row["price"]) if pd.notna(row.get("price")) else 0,
                    cost=float(row["cost"]) if pd.notna(row.get("cost")) else None,
                    stock=int(row["stock"]) if pd.notna(row.get("stock")) else 0
                )
                db.add(product)
                count += 1

        elif table_type == "orders":
            for _, row in df.iterrows():
                order = Order(
                    order_no=row.get("order_no", f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{row.name}"),
                    user_id=int(row["user_id"]),
                    total_amount=float(row.get("total_amount", 0)),
                    discount_amount=float(row.get("discount_amount", 0)),
                    actual_amount=float(row.get("actual_amount", 0)),
                    status=row.get("status", "pending"),
                    payment_method=row.get("payment_method")
                )
                db.add(order)
                count += 1

        elif table_type == "order_items":
            for _, row in df.iterrows():
                item = OrderItem(
                    order_id=int(row["order_id"]),
                    product_id=int(row["product_id"]),
                    product_name=row.get("product_name", "未命名"),
                    category=row.get("category", "未分类"),
                    price=float(row.get("price", 0)),
                    quantity=int(row.get("quantity", 1)),
                    subtotal=float(row.get("subtotal", 0))
                )
                db.add(item)
                count += 1

        elif table_type == "behaviors":
            for _, row in df.iterrows():
                behavior = UserBehavior(
                    user_id=int(row["user_id"]),
                    product_id=int(row["product_id"]) if pd.notna(row.get("product_id")) else None,
                    behavior_type=row.get("behavior_type", "browse"),
                    category=row.get("category"),
                    brand=row.get("brand"),
                    price=float(row["price"]) if pd.notna(row.get("price")) else None,
                    amount=float(row["amount"]) if pd.notna(row.get("amount")) else None
                )
                db.add(behavior)
                count += 1

        else:
            return {"success": False, "message": f"不支持的表类型: {table_type}"}

        db.commit()

        return {
            "success": True,
            "message": f"成功导入 {count} 条数据到 {table_type}",
            "count": count
        }

    except Exception as e:
        db.rollback()
        return {"success": False, "message": f"导入失败: {str(e)}"}


@router.get("/list/{table_type}")
def list_data(
    table_type: str,
    page: int = 1,
    page_size: int = 20,
    db: Session = Depends(get_db)
) -> Dict:
    """获取数据列表"""
    try:
        model_map = {
            "users": User,
            "products": Product,
            "orders": Order,
            "order_items": OrderItem,
            "behaviors": UserBehavior
        }

        model = model_map.get(table_type)
        if not model:
            return {"success": False, "message": f"不支持的表类型: {table_type}"}

        query = db.query(model)
        total = query.count()

        offset = (page - 1) * page_size
        items = query.offset(offset).limit(page_size).all()

        # 转换为字典
        data = []
        for item in items:
            item_dict = {}
            for col in model.__table__.columns:
                value = getattr(item, col.name)
                if isinstance(value, datetime):
                    value = value.strftime("%Y-%m-%d %H:%M:%S")
                item_dict[col.name] = value
            data.append(item_dict)

        return {
            "success": True,
            "total": total,
            "page": page,
            "page_size": page_size,
            "data": data
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.get("/stats/{table_type}")
def get_table_stats(table_type: str, db: Session = Depends(get_db)) -> Dict:
    """获取表统计信息"""
    try:
        model_map = {
            "users": User,
            "products": Product,
            "orders": Order,
            "order_items": OrderItem,
            "behaviors": UserBehavior
        }

        model = model_map.get(table_type)
        if not model:
            return {"success": False, "message": f"不支持的表类型: {table_type}"}

        total = db.query(model).count()

        # 获取列信息
        columns = [col.name for col in model.__table__.columns]

        # 获取样本数据
        sample = db.query(model).limit(3).all()
        sample_data = []
        for item in sample:
            item_dict = {}
            for col in columns:
                value = getattr(item, col)
                if isinstance(value, datetime):
                    value = value.strftime("%Y-%m-%d %H:%M:%S")
                item_dict[col] = value
            sample_data.append(item_dict)

        return {
            "success": True,
            "table_name": table_type,
            "total_count": total,
            "fields": columns,
            "sample_data": sample_data
        }

    except Exception as e:
        return {"success": False, "message": str(e)}


@router.delete("/clear/{table_type}")
def clear_table(table_type: str, db: Session = Depends(get_db)) -> Dict:
    """清空表数据"""
    try:
        model_map = {
            "users": User,
            "products": Product,
            "orders": Order,
            "order_items": OrderItem,
            "behaviors": UserBehavior
        }

        model = model_map.get(table_type)
        if not model:
            return {"success": False, "message": f"不支持的表类型: {table_type}"}

        db.query(model).delete()
        db.commit()

        return {"success": True, "message": f"已清空 {table_type} 表数据"}

    except Exception as e:
        db.rollback()
        return {"success": False, "message": str(e)}
