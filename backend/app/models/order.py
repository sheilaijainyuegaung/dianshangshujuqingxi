from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from app.database import Base


class Order(Base):
    """订单表"""
    __tablename__ = "orders"

    order_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_no = Column(String(50), unique=True, index=True, nullable=False)  # 订单号
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False, index=True)
    total_amount = Column(Float, nullable=False)  # 订单总金额
    discount_amount = Column(Float, default=0.0)  # 优惠金额
    actual_amount = Column(Float, nullable=False)  # 实付金额
    status = Column(String(20), default="pending")  # pending/paid/shipped/delivered/cancelled
    payment_method = Column(String(20), nullable=True)  # 支付方式
    payment_time = Column(DateTime, nullable=True)
    order_time = Column(DateTime, default=datetime.now, index=True)
    ship_time = Column(DateTime, nullable=True)
    deliver_time = Column(DateTime, nullable=True)
    cancel_time = Column(DateTime, nullable=True)
    is_deleted = Column(Boolean, default=False)
    create_time = Column(DateTime, default=datetime.now)
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now)

    # 关系
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")

    def __repr__(self):
        return f"<Order {self.order_no}>"


class OrderItem(Base):
    """订单明细表"""
    __tablename__ = "order_items"

    item_id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    order_id = Column(Integer, ForeignKey("orders.order_id"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.product_id"), nullable=False, index=True)
    product_name = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)  # 下单时的价格
    quantity = Column(Integer, default=1)
    subtotal = Column(Float, nullable=False)
    create_time = Column(DateTime, default=datetime.now)

    # 关系
    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")

    def __repr__(self):
        return f"<OrderItem {self.item_id}>"
