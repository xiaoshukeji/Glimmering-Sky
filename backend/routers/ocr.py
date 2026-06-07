"""
OCR 路由 - 图片/PDF 识别 (无需登录)
"""
import os
import uuid
import aiofiles
from pathlib import Path
from fastapi import APIRouter, HTTPException, UploadFile, File, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from database import get_db
from services.ocr_service import OCRService
from models.history import OCRHistory
from config import settings, UPLOAD_DIR

router = APIRouter(prefix="/api/ocr", tags=["OCR识别"])


def validate_upload(file: UploadFile) -> str:
    if not file.filename:
        raise HTTPException(status_code=400, detail="未选择文件")
    ext = Path(file.filename).suffix.lower()
    if ext not in settings.ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail=f"不支持的文件类型: {ext}")
    if ext in [".jpg", ".jpeg", ".png", ".webp"]:
        return "image"
    elif ext == ".pdf":
        return "pdf"
    raise HTTPException(status_code=400, detail="不支持的文件类型")


async def save_upload(file: UploadFile) -> tuple:
    ext = Path(file.filename).suffix.lower()
    unique_name = f"{uuid.uuid4().hex}{ext}"
    save_path = UPLOAD_DIR / unique_name
    file_size = 0
    async with aiofiles.open(save_path, "wb") as f:
        while chunk := await file.read(1024 * 1024):
            file_size += len(chunk)
            if file_size > settings.MAX_UPLOAD_SIZE:
                await f.close()
                os.unlink(save_path)
                raise HTTPException(status_code=400, detail="文件大小超过20MB限制")
            await f.write(chunk)
    return save_path, file_size, unique_name


async def save_history(db: AsyncSession, filename: str, original_name: str,
                       file_type: str, file_size: float, page_count: int, result: dict):
    history = OCRHistory(
        user_id=0, username="local",
        filename=filename, original_name=original_name,
        file_type=file_type, file_size=round(file_size / 1024, 2),
        page_count=page_count, result_type="text",
        result_content=result.get("text", ""),
        result_table=result.get("table_md", ""),
        result_json=str(result.get("boxes", [])),
        processing_time=result.get("processing_time", 0),
        status="success" if result.get("success") else "failed",
        error_message=result.get("error", ""),
    )
    db.add(history)
    await db.commit()


@router.post("/image")
async def ocr_image(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    """上传图片进行OCR识别"""
    file_type = validate_upload(file)
    if file_type != "image":
        raise HTTPException(status_code=400, detail="请上传图片文件")
    save_path, file_size, unique_name = await save_upload(file)
    try:
        result = await OCRService.recognize_image(str(save_path))
        await save_history(db, unique_name, file.filename, "image", file_size, 1, result)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR识别失败: {str(e)}")


@router.post("/pdf")
async def ocr_pdf(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    """上传PDF进行OCR识别"""
    file_type = validate_upload(file)
    if file_type != "pdf":
        raise HTTPException(status_code=400, detail="请上传PDF文件")
    save_path, file_size, unique_name = await save_upload(file)
    try:
        result = await OCRService.recognize_pdf(str(save_path))
        await save_history(db, unique_name, file.filename, "pdf", file_size,
                          result.get("page_count", 0), result)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF识别失败: {str(e)}")


@router.post("/table")
async def ocr_table(file: UploadFile = File(...), db: AsyncSession = Depends(get_db)):
    """识别图片中的表格"""
    file_type = validate_upload(file)
    if file_type != "image":
        raise HTTPException(status_code=400, detail="请上传图片文件")
    save_path, file_size, unique_name = await save_upload(file)
    try:
        result = await OCRService.recognize_table(str(save_path))
        await save_history(db, unique_name, file.filename, "image", file_size, 1, result)
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"表格识别失败: {str(e)}")
