from app.routers.dashboard import router as dashboard_router
from app.routers.data_import import router as data_import_router
from app.routers.preprocessing import router as preprocessing_router
from app.routers.profile import router as profile_router
from app.routers.segment import router as segment_router
from app.routers.rfm import router as rfm_router
from app.routers.prediction import router as prediction_router
from app.routers.strategy import router as strategy_router
from app.routers.experiment import router as experiment_router
from app.routers.export import router as export_router
from app.routers.system import router as system_router

__all__ = [
    "dashboard_router",
    "data_import_router",
    "preprocessing_router",
    "profile_router",
    "segment_router",
    "rfm_router",
    "prediction_router",
    "strategy_router",
    "experiment_router",
    "export_router",
    "system_router",
]
