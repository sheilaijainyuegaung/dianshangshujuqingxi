"""
数据库初始化脚本
"""
import sys
import os

# 添加backend目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import engine, Base, SessionLocal
from app.models import (
    User, Product, Order, OrderItem, UserBehavior,
    UserProfile, UserSegment, UserRFMScore, UserPrediction,
    MarketingStrategy, Campaign, ExperimentResult
)


def init_tables():
    """初始化所有表"""
    print("正在创建数据库表...")
    Base.metadata.create_all(bind=engine)
    print("数据库表创建完成!")


def drop_tables():
    """删除所有表"""
    print("正在删除数据库表...")
    Base.metadata.drop_all(bind=engine)
    print("数据库表删除完成!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="数据库初始化工具")
    parser.add_argument("--drop", action="store_true", help="删除现有表")
    args = parser.parse_args()

    if args.drop:
        drop_tables()

    init_tables()
    print("数据库初始化完成!")
