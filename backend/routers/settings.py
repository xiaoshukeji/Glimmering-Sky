"""
系统设置路由 — DeepSeek API 配置 (无需登录)
"""
from datetime import datetime
from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from database import get_db
from models.settings import SystemSetting

router = APIRouter(prefix="/api/settings", tags=["系统设置"])


class UpdateSettingRequest(BaseModel):
    key: str
    value: str


class UpdateSettingsBatchRequest(BaseModel):
    settings: dict


DEFAULT_SETTINGS = {
    "deepseek_api_url": "https://api.deepseek.com/v1",
    "deepseek_api_key": "",
    "deepseek_model": "deepseek-chat",
    "deepseek_max_tokens": "4096",
    "deepseek_temperature": "0.7",
    "ocr_lang": "ch",
    "ocr_use_angle_cls": "true",
    "ocr_cpu_threads": "2",
}


async def get_setting(db: AsyncSession, key: str) -> str | None:
    result = await db.execute(select(SystemSetting).where(SystemSetting.key == key))
    setting = result.scalar_one_or_none()
    return setting.value if setting else None


async def set_setting(db: AsyncSession, key: str, value: str, description: str = ""):
    result = await db.execute(select(SystemSetting).where(SystemSetting.key == key))
    setting = result.scalar_one_or_none()
    if setting:
        setting.value = value
        setting.updated_at = datetime.utcnow()
        if description:
            setting.description = description
    else:
        setting = SystemSetting(key=key, value=value, description=description)
        db.add(setting)
    await db.commit()
    return setting


@router.get("/deepseek")
async def get_deepseek_config():
    from config import settings as app_settings
    return {
        "success": True,
        "config": {
            "api_url": app_settings.DEEPSEEK_API_URL,
            "api_key": app_settings.DEEPSEEK_API_KEY[:8] + "***" if app_settings.DEEPSEEK_API_KEY else "",
            "model": app_settings.DEEPSEEK_MODEL,
            "max_tokens": app_settings.DEEPSEEK_MAX_TOKENS,
            "temperature": app_settings.DEEPSEEK_TEMPERATURE,
            "is_configured": bool(app_settings.DEEPSEEK_API_KEY),
        },
    }


@router.get("/all")
async def get_all_settings(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(SystemSetting))
    items = {s.key: s.value for s in result.scalars().all()}
    merged = {**DEFAULT_SETTINGS, **items}
    return {"success": True, "settings": merged}


@router.put("/update")
async def update_setting(req: UpdateSettingRequest, db: AsyncSession = Depends(get_db)):
    from config import settings as app_settings
    setting = await set_setting(db, req.key, req.value)
    if req.key == "deepseek_api_url" and req.value:
        app_settings.DEEPSEEK_API_URL = req.value
    elif req.key == "deepseek_api_key" and req.value:
        app_settings.DEEPSEEK_API_KEY = req.value
    elif req.key == "deepseek_model" and req.value:
        app_settings.DEEPSEEK_MODEL = req.value
    elif req.key == "deepseek_max_tokens" and req.value:
        app_settings.DEEPSEEK_MAX_TOKENS = int(req.value)
    elif req.key == "deepseek_temperature" and req.value:
        app_settings.DEEPSEEK_TEMPERATURE = float(req.value)
    return {"success": True, "setting": setting.to_dict()}


@router.put("/batch")
async def update_settings_batch(req: UpdateSettingsBatchRequest, db: AsyncSession = Depends(get_db)):
    from config import settings as app_settings
    for key, value in req.settings.items():
        await set_setting(db, key, str(value))
        if key == "deepseek_api_url":
            app_settings.DEEPSEEK_API_URL = value
        elif key == "deepseek_api_key":
            app_settings.DEEPSEEK_API_KEY = value
        elif key == "deepseek_model":
            app_settings.DEEPSEEK_MODEL = value
        elif key == "deepseek_max_tokens":
            app_settings.DEEPSEEK_MAX_TOKENS = int(value)
        elif key == "deepseek_temperature":
            app_settings.DEEPSEEK_TEMPERATURE = float(value)
    return {"success": True, "message": "设置已保存并生效"}
