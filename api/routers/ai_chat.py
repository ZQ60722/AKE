from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import requests
import logging

# 1. 实例化 APIRouter，并设置前缀和标签
#    prefix="/chat" 意味着这个路由下的所有接口路径都会以 /chat 开头
#    tags=["AI聊天"] 是为了在自动生成的文档中分组，更清晰
router = APIRouter(prefix="/chat", tags=["AI聊天"])

# 配置日志（这个可以保留在这里，或者统一放到主文件里）
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 2. 请求模型和API调用逻辑保持不变
class ChatRequest(BaseModel):
    message: str
    deep_thinking: bool = False
    max_tokens: int = 150

# 3. 把 @app.post 改成 @router.post
#    因为路径前缀已经在 router 中设置了，所以这里路径直接用 "/"
@router.post("/")
async def chat(request: ChatRequest):
    user_input = request.message
    
    api_url = "https://api.siliconflow.cn/v1/chat/completions"
    headers = {
        "Authorization": "Bearer sk-ncflzirrrbyxcteyirnktrsfjvtlijnfwjjvfaeddzuvhtsv",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "THUDM/GLM-4.1V-9B-Thinking",
        "messages": [{"role": "user", "content": user_input}],
        "max_tokens": request.max_tokens
    }
    
    try:
        logger.info(f"发送请求到AI API: {user_input}")
        response = requests.post(api_url, json=payload, headers=headers)
        logger.info(f"AI API响应状态码: {response.status_code}")
        logger.info(f"AI API响应内容: {response.text}")
        
        response.raise_for_status()
        ai_response = response.json()
        
        if "choices" in ai_response and len(ai_response["choices"]) > 0:
            ai_message = ai_response["choices"][0]["message"]["content"]
        else:
            raise HTTPException(status_code=500, detail="AI响应格式不正确")
            
    except requests.RequestException as e:
        logger.error(f"请求AI API失败: {str(e)}")
        raise HTTPException(status_code=500, detail=f"请求AI API失败: {str(e)}")
    except Exception as e:
        logger.error(f"处理AI响应时出错: {str(e)}")
        raise HTTPException(status_code=500, detail=f"处理AI响应时出错: {str(e)}")
    
    return {"response": ai_message}
