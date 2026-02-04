import yaml
from typing import Dict, Optional, Set

class ConfigManager:
    """负责从 models.yaml 加载和重载配置"""
    def __init__(self, config_path: str = "conf/models.yaml"):
        self.config_path = config_path
        self.default_model: str = ""
        self.model_configs: Dict[str, Dict] = {}

    def load_configs(self):
        """加载配置"""
        print(f"Loading configuration from {self.config_path}...")
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            self.default_model = data.get("default_model", "")
            self.model_configs = data.get("models", {})
            print(f"Successfully loaded {len(self.model_configs)} model configs.")
        except Exception as e:
            print(f"[ERROR] Failed to load config: {e}")

    def get_model_config(self, key: str) -> Optional[Dict]:
        return self.model_configs.get(key)
    
    def get_all_model_keys(self) -> Set[str]:
        return set(self.model_configs.keys())

    def get_available_models_for_frontend(self) -> Dict[str, str]:
        """返回 {key: display_name} 供前端渲染"""
        return {
            key: conf.get("display_name", key) 
            for key, conf in self.model_configs.items()
        }