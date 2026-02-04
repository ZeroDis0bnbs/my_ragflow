from openai import AsyncOpenAI
from typing import List, Dict

class VLLMClient:
    def __init__(
            self, 
            api_url: str, 
            model_name: str, 
            timeout: float = 60.0, 
            api_key: str = "sk-local-placeholder"
    ):
        self.client = AsyncOpenAI(
            base_url=api_url,
            api_key=api_key,
            timeout=timeout
        )
        self.model_name = model_name

    async def chat(
        self, 
        messages: List[Dict], 
        max_tokens: int = 5000, 
        temperature: float = 0
    ) -> str:
        resp = await self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            max_tokens=max_tokens,
            temperature=temperature,
        )

        return resp.choices[0].message.content.strip()