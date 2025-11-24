from fastapi import APIRouter, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
import jieba
import re
import os
from docx import Document
from typing import List, Dict, Optional
import logging

router = APIRouter(prefix="/terminology", tags=["术语库"])
logger = logging.getLogger(__name__)

# --- 全局变量 ---
# 修改：字典的值改为一个包含英文和分类的字典
TERMINOLOGY_DICT: Dict[str, Dict[str, str]] = {}
UPLOAD_DIR = 'uploads'

if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

# --- 核心函数：在启动时加载数据到内存 ---
def load_all_terms_to_memory():
    """
    从所有txt文件中加载术语到全局的 TERMINOLOGY_DICT 中。
    数据格式: { "中文术语": {"english": "英文术语", "category": "分类名"} }
    """
    global TERMINOLOGY_DICT
    file_categories = {
        'D:/untitled/nextone/backend/lan/材料学.txt': '材料学',
        'D:/untitled/nextone/backend/lan/农学.txt': '农学',
        'D:/untitled/nextone/backend/lan/生命科学.txt': '生命科学',
        'D:/untitled/nextone/backend/lan/社会学.txt': '社会学',
        'D:/untitled/nextone/backend/lan/心理学.txt': '心理学',
        'D:/untitled/nextone/backend/lan/教育学.txt': '教育学',
        'D:/untitled/nextone/backend/lan/环境科学.txt': '环境科学',
        'D:/untitled/nextone/backend/lan/金融.txt': '金融',
        'D:/untitled/nextone/backend/lan/旅游.txt': '旅游'
    }
    
    loaded_count = 0
    for file_path, category in file_categories.items():
        if not os.path.exists(file_path):
            logger.warning(f"术语文件未找到，跳过: {file_path}")
            continue
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    match = re.match(r'([^\s]+)\s+([^\s]+)', line)
                    if match:
                        chinese = match.group(1)
                        english = match.group(2).strip()
                        # 修改：同时存储英文和分类
                        TERMINOLOGY_DICT[chinese] = {
                            "english": english,
                            "category": category
                        }
                        loaded_count += 1
        except Exception as e:
            logger.error(f"加载文件 {file_path} 时出错: {e}")
            
    logger.info(f"术语库加载完成！共加载 {loaded_count} 条术语到内存。")

# --- Pydantic 模型 ---
# 修改：添加 category 字段，和你的 Flask 返回格式完全一致
class SearchResponse(BaseModel):
    chinese: str
    english: str
    category: str

class TranslateResponse(BaseModel):
    success: bool
    translations: List[Dict[str, str]]

# --- API 路由 ---

@router.get("/search", response_model=List[SearchResponse])
async def search_terms(term: str):
    """搜索术语（从内存字典中查找）"""
    if not term:
        raise HTTPException(status_code=400, detail="搜索词不能为空")
    
    results = []
    # 修改：遍历内存字典，并构造包含 category 的结果
    for chinese, value in TERMINOLOGY_DICT.items():
        english = value["english"]
        category = value["category"]
        if term in chinese or term in english:
            results.append({
                "chinese": chinese,
                "english": english,
                "category": category  # 把分类加回来
            })
    return results

@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """上传文件（此接口保持不变）"""
    if not file.filename.endswith(('.txt', '.docx')):
        raise HTTPException(status_code=400, detail="不支持的文件类型，仅支持 .txt 和 .docx")
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    try:
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        return {"success": True, "filePath": file_path}
    except Exception as e:
        logger.error(f"文件上传失败: {e}")
        raise HTTPException(status_code=500, detail="文件保存失败")

@router.post("/translate", response_model=TranslateResponse)
async def translate_file_endpoint(file_path: str = Form(...)):
    """翻译上传的文件（从内存字典中查找）"""
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")
    
    try:
        translations = set()
        if file_path.endswith('.docx'):
            doc = Document(file_path)
            full_text = [para.text for para in doc.paragraphs]
        elif file_path.endswith('.txt'):
            with open(file_path, 'r', encoding='utf-8') as f:
                full_text = f.readlines()
        else:
            raise HTTPException(status_code=400, detail="不支持的文件类型")

        for line in full_text:
            line = line.strip()
            if not line:
                continue
            words = jieba.lcut(line)
            for word in words:
                # 修改：从新的字典结构中获取英文
                if word in TERMINOLOGY_DICT:
                    translations.add((word, TERMINOLOGY_DICT[word]["english"]))
        
        translation_list = [{"chinese": t[0], "english": t[1]} for t in translations]
        return {"success": True, "translations": translation_list}
        
    except Exception as e:
        logger.error(f"翻译过程出错: {e}")
        raise HTTPException(status_code=500, detail=f"翻译失败: {str(e)}")
