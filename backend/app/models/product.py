from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Product(Base):
    """商品表"""
    __tablename__ = "products"

    product_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    product_name = Column(String(200), nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)  # 商品品类
    sub_category = Column(String(100), nullable=True)  # 子品类
    brand = Column(String(100), nullable=True)
    price = Column(Float, nullable=False)
    cost = Column(Float, nullable=True)
    stock = Column(Integer, default=0)
    sales_count = Column(Integer, default=0)  # 销量
    rating = Column(Float, default=5.0)  # 评分
    is_active = Column(Boolean, default=True)
    create_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    order_items = relationship("OrderItem", back_populates="product")

    def __repr__(self):
        return f"<Product {self.product_name}>"
