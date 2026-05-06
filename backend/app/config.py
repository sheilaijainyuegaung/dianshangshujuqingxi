from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    PROJECT_NAME: str = "电商用户画像与营销策略系统"
    VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"

    # 数据库配置
    DATABASE_URL: str = "sqlite:///./ecommerce.db"
    # PostgreSQL配置（可选）
    # DATABASE_URL: str = "postgresql://root:root@localhost:5432/ecommerce"

    # 算法配置
    DEFAULT_CLUSTER_NUM: int = 5
    LSTM_EPOCHS: int = 10
    LSTM_BATCH_SIZE: int = 32

    # 分词配置
    RFM_RECENCY_WEIGHT: float = 1.0
    RFM_FREQUENCY_WEIGHT: float = 1.0
    RFM_MONETARY_WEIGHT: float = 1.0
    RFM_SCENE_WEIGHT: float = 0.5
    RFM_INTERACTION_WEIGHT: float = 0.5

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
