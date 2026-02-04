from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

class DocumentRequest(BaseModel):
    operation: str = Field(..., description="操作类型: qa, summarize")
    document_text: str = Field(..., description="文档内容")
    query: Optional[str] = Field(None, description="用户问题")
    model_preference: Optional[str] = Field(None, description="前端选择的模型Key")

class DocumentResponse(BaseModel):
    status: str = "success"
    data: str
    metadata: Dict[str, Any]

class Message(BaseModel):
    role: str
    content: str

class ParallelSampleItem(BaseModel):
    question: str
    start: int
    end: int
    content: str

class DocumentQARequest(BaseModel):
    model_name: str
    user_input: List[Message]
    retrieval_chunks: List[str]
    doc_url: str

class DocumentQAResponse(BaseModel):
    code: str
    extract_result: str