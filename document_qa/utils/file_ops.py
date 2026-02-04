import os
import uuid
import requests
from urllib.parse import urlparse
from pathlib import PurePosixPath, Path
from requests import RequestException

def get_url_suffix(url):
    path = urlparse(url).path
    suffix = PurePosixPath(path).suffix
    return suffix.lstrip('.')

def get_path_suffix(path):
    suffix = Path(path).suffix
    return suffix.lstrip('.').lower()

def get_filename(path):
    return Path(path).stem

def get_parent_dir(path):
    return Path(path).parent

def download_file(url, tmp_dir="tmp"):
    """下载文件到指定临时目录"""
    task_id = str(uuid.uuid4())
    suffix = get_url_suffix(url) or "pdf"
    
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
        print(f"下载失败: {e}")
        raise Exception(f"无法获取远程文件: {str(e)}")