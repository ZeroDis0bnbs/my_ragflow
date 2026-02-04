from abc import ABC, abstractmethod
from typing import Dict, Any, List

class AbstractDocumentService(ABC):
    @abstractmethod
    async def initialize(self, model_key: str, model_config: Dict[str, Any]):
        """异步初始化"""
        pass

    @abstractmethod
    async def ask_document(self, imgs_list: List[Dict], question: str) -> str:
        """异步问答"""
        pass

    # @abstractmethod
    # async def summarize_document(self, document_text: str) -> str:
    #     """异步总结"""
    #     pass