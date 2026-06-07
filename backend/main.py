"""
琳琅天穹 AI-OCR 平台 -- 个人桌面版
树融创新科技集团
FastAPI + Uvicorn -- 无用户系统
"""
import os as _os
import sys
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse
from config import settings
from database import init_db, close_db, async_session_maker
from middleware.rate_limit import RateLimitMiddleware
from routers import ocr_router, ai_router, history_router, settings_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 60)
    logger.info(f"  {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"  {settings.APP_DESCRIPTION}")
    logger.info(f"  端口: {settings.PORT}")
    logger.info("=" * 60)

    await init_db()
    logger.info("[OK] 数据库初始化完成")

    # 从 DB 加载用户配置 (DeepSeek API Key 等)
    from models.settings import SystemSetting
    from sqlalchemy import select
    async with async_session_maker() as session:
        result = await session.execute(select(SystemSetting))
        db_settings = {s.key: s.value for s in result.scalars().all()}
        if db_settings.get("deepseek_api_url"):
            settings.DEEPSEEK_API_URL = db_settings["deepseek_api_url"]
        if db_settings.get("deepseek_api_key"):
            settings.DEEPSEEK_API_KEY = db_settings["deepseek_api_key"]
        if db_settings.get("deepseek_model"):
            settings.DEEPSEEK_MODEL = db_settings["deepseek_model"]
        if db_settings.get("deepseek_max_tokens"):
            settings.DEEPSEEK_MAX_TOKENS = int(db_settings["deepseek_max_tokens"])
        if db_settings.get("deepseek_temperature"):
            settings.DEEPSEEK_TEMPERATURE = float(db_settings["deepseek_temperature"])
        logger.info(f"[OK] 已加载 {len(db_settings)} 项用户配置")
        if settings.DEEPSEEK_API_KEY:
            logger.info("[OK] DeepSeek API Key 已配置")
        else:
            logger.info("[!] 未配置 DeepSeek API Key -- 可在设置页面填写")

    yield
    await close_db()
    logger.info("琳琅天穹已关闭，再见！")


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=settings.APP_DESCRIPTION,
    lifespan=lifespan,
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 桌面版宽松限流
rate_limiter = RateLimitMiddleware(max_requests=120, window_seconds=60)
app.middleware("http")(rate_limiter)

app.include_router(ocr_router)
app.include_router(ai_router)
app.include_router(history_router)
app.include_router(settings_router)


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": settings.APP_NAME}


@app.get("/api/stats")
async def get_stats():
    """平台统计"""
    from sqlalchemy import func, select
    from models.history import OCRHistory
    from datetime import datetime
    from database import async_session_maker
    async with async_session_maker() as session:
        total_ocr = await session.execute(select(func.count()).select_from(OCRHistory))
        total_ocr = total_ocr.scalar() or 0
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        today_ocr = await session.execute(
            select(func.count()).select_from(OCRHistory).where(OCRHistory.created_at >= today_start)
        )
        today_ocr = today_ocr.scalar() or 0
    return {"success": True, "stats": {"total_ocr": total_ocr, "today_ocr": today_ocr}}


# ====== 前端静态文件 ======
_static_dir = _os.environ.get("LINGLANG_STATIC_DIR", "static")
_HAS_FRONTEND = _os.path.isdir(_static_dir)

if _HAS_FRONTEND:
    _assets = _os.path.join(_static_dir, "assets")
    if _os.path.isdir(_assets):
        app.mount("/assets", StaticFiles(directory=_assets), name="assets")
    logger.info(f"[OK] 前端静态文件: {_static_dir}")


@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    if full_path.startswith("api/"):
        from fastapi.responses import JSONResponse
        return JSONResponse({"detail": "Not Found"}, status_code=404)
    index_file = _os.path.join(_static_dir, "index.html")
    if _HAS_FRONTEND and _os.path.isfile(index_file):
        return FileResponse(index_file)
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "description": settings.APP_DESCRIPTION,
        "docs": "/api/docs",
    }
