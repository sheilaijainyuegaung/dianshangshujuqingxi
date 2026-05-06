"""
模拟电商数据生成脚本
"""
import sys
import os
import random
from datetime import datetime, timedelta
from typing import List, Dict

# 添加backend目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.database import SessionLocal, engine, Base
from app.models import (
    User, Product, Order, OrderItem, UserBehavior,
    Campaign, ExperimentResult
)


class DataSeeder:
    """数据生成器"""

    # 地区数据
    PROVINCES = ["北京", "上海", "广东", "浙江", "江苏", "四川", "湖北", "湖南", "河南", "山东",
                 "河北", "陕西", "福建", "安徽", "辽宁", "吉林", "黑龙江", "云南", "贵州", "广西"]
    CITIES = ["北京", "上海", "广州", "深圳", "杭州", "南京", "成都", "武汉", "长沙", "郑州",
              "济南", "西安", "福州", "合肥", "沈阳", "长春", "哈尔滨", "昆明", "贵阳", "南宁"]

    # 品类数据
    CATEGORIES = {
        "数码": ["手机", "电脑", "平板", "耳机", "相机", "智能手表"],
        "服饰": ["男装", "女装", "童装", "鞋", "箱包", "配饰"],
        "家电": ["冰箱", "洗衣机", "空调", "电视", "厨电", "小家电"],
        "食品": ["零食", "生鲜", "饮料", "酒类", "茶叶", "保健品"],
        "美妆": ["护肤", "彩妆", "香水", "个护", "美妆工具"],
        "家居": ["家具", "家纺", "装饰", "卫浴", "厨具", "收纳"]
    }

    # 品牌数据
    BRANDS = {
        "数码": ["苹果", "华为", "小米", "三星", "OPPO", "vivo", "联想", "戴尔"],
        "服饰": ["优衣库", "ZARA", "H&M", "耐克", "阿迪达斯", "李宁", "安踏"],
        "家电": ["海尔", "美的", "格力", "西门子", "松下", "TCL", "小米"],
        "食品": ["三只松鼠", "百草味", "伊利", "蒙牛", "农夫山泉", "茅台"],
        "美妆": ["雅诗兰黛", "兰蔻", "SK-II", "迪奥", "YSL", "完美日记"],
        "家居": ["宜家", "索菲亚", "顾家", "欧派", "林氏木业", "梦洁"]
    }

    def __init__(self):
        self.db = SessionLocal()
        self.order_counter = 0  # 订单计数器，保证唯一性

    def generate_users(self, count: int = 1000) -> List[User]:
        """生成用户数据"""
        print(f"正在生成 {count} 个用户...")
        users = []
        start_date = datetime.now() - timedelta(days=365)

        for i in range(count):
            province = random.choice(self.PROVINCES)
            city = random.choice([c for c in self.CITIES if c != province])

            # 模拟年龄（18-60）
            age = random.randint(18, 60)

            # 模拟注册时间
            register_time = start_date + timedelta(
                days=random.randint(0, 300),
                hours=random.randint(0, 23)
            )

            # 模拟最后登录时间
            last_login_days = random.randint(0, 30)
            last_login_time = datetime.now() - timedelta(days=last_login_days)

            # 模拟累计消费
            total_spent = random.uniform(0, 50000)

            # 模拟用户等级
            if total_spent > 30000:
                user_level = "钻石会员"
            elif total_spent > 15000:
                user_level = "金牌会员"
            elif total_spent > 5000:
                user_level = "银牌会员"
            else:
                user_level = "普通会员"

            user = User(
                username=f"user_{i+1:04d}",
                gender=random.choice(["男", "女"]),
                age=age,
                province=province,
                city=city,
                register_time=register_time,
                last_login_time=last_login_time,
                user_level=user_level,
                is_active=random.choice([True, True, True, False]),
                total_spent=total_spent
            )
            users.append(user)
            self.db.add(user)

        self.db.commit()
        print(f"用户生成完成!")
        return users

    def generate_products(self) -> List[Product]:
        """生成商品数据"""
        print("正在生成商品数据...")
        products = []
        product_id = 1

        for category, sub_categories in self.CATEGORIES.items():
            brands = self.BRANDS.get(category, [])
            for sub_cat in sub_categories:
                # 每个子品类2-3个商品
                for j in range(random.randint(2, 3)):
                    price_range = {
                        "数码": (500, 10000),
                        "服饰": (50, 1000),
                        "家电": (300, 8000),
                        "食品": (10, 500),
                        "美妆": (50, 2000),
                        "家居": (100, 5000)
                    }

                    min_p, max_p = price_range.get(category, (100, 1000))
                    price = random.uniform(min_p, max_p)

                    product = Product(
                        product_name=f"{random.choice(brands) if brands else '品牌'}{sub_cat}{j+1}",
                        category=category,
                        sub_category=sub_cat,
                        brand=random.choice(brands) if brands else None,
                        price=round(price, 2),
                        cost=round(price * 0.6, 2),
                        stock=random.randint(10, 1000),
                        sales_count=random.randint(0, 500),
                        rating=round(random.uniform(4.0, 5.0), 1),
                        is_active=True
                    )
                    products.append(product)
                    self.db.add(product)
                    product_id += 1

        self.db.commit()
        print(f"商品生成完成! 共 {len(products)} 个商品")
        return products

    def generate_orders_and_behaviors(self, users: List[User], products: List[Product]):
        """生成订单和行为数据"""
        print("正在生成订单和行为数据...")

        order_count = 0
        behavior_count = 0

        for user in users:
            # 模拟用户行为
            if random.random() < 0.8:  # 80%用户有浏览行为
                browse_count = random.randint(5, 50)
                for _ in range(browse_count):
                    product = random.choice(products)
                    behavior_time = datetime.now() - timedelta(
                        days=random.randint(1, 90),
                        hours=random.randint(0, 23)
                    )
                    behavior = UserBehavior(
                        user_id=user.user_id,
                        product_id=product.product_id,
                        behavior_type="browse",
                        category=product.category,
                        brand=product.brand,
                        price=product.price,
                        behavior_time=behavior_time
                    )
                    self.db.add(behavior)
                    behavior_count += 1

            # 模拟收藏行为
            if random.random() < 0.3:
                collect_count = random.randint(1, 10)
                for _ in range(collect_count):
                    product = random.choice(products)
                    behavior = UserBehavior(
                        user_id=user.user_id,
                        product_id=product.product_id,
                        behavior_type="collect",
                        category=product.category,
                        brand=product.brand,
                        price=product.price,
                        behavior_time=datetime.now() - timedelta(days=random.randint(1, 60))
                    )
                    self.db.add(behavior)
                    behavior_count += 1

            # 模拟加购行为
            if random.random() < 0.25:
                cart_count = random.randint(1, 5)
                for _ in range(cart_count):
                    product = random.choice(products)
                    behavior = UserBehavior(
                        user_id=user.user_id,
                        behavior_type="add_cart",
                        category=product.category,
                        brand=product.brand,
                        price=product.price,
                        quantity=random.randint(1, 2),
                        amount=product.price * random.randint(1, 2),
                        behavior_time=datetime.now() - timedelta(days=random.randint(1, 30))
                    )
                    self.db.add(behavior)
                    behavior_count += 1

            # 模拟购买行为
            if random.random() < 0.6:  # 60%用户有购买行为
                order_count_user = random.randint(1, 10)
                for _ in range(order_count_user):
                    order_time = datetime.now() - timedelta(
                        days=random.randint(1, 180),
                        hours=random.randint(0, 23)
                    )

                    # 生成订单商品
                    items_count = random.randint(1, 4)
                    total_amount = 0
                    order_items = []

                    for _ in range(items_count):
                        product = random.choice(products)
                        quantity = random.randint(1, 3)
                        subtotal = product.price * quantity
                        total_amount += subtotal

                        order_item = OrderItem(
                            product_id=product.product_id,
                            product_name=product.product_name,
                            category=product.category,
                            price=product.price,
                            quantity=quantity,
                            subtotal=subtotal
                        )
                        order_items.append(order_item)

                    # 计算优惠
                    discount = total_amount * random.uniform(0.05, 0.2) if random.random() < 0.5 else 0
                    actual_amount = total_amount - discount

                    # 创建订单
                    self.order_counter += 1
                    order_no = f"ORD{self.order_counter:010d}"  # 保证唯一
                    order = Order(
                        order_no=order_no,
                        user_id=user.user_id,
                        total_amount=round(total_amount, 2),
                        discount_amount=round(discount, 2),
                        actual_amount=round(actual_amount, 2),
                        status=random.choice(["paid", "paid", "paid", "delivered"]),
                        payment_method=random.choice(["微信支付", "支付宝", "银行卡"]),
                        payment_time=order_time + timedelta(minutes=random.randint(1, 30)),
                        order_time=order_time,
                        ship_time=order_time + timedelta(hours=random.randint(1, 24)),
                        deliver_time=order_time + timedelta(days=random.randint(1, 5))
                    )
                    self.db.add(order)
                    self.db.flush()  # 获取order_id

                    # 保存订单项
                    for item in order_items:
                        item.order_id = order.order_id
                        self.db.add(item)

                    order_count += 1

                    # 购买行为
                    for item in order_items:
                        behavior = UserBehavior(
                            user_id=user.user_id,
                            product_id=item.product_id,
                            behavior_type="purchase",
                            category=item.category,
                            price=item.price,
                            quantity=item.quantity,
                            amount=item.subtotal,
                            behavior_time=order_time
                        )
                        self.db.add(behavior)
                        behavior_count += 1

            # 每100个用户提交一次
            if user.user_id % 100 == 0:
                self.db.commit()
                print(f"  已处理 {user.user_id} 个用户...")

        self.db.commit()
        print(f"订单生成完成! 共 {order_count} 个订单")
        print(f"行为数据生成完成! 共 {behavior_count} 条记录")

    def generate_campaigns(self) -> List[Campaign]:
        """生成营销活动数据"""
        print("正在生成营销活动数据...")
        campaigns = []

        campaign_templates = [
            ("新品首发特惠", "discount", "新品首发，全场8折起"),
            ("会员日狂欢", "coupon", "会员专享优惠券"),
            ("618大促", "flash_sale", "618限时秒杀"),
            ("双11预热", "coupon", "预付定金抵双倍"),
            ("周年庆典", "discount", "满200减50"),
            ("周末特惠", "coupon", "周末限时领券"),
            ("老客回馈", "gift", "老用户专享赠品"),
            ("新用户专享", "coupon", "新人首单立减")
        ]

        for i, (name, ctype, desc) in enumerate(campaign_templates):
            start_date = datetime.now() - timedelta(days=random.randint(1, 60))
            end_date = start_date + timedelta(days=random.randint(7, 30))

            campaign = Campaign(
                campaign_name=name,
                campaign_type=ctype,
                description=desc,
                target_segment="全部用户",
                discount_rule=desc,
                start_time=start_date,
                end_time=end_date,
                budget=random.uniform(10000, 100000),
                budget_used=random.uniform(5000, 80000),
                status="finished" if end_date < datetime.now() else "running",
                total_target_users=random.randint(1000, 10000),
                exposure_count=random.randint(5000, 50000),
                click_count=random.randint(500, 5000),
                conversion_count=random.randint(50, 500),
                revenue=random.uniform(10000, 100000)
            )
            campaigns.append(campaign)
            self.db.add(campaign)

        self.db.commit()
        print(f"营销活动生成完成! 共 {len(campaigns)} 个活动")
        return campaigns

    def generate_experiments(self) -> List[ExperimentResult]:
        """生成实验数据"""
        print("正在生成A/B测试数据...")

        experiments = [
            {
                "experiment_name": "优惠券面额策略测试",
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
                "confidence_level": 0.95,
                "is_significant": 1,
                "status": "finished",
                "conclusion": "B组20元满减券策略ROI显著高于A组",
                "recommendation": "建议全面推广20元满100可用券"
            },
            {
                "experiment_name": "推送时段优化测试",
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
                "confidence_level": 0.95,
                "is_significant": 1,
                "status": "finished",
                "conclusion": "晚上8点推送效果显著优于上午10点",
                "recommendation": "建议统一调整推送时间为晚上8点"
            },
            {
                "experiment_name": "首页推荐策略测试",
                "group_a_name": "爆款优先展示",
                "group_b_name": "个性化推荐",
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
                "confidence_level": 0.95,
                "is_significant": 1,
                "status": "finished",
                "conclusion": "个性化推荐策略显著提升转化率",
                "recommendation": "建议全量上线个性化推荐系统"
            }
        ]

        for exp_data in experiments:
            exp = ExperimentResult(**exp_data)
            self.db.add(exp)

        self.db.commit()
        print(f"A/B测试数据生成完成! 共 {len(experiments)} 个实验")
        return experiments

    def run(self):
        """运行数据生成"""
        print("=" * 50)
        print("开始生成模拟数据...")
        print("=" * 50)

        # 生成数据
        users = self.generate_users(1000)
        products = self.generate_products()
        self.generate_orders_and_behaviors(users, products)
        campaigns = self.generate_campaigns()
        experiments = self.generate_experiments()

        print("=" * 50)
        print("数据生成完成!")
        print("=" * 50)

        # 打印统计
        print(f"\n数据统计:")
        print(f"  - 用户数: {len(users)}")
        print(f"  - 商品数: {len(products)}")
        print(f"  - 营销活动: {len(campaigns)}")
        print(f"  - A/B测试: {len(experiments)}")

    def close(self):
        """关闭数据库连接"""
        self.db.close()


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="模拟数据生成工具")
    parser.add_argument("--drop", action="store_true", help="先删除现有数据")
    args = parser.parse_args()

    # 初始化数据库
    from app.database import init_database
    init_database()

    if args.drop:
        print("正在清空现有数据...")
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
        print("数据已清空!")

    # 生成数据
    seeder = DataSeeder()
    try:
        seeder.run()
    finally:
        seeder.close()


if __name__ == "__main__":
    main()
