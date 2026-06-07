"""
琳琅天穹 AI-OCR 平台 - 配置文件
树融创新科技集团 · 个人桌面版
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent

_upload_dir = os.environ.get("LINGLANG_UPLOADS_DIR", "")
if _upload_dir:
    UPLOAD_DIR = Path(_upload_dir)
else:
    UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


class Settings(BaseSettings):
    """应用配置 — 无用户系统，无需 JWT/密钥"""

    APP_NAME: str = "琳琅天穹 AI-OCR"
    APP_VERSION: str = "2.0.0"
    APP_DESCRIPTION: str = "树融创新科技集团 — 桌面智能文档识别平台"
    DEBUG: bool = False

    HOST: str = "127.0.0.1"
    PORT: int = 6995
    WORKERS: int = 1

    # 数据库
    DATABASE_URL: str = f"sqlite+aiosqlite:///{BASE_DIR}/linglang_sky.db"

    # 文件上传
    MAX_UPLOAD_SIZE: int = 20 * 1024 * 1024
    ALLOWED_IMAGE_TYPES: list = ["image/jpeg", "image/jpg", "image/png", "image/webp"]
    ALLOWED_EXTENSIONS: list = [".jpg", ".jpeg", ".png", ".webp", ".pdf"]

    # OCR
    OCR_LANG: str = "ch"
    OCR_USE_GPU: bool = False
    OCR_USE_ANGLE_CLS: bool = True

    # DeepSeek API（用户在设置页面自定义）
    DEEPSEEK_API_URL: str = "https://api.deepseek.com/v1"
    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_MODEL: str = "deepseek-chat"
    DEEPSEEK_MAX_TOKENS: int = 4096
    DEEPSEEK_TEMPERATURE: float = 0.7

    # 限流
    RATE_LIMIT: str = "120/minute"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
        extra = "ignore"  # 忽略 .env 中的旧配置项


settings = Settings()
