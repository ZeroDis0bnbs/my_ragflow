import os
import subprocess
from utils.file_ops import get_filename, get_parent_dir
from .pdf import PdfProcessor

class PptProcessor(PdfProcessor):
    """
    PPT 处理器策略：
    1. 使用 LibreOffice 将 PPT 转为 PDF
    2. 复用 PdfProcessor 将 PDF 转为图片
    """
    
    def process(self, file_path: str) -> list:
        # 1. PPT -> PDF
        ppt_tmp_dir = get_parent_dir(file_path) / "tmp_ppt_convert"
        pdf_path = self._convert_ppt_to_pdf(file_path, ppt_tmp_dir)
        
        # 2. 复用父类(PdfProcessor)的逻辑处理生成的 PDF
        # 注意：这里我们传入生成的 pdf_path
        return super().process(pdf_path)

    def _convert_ppt_to_pdf(self, ppt_path, output_dir):
        ppt_path = str(ppt_path)
        output_dir = str(output_dir)
        
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        cmd = [
            "soffice", 
            "--headless",
            "--convert-to", "pdf",
            ppt_path,
            "--outdir", output_dir
        ]

        try:
            subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        except FileNotFoundError:
            raise EnvironmentError("未找到 'soffice' 命令。请确保安装了 LibreOffice。")
        except subprocess.CalledProcessError as e:
            raise RuntimeError(f"PPT转换PDF失败: {e.stderr.decode()}")

        filename = get_filename(ppt_path)
        expected_pdf_path = os.path.join(output_dir, f"{filename}.pdf")
        
        if not os.path.exists(expected_pdf_path):
            raise FileNotFoundError(f"转换后未找到PDF文件: {expected_pdf_path}")
            
        return expected_pdf_path