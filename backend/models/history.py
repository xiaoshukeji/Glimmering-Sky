"""
OCR 历史记录模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, func, Float
from database import Base


class OCRHistory(Base):
    __tablename__ = "ocr_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=False, index=True)
    username = Column(String(50), nullable=False)
    filename = Column(String(255), nullable=False)
    original_name = Column(String(255), nullable=False)
    file_type = Column(String(20), nullable=False)
    file_size = Column(Float, default=0)
    page_count = Column(Integer, default=1)
    result_type = Column(String(20), default="text")
    result_content = Column(Text, nullable=True, default="")
    result_table = Column(Text, nullable=True, default="")
    result_json = Column(Text, nullable=True, default="")
    processing_time = Column(Float, default=0)
    status = Column(String(20), default="success")
    error_message = Column(Text, nullable=True, default="")
    created_at = Column(DateTime, default=func.now())

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "username": self.username,
            "filename": self.filename,
            "original_name": self.original_name,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "page_count": self.page_count,
            "result_type": self.result_type,
            "result_content": self.result_content,
            "result_table": self.result_table,
            "result_json": self.result_json,
            "processing_time": self.processing_time,
            "status": self.status,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
