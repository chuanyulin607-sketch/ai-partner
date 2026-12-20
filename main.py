from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import logging  # 日志记录
from app.routers import presets_router, chat_router, sessions_router
from app.db import init_db, close_db

#常见级别有：DEBUG、INFO、WARNING、ERROR、FATAL（日志级别依次升高）
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s -  %(levelname)s - 【 %(filename)s : %(lineno)d 】 - %(message)s"
)


@asynccontextmanager
async def start_and_stop(app: FastAPI):
    try:
        logging.info("初始化引擎、数据库连接池")
        await init_db()
        yield
    finally:
        logging.info("关闭数据库连接池")
        await close_db()

#1．创建FastAPI实例
app=FastAPI(title="AI智能伴侣", description="AI智能伴侣演示的案例", version="V1.0",
            lifespan=start_and_stop)

# 包含路由
app.include_router(presets_router)
app.include_router(chat_router)
app.include_router(sessions_router)

# 统一处理异常信息
@app.exception_handler(Exception)
def handle_exception(request: Request, exc: Exception):
    logging.error(f"处理异常, 请求路径: {request.url}, 异常信息: {exc}")
    return JSONResponse(status_code=500, content={"code": 500, "message": "服务器内部错误"})

if __name__ =='__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000) #access_log=False 禁用日志