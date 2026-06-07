"""
历史记录路由 (无需登录)
"""
import csv
import io
from fastapi import APIRouter, HTTPException, Query, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from database import get_db
from models.history import OCRHistory

router = APIRouter(prefix="/api/history", tags=["历史记录"])


@router.get("")
async def get_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    keyword: str = Query("", max_length=100),
    file_type: str = Query("", pattern="^(|image|pdf)$"),
    db: AsyncSession = Depends(get_db),
):
    query = select(OCRHistory)
    if keyword:
        query = query.where(OCRHistory.original_name.contains(keyword))
    if file_type:
        query = query.where(OCRHistory.file_type == file_type)
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    query = query.order_by(desc(OCRHistory.created_at))
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    records = [r.to_dict() for r in result.scalars().all()]
    return {
        "success": True, "data": records,
        "pagination": {"page": page, "page_size": page_size, "total": total,
                       "total_pages": (total + page_size - 1) // page_size},
    }


@router.get("/{record_id}")
async def get_history_detail(record_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(OCRHistory).where(OCRHistory.id == record_id))
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    return {"success": True, "data": record.to_dict()}


@router.delete("/{record_id}")
async def delete_history(record_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(OCRHistory).where(OCRHistory.id == record_id))
    record = result.scalar_one_or_none()
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    await db.delete(record)
    await db.commit()
    return {"success": True, "message": "记录已删除"}


@router.post("/batch-delete")
async def batch_delete_history(record_ids: list[int], db: AsyncSession = Depends(get_db)):
    deleted = 0
    for rid in record_ids:
        result = await db.execute(select(OCRHistory).where(OCRHistory.id == rid))
        record = result.scalar_one_or_none()
        if record:
            await db.delete(record)
            deleted += 1
    await db.commit()
    return {"success": True, "message": f"已删除 {deleted} 条记录"}


@router.get("/export/csv")
async def export_history_csv(db: AsyncSession = Depends(get_db)):
    query = select(OCRHistory).order_by(desc(OCRHistory.created_at))
    result = await db.execute(query)
    records = result.scalars().all()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["ID", "文件名", "类型", "页数", "处理时间(秒)", "状态", "创建时间"])
    for r in records:
        writer.writerow([r.id, r.original_name, r.file_type, r.page_count,
                         r.processing_time, r.status,
                         r.created_at.isoformat() if r.created_at else ""])
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]), media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=ocr_history.csv"},
    )
