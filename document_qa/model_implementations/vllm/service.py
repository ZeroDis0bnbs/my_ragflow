from core_services.abstractions import AbstractDocumentService
from model_implementations.vllm.client import VLLMClient
from model_implementations.vllm.strategies import ImageQAService

class VLLM_APIService(AbstractDocumentService):
    CLASS_KEY :str = "vllm_api_service"

    async def initialize(self, model_key, model_config):
        self.api_url = model_config.get("api_url")
        self.model_name_on_vllm = model_config.get("model_name_on_vllm")

        self.client = VLLMClient(
            self.api_url,
            self.model_name_on_vllm
        )
        self.image_qa = ImageQAService(self.client)

    async def ask_document(self, imgs_list, question):
        return await self.image_qa.ask(imgs_list, question)
    
    