from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class DataImportRequest(BaseModel):
    """数据导入请求"""
    table_type: str  # users/products/orders/order_items/behaviors
    file_path: Optional[str] = None
    data: Optional[List[Dict[str, Any]]] = None  # 直接传入数据


class DataCleanRequest(BaseModel):
    """数据清洗请求"""
    table_type: str
    operations: List[str]  # ["remove_duplicates", "handle_missing", "handle_outliers", "standardize"]
    params: Optional[Dict[str, Any]] = None


class CleanResult(BaseModel):
    """清洗结果"""
    original_count: int
    after_clean_count: int
    removed_duplicates: int
    filled_missing: int
    handled_outliers: int


class FeatureGenerateRequest(BaseModel):
    """特征生成请求"""
    user_id: Optional[int] = None  # 指定用户，为空则处理全部


class FeatureItem(BaseModel):
    """特征项"""
    feature_name: str
    feature_value: Any
    description: str


class DataStatsResponse(BaseModel):
    """数据统计响应"""
    table_name: str
    total_count: int
    fields: List[str]
    sample_data: List[Dict[str, Any]]
    null_counts: Dict[str, int]
