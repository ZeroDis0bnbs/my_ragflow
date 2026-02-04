import os
import uuid
from rapidocr_onnxruntime import RapidOCR
from langchain_core.documents import Document
import fitz  # pip install PyMuPDF
from pdf2image import convert_from_path
from urllib.parse import urlparse
from pathlib import PurePosixPath, Path
import requests
import subprocess
from requests import RequestException
import base64

def image_iter(image_paths):
    """图片处理生成器，自动执行base64编码"""
    result = []
    for idx, path in enumerate(image_paths):
        try:
            with open(path, "rb") as img_file:
                b64_data = base64.b64encode(img_file.read()).decode('utf-8')
                mime_type = "image/" + path.split('.')[-1].lower()
                result.append({
                    "index": idx,
                    "filename": path.split('/')[-1],
                    # "b64": f"data:{mime_type};base64,{b64_data}",
                    "b64": f"{b64_data}",
                    "status": "success"
                })
        except Exception as e:
            result.append({
                "index": idx,
                "filename": path,
                "error": str(e),
                "status": "failed"
            })
    return result

def get_url_suffix(url):
    path = urlparse(url).path
    suffix = PurePosixPath(path).suffix
    return suffix.lstrip('.')

def get_path_suffix(path):
    suffix = Path(path).suffix
    return suffix.lstrip('.')

def get_filename(path):
    return Path(path).stem

def get_folder_path(path):
    return Path(path).parent

def download_file(url):
    task_id = str(uuid.uuid4())
    suffix =  get_url_suffix(url) or "pdf"

    tmp_dir = "tmp"
    if not os.path.exists(tmp_dir):
        os.makedirs(tmp_dir)

    tmp_path = os.path.join(tmp_dir, f"{task_id}.{suffix}")

    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
    
        with open(tmp_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)
        return tmp_path
    
    except RequestException as e:
        print(f"下载失败 (网络原因): {e}")
        raise Exception(f"无法获取远程文件: {str(e)}")
        
    except IOError as e:
        print(f"下载失败 (磁盘原因): {e}")
        raise
        
    except Exception as e:
        print(f"下载失败 (未知错误): {e}")
        raise


def process_pdf_file(path):
    if get_path_suffix(path) != "pdf":
        raise ValueError(f"文件类型错误：期望一个 .pdf 文件，但获取的文件后缀为 '{get_path_suffix(path)}'。文件路径：{path}")

    tmp_imgs_dir = get_folder_path(path) / "tmp_imgs"
    images_list = convert_pdf_to_images(tmp_imgs_dir, path, get_filename(path), return_type="list")
    return image_iter(images_list)
    
def convert_ppt_to_pdf(ppt_path, output_dir):
    """
    调用系统 LibreOffice 将 PPT/PPTX 转换为 PDF。
    注意：运行环境必须安装 LibreOffice (如: apt-get install libreoffice)。
    """
    ppt_path = str(ppt_path)
    output_dir = str(output_dir)
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # LibreOffice 的命令行转换指令
    # --headless: 无界面模式
    # --convert-to pdf: 指定输出格式
    # --outdir: 指定输出目录
    cmd = [
        "soffice",  # Linux/Mac通常是 soffice，Windows可能是 "C:\\Program Files\\LibreOffice\\program\\soffice.exe"
        "--headless",
        "--convert-to",
        "pdf",
        ppt_path,
        "--outdir",
        output_dir
    ]

    try:
        # 执行命令
        result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError:
        raise EnvironmentError("未找到 'soffice' 命令。请确保系统已安装 LibreOffice 并配置了环境变量。")
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"PPT转换PDF失败: {e.stderr.decode()}")

    # 推断生成的PDF路径 (LibreOffice 会保持同名但改后缀)
    filename = get_filename(ppt_path)
    expected_pdf_path = os.path.join(output_dir, f"{filename}.pdf")
    
    if not os.path.exists(expected_pdf_path):
        raise FileNotFoundError(f"转换似乎成功但未找到输出文件: {expected_pdf_path}")
        
    return expected_pdf_path

