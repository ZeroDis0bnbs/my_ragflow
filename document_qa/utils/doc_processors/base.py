import base64
from abc import ABC, abstractmethod

class BaseDocProcessor(ABC):
    """文档处理器抽象基类"""
    
    @abstractmethod
    def process(self, file_path: str) -> list:
        """
        处理文件并返回符合格式的图片列表
        :param file_path: 本地文件路径
        :return: list of dict (包含 b64 数据)
        """
        pass

    def _image_iter(self, image_paths):
        """通用工具：将图片路径列表转换为 Base64 结构化数据"""
        result = []
        for idx, path in enumerate(image_paths):
            try:
                with open(path, "rb") as img_file:
                    b64_data = base64.b64encode(img_file.read()).decode('utf-8')
                    # mime_type = "image/" + str(path).split('.')[-1].lower()
                    result.append({
                        "index": idx,
                        "filename": str(path).split('/')[-1],
                        "b64": f"{b64_data}", # 根据需要决定是否加前缀
                        "status": "success"
                    })
            except Exception as e:
                result.append({
                    "index": idx,
                    "filename": str(path),
                    "error": str(e),
                    "status": "failed"
                })
        return result