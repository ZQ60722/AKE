from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# 从 routers 文件夹导入你刚刚创建的 router
from routers import ai_chat
from routers.ai_evaluation import router as evaluation_router
from routers.terminology import load_all_terms_to_memory
from contextlib import asynccontextmanager
from routers.terminology import router as terminology_router
import jieba

# --- 使用 lifespan 管理应用启动 ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时执行
    print("应用正在启动...")
    load_all_terms_to_memory() # 初始化术语库数据库
    print("术语库数据库初始化完成")
    yield
    # 关闭时执行
    print("应用正在关闭...")

# 创建 FastAPI 应用实例
app = FastAPI(lifespan=lifespan)

# 全局中间件（比如 CORS）配置在这里
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 生产环境记得限制具体域名
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
# 这会把 ai_chat.py 中定义的所有 /chat/* 路径都包含进来
app.include_router(ai_chat.router)
app.include_router(evaluation_router)
app.include_router(terminology_router)
# 你可以在这里放一个根路径的欢迎信息
@app.get("/")
async def root():
    return {"message": "Backend is running! Access /docs for API documentation."}

# 启动命令也放在这里
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

