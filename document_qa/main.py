from fastapi import FastAPI
from contextlib import asynccontextmanager

from core_services.config_manager import ConfigManager
from core_services.service_factory import ModelServiceFactory
from model_implementations.vllm.service import VLLM_APIService

from api.routes import document_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 初始化 ConfigManager
    config_manager = ConfigManager()
    config_manager.load_configs()

    # 初始化 Factory
    factory = ModelServiceFactory(config_manager)
    factory.register_model_class(
        VLLM_APIService.CLASS_KEY,
        VLLM_APIService
    )

    app.state.config_manager = config_manager
    app.state.factory = factory

    yield


app = FastAPI(lifespan=lifespan)

# app.include_router(models_router, prefix="/api/models", tags=["models"])
app.include_router(document_router, prefix="/api/document", tags=["document"])


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8026,
    )