"""
智能会议纪要助手 - 主程序
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from app.api.meeting import router as meeting_router
import uvicorn
import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# 创建应用 - 增加文件大小限制
app = FastAPI(
    title="智能会议纪要助手",
    description="上传会议录音，自动生成结构化会议纪要",
    version="1.0.0",
    # 增加请求体大小限制（50MB）
    max_request_size=50 * 1024 * 1024
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(meeting_router)

@app.get("/")
async def root():
    return {
        "message": "智能会议纪要助手 API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )