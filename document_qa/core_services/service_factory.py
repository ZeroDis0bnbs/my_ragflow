from core_services.abstractions import AbstractDocumentService
from core_services.config_manager import ConfigManager
from typing import Dict, Type
import asyncio

class ModelServiceFactory:
    """
    异步、并发安全的模型服务工厂。
    管理模型实例的生命周期。
    """
    def __init__(self, config_manager: ConfigManager):
        self.config_manager = config_manager
        self._instances: Dict[str, AbstractDocumentService] = {}
        self._class_mapping: Dict[str, Type[AbstractDocumentService]] = {}
        self._init_lock = asyncio.Lock()

    def register_model_class(self, class_key: str, model_class: Type[AbstractDocumentService]):
        """注册一个实现类，如 'vllm_api_service' -> VLLM_APIService"""
        self._class_mapping[class_key] = model_class
        print(f"Registered model class: '{class_key}'")

    async def get_service(self, service_key: str) -> AbstractDocumentService:
        """
        异步获取服务实例。
        如果实例不存在，将以并发安全的方式创建它。
        """
        # 如果实例已存在，直接返回
        if service_key in self._instances:
            return self._instances[service_key]

        # 如果实例不存在，获取锁
        async with self._init_lock:
            # 双重检查
            if service_key in self._instances:
                return self._instances[service_key]

            #开始创建
            print(f"--- [Factory] Initializing new service: {service_key} ---")
            
            model_conf_data = self.config_manager.get_model_config(service_key)
            if not model_conf_data:
                raise ValueError(f"Model key '{service_key}' not found in configuration.")

            class_key = model_conf_data.get("class_key")
            ServiceClass = self._class_mapping.get(class_key)
            if not ServiceClass:
                raise ValueError(f"No class registered for class_key: '{class_key}'")

            try:
                instance = ServiceClass()
                await instance.initialize(service_key, model_conf_data.get("config", {}))
                self._instances[service_key] = instance
                return instance
            except Exception as e:
                print(f"[ERROR] Failed to initialize {service_key}: {e}")
                raise

    def clear_instance(self, service_key: str):
        """从注册表中移除一个实例"""
        if service_key in self._instances:
            del self._instances[service_key]
            print(f"[Factory] Cleared instance: {service_key}")

    async def reload_all(self) -> Dict[str, str]:
        """
        1. 重新加载 YAML 文件。
        2. 找出被删除的模型，并从实例注册表中清除。
        3. 新模型将在下次被请求时自动加载
        """
        print("[Factory] Starting configuration reload...")
        old_keys = set(self._instances.keys())
        self.config_manager.load_configs()
        new_keys = self.config_manager.get_all_model_keys()
        
        removed_keys = old_keys - new_keys
        for key in removed_keys:
            self.clear_instance(key)
            
        return {
            "status": "Reloaded",
            "removed_models": list(removed_keys),
            "total_models_available": len(new_keys)
        }