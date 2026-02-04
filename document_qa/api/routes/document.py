from fastapi import APIRouter, Request, HTTPException

from api.schemas import DocumentQARequest, DocumentQAResponse
from utils.file_ops import download_file
from utils.doc_processors.factory import DocumentProcessorFactory

router = APIRouter()


# @router.post("/qa", response_model=DocumentQAResponse)
# async def document_qa(request_body: DocumentQARequest, request: Request):
#     if not request_body.user_input:
#         raise HTTPException(status_code=400, detail="No user input provided.")

#     factory = request.app.state.factory

#     try:
#         service = await factory.get_service(request_body.model_name)
#     except Exception as e:
#         raise HTTPException(
#             status_code=500,
#             detail=f"Failed to get service for '{request_body.model_name}': {e}",
#         )

#     try:
#         path = download_file(request_body.doc_url)
#         imgs_list = process_pdf_file(path)

#         answer = await service.ask_document(
#             imgs_list,
#             request_body.user_input[-1].content,
#         )
#     except Exception as e:
#         raise HTTPException(status_code=500, detail=f"文档处理失败: {e}")

#     return DocumentQAResponse(
#         code="0",
#         extract_result=answer,
#     )

@router.post("/qa", response_model=DocumentQAResponse)
async def document_qa(request_body: DocumentQARequest, request: Request):
    if not request_body.user_input:
        raise HTTPException(status_code=400, detail="No user input provided.")

    factory = request.app.state.factory # 这是你的 LLM Service 工厂

    try:
        service = await factory.get_service(request_body.model_name)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get service for '{request_body.model_name}': {e}",
        )

    try:
        # A. 下载文件
        file_path = download_file(request_body.doc_url)
        
        # B. 获取对应的处理器 
        doc_processor = DocumentProcessorFactory.get_processor(file_path)
        
        # C. 执行处理
        imgs_list = doc_processor.process(file_path)

        # D. 提问
        answer = await service.ask_document(
            imgs_list,
            request_body.user_input[-1].content,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"文档处理失败: {str(e)}")

    return DocumentQAResponse(
        code="0",
        extract_result=answer,
    )