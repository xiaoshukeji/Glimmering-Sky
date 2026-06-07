"""
AI 增强路由 - DeepSeek AI 功能 (无需登录)
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
from services.deepseek_service import DeepSeekService

router = APIRouter(prefix="/api/ai", tags=["AI增强"])


class AITextRequest(BaseModel):
    text: str
    max_length: Optional[int] = 200
    schema_hint: Optional[str] = ""


class AIQuestionRequest(BaseModel):
    text: str
    question: str
    history: Optional[list] = None


@router.post("/correct")
async def correct_ocr(req: AITextRequest):
    """OCR 文本纠错"""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="请输入需要纠错的文本")
    result = await DeepSeekService.correct_ocr(req.text)
    return {"success": result.get("success", False), "data": result}


@router.post("/summary")
async def summarize_text(req: AITextRequest):
    """内容总结"""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="请输入需要总结的文本")
    result = await DeepSeekService.summarize_text(req.text, req.max_length)
    return {"success": result.get("success", False), "data": result}


@router.post("/table")
async def extract_table(req: AITextRequest):
    """AI 表格提取"""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="请输入文本内容")
    result = await DeepSeekService.extract_table(req.text)
    return {"success": result.get("success", False), "data": result}


@router.post("/json")
async def structure_json(req: AITextRequest):
    """AI JSON 结构化"""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="请输入文本内容")
    result = await DeepSeekService.structure_to_json(req.text, req.schema_hint)
    return {"success": result.get("success", False), "data": result}


@router.post("/chat")
async def ai_chat(req: AIQuestionRequest):
    """AI 问答"""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="请提供文档内容")
    if not req.question.strip():
        raise HTTPException(status_code=400, detail="请输入问题")
    result = await DeepSeekService.chat(req.text, req.question, req.history)
    return {"success": result.get("success", False), "data": result}


@router.post("/test-connection")
async def test_deepseek_connection():
    """测试 DeepSeek API 连接"""
    result = await DeepSeekService.test_connection()
    return {"success": result.get("success", False), "data": result}