def process_ppt_file(path):
    """
    处理 PPT/PPTX 文件流程：
    1. 验证后缀
    2. 调用 LibreOffice 转为 PDF
    3. 复用 PDF 转图片逻辑
    4. 生成 Base64 数据
    """
    suffix = get_path_suffix(path).lower()
    if suffix not in ["ppt", "pptx"]:
        raise ValueError(f"文件类型错误：期望 .ppt 或 .pptx 文件，但获取的文件后缀为 '{suffix}'。")

    # 1. 准备临时目录存放中间产物 PDF
    # 保持目录结构整洁，放在同级 tmp 文件夹下
    ppt_tmp_dir = get_folder_path(path) / "tmp_ppt_convert"
    
    try:
        # 2. PPT -> PDF
        pdf_path = convert_ppt_to_pdf(path, ppt_tmp_dir)
        
        # 3. PDF -> Images (复用你现有的 convert_pdf_to_images)
        # 注意：这里我们复用 tmp_imgs 目录逻辑
        tmp_imgs_dir = get_folder_path(path) / "tmp_imgs"
        filename = get_filename(path) # 使用 PPT 的文件名作为前缀
        
        images_list = convert_pdf_to_images(
            file_dir=tmp_imgs_dir, 
            pdf_path=pdf_path, 
            file_name=filename, 
            return_type="list"
        )
        
        # 4. 生成迭代器结果
        return image_iter(images_list)
        
    except Exception as e:
        print(f"处理 PPT 文件出错: {e}")
        raise e
    finally:
        # 可选：清理中间生成的 PDF 文件以节省空间
        if os.path.exists(ppt_tmp_dir):
            import shutil
            shutil.rmtree(ppt_tmp_dir)
        # pass



def delete_tmp_jpf_file(file_dir, file_name):
    os.system(f"rm -rf {file_dir}/tmp/{file_name}_page*")


def load_jpg_file(file_dir, file_name, num_pages):
    ocr = RapidOCR()
    documents = []
    for i in range(num_pages):
        print(f"Load ratio: {i}/{num_pages}")
        result, _ = ocr(f"{file_dir}/tmp/{file_name}_page_{i}.jpg")
        page_content = ""
        if result:
            ocr_result = [line[1] for line in result]
            page_content += "".join(ocr_result)
        document = Document(
            page_content=page_content,
            metadata={"source": f"{file_name}.pdf", "page": i},
        )
        documents.append(document)
    return documents


def convert_pdf_to_images(file_dir, pdf_path, file_name, return_type="int"):
    if not os.path.exists(f"{file_dir}/tmp"):
        os.makedirs(f"{file_dir}/tmp")

    pages = convert_from_path(pdf_path)
    _return_list = []
    for i, page in enumerate(pages):
        _image_name = f"{file_dir}/tmp/{file_name}_page_{i}.jpg"
        page.save(_image_name, "JPEG")
        _return_list.append(_image_name)
    if return_type == "int":
        return len(pages)
    elif return_type == "list":
        return _return_list
    else:
        raise ValueError(f"return_type {return_type} not supported")


def page_type(page):
    page_area = abs(page.rect)  # Total page area

    img_area = 0.0
    for block in page.get_text("RAWDICT")["blocks"]:
        if block["type"] == 1:  # Type=1 are images
            bbox = block["bbox"]
            img_area += (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])  # width*height
    img_perc = img_area / page_area

    text_area = 0.0
    for b in page.get_text_blocks():
        r = fitz.Rect(b[:4])  # Rectangle where block text appears
        text_area = text_area + abs(r)
    text_perc = text_area / page_area

    if text_perc < 0.01:
        _page_type = "Scanned"
    elif img_perc > .8:
        _page_type = "Digitally"
    else:
        _page_type = "Searchable"
    return _page_type


def check_pdf_type(file_name):
    _type_list = []
    doc = fitz.open(file_name)
    index = min(len(doc), 10)
    for _page in doc[:index]:
        _type_list.append(page_type(_page))
    return max(_type_list)

if __name__ == "__main__":
    # path = download_file("https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf")
    # process_pdf_file(path)

    # tmp_imgs_dir = get_folder_path("utils/pdfs/DocRouter--Prompt-guided-vision-transformer-and-Mixture-of-E_2025_Informatio.pdf") / "tmp_imgs"
    process_ppt_file("tmp/test.pptx")



    print()