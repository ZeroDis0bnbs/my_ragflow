from utils.file_ops import get_path_suffix
from .pdf import PdfProcessor
from .ppt import PptProcessor

class DocumentProcessorFactory:
    # 注册支持的文件类型和对应的处理器类
    _PROCESSORS = {
        'pdf': PdfProcessor,
        'ppt': PptProcessor,
        'pptx': PptProcessor,
    }

    @classmethod
    def get_processor(cls, file_path: str):
        suffix = get_path_suffix(file_path)
        
        processor_class = cls._PROCESSORS.get(suffix)
        
        if not processor_class:
            supported = list(cls._PROCESSORS.keys())
            raise ValueError(f"不支持的文件类型: .{suffix}。当前支持: {supported}")
            
        return processor_class()