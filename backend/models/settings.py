"""
系统配置模型 - 持久化 Key-Value 存储
用于保存 DeepSeek API Key 等用户可配置项
"""
from sqlalchemy import Column, String, Text, DateTime, func
from database import Base


class SystemSetting(Base):
    __tablename__ = "system_settings"

    key = Column(String(100), primary_key=True)
    value = Column(Text, nullable=True, default="")
    description = Column(String(255), nullable=True, default="")
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())

    def to_dict(self):
        return {
            "key": self.key,
            "value": self.value,
            "description": self.description,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
