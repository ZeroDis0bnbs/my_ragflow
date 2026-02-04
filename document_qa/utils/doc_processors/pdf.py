import os
from pdf2image import convert_from_path
from utils.file_ops import get_filename, get_parent_dir
from .base import BaseDocProcessor

class PdfProcessor(BaseDocProcessor):
    def process(self, file_path: str) -> list:
        tmp_imgs_dir = get_parent_dir(file_path) / "tmp_imgs"
        filename = get_filename(file_path)
        
        # 将 PDF 转为图片路径列表
        image_paths = self._convert_pdf_to_images(tmp_imgs_dir, file_path, filename)
        
        # 调用基类方法生成最终数据
        return self._image_iter(image_paths)

    def _convert_pdf_to_images(self, file_dir, pdf_path, file_name):
        if not os.path.exists(f"{file_dir}/tmp"):
            os.makedirs(f"{file_dir}/tmp")

        pages = convert_from_path(pdf_path, dpi=100)
        image_paths = []
        
        for i, page in enumerate(pages):
            _image_name = f"{file_dir}/tmp/{file_name}_page_{i}.jpg"
            page.save(_image_name, "JPEG")
            image_paths.append(_image_name)
            
        return image_paths