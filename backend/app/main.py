"""
FastAPI 主入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.database import init_database
from app.routers import (
    dashboard_router,
    data_import_router,
    preprocessing_router,
    profile_router,
    segment_router,
    rfm_router,
    prediction_router,
    strategy_router,
    experiment_router,
    export_router,
    system_router
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期管理"""
    # 启动时初始化数据库
    init_database()
    print("数据库初始化完成")
    yield
    # 关闭时清理


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="电商用户画像与营销策略分析系统",
    lifespan=lifespan
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(dashboard_router, prefix=settings.API_PREFIX)
app.include_router(data_import_router, prefix=settings.API_PREFIX)
app.include_router(preprocessing_router, prefix=settings.API_PREFIX)
app.include_router(profile_router, prefix=settings.API_PREFIX)
app.include_router(segment_router, prefix=settings.API_PREFIX)
app.include_router(rfm_router, prefix=settings.API_PREFIX)
app.include_router(prediction_router, prefix=settings.API_PREFIX)
app.include_router(strategy_router, prefix=settings.API_PREFIX)
app.include_router(experiment_router, prefix=settings.API_PREFIX)
app.include_router(export_router, prefix=settings.API_PREFIX)
app.include_router(system_router, prefix=settings.API_PREFIX)


@app.get("/")
def root():
    """根路径"""
    return {
        "name": settings.PROJECT_NAME,
        "version": settings.VERSION,
        "status": "running"
    }


@app.get("/health")
def health_check():
    """健康检查"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
