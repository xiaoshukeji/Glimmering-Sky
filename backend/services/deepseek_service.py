"""
DeepSeek AI 服务 - AI增强功能
支持：纠错、总结、表格提取、JSON结构化、问答
"""
import json
import logging
import httpx
from config import settings

logger = logging.getLogger(__name__)


def _get_api_config():
    """获取当前 API 配置"""
    return {
        "api_url": settings.DEEPSEEK_API_URL.rstrip("/"),
        "api_key": settings.DEEPSEEK_API_KEY,
        "model": settings.DEEPSEEK_MODEL,
        "max_tokens": settings.DEEPSEEK_MAX_TOKENS,
        "temperature": settings.DEEPSEEK_TEMPERATURE,
    }


def _build_messages(system_prompt: str, user_content: str) -> list:
    """构建消息格式"""
    return [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content},
    ]


async def _call_deepseek(messages: list, temperature: float = None, max_tokens: int = None) -> dict:
    """调用 DeepSeek API"""
    cfg = _get_api_config()
    if not cfg["api_key"]:
        return {"success": False, "error": "请先在系统设置中配置 DeepSeek API Key"}

    url = f"{cfg['api_url']}/chat/completions"
    headers = {
        "Authorization": f"Bearer {cfg['api_key']}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": cfg["model"],
        "messages": messages,
        "max_tokens": max_tokens or cfg["max_tokens"],
        "temperature": temperature if temperature is not None else cfg["temperature"],
    }

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            usage = data.get("usage", {})
            return {
                "success": True,
                "content": content,
                "usage": {
                    "prompt_tokens": usage.get("prompt_tokens", 0),
                    "completion_tokens": usage.get("completion_tokens", 0),
                    "total_tokens": usage.get("total_tokens", 0),
                },
            }
    except httpx.HTTPStatusError as e:
        logger.error(f"DeepSeek API HTTP错误: {e.response.status_code}")
        return {"success": False, "error": f"API错误 [{e.response.status_code}]"}
    except httpx.RequestError as e:
        logger.error(f"DeepSeek API请求错误: {e}")
        return {"success": False, "error": f"网络错误: {str(e)}"}
    except Exception as e:
        logger.error(f"DeepSeek API未知错误: {e}")
        return {"success": False, "error": f"未知错误: {str(e)}"}


class DeepSeekService:
    """DeepSeek AI 服务类"""

    @staticmethod
    async def correct_ocr(ocr_text: str) -> dict:
        """OCR 文本纠错"""
        system_prompt = (
            "你是一个专业的OCR文本纠错助手。请对以下OCR识别结果进行纠错："
            "1. 修正识别错误的字符和词语 "
            "2. 保持原文的格式和换行 "
            "3. 只输出纠错后的文本，不要添加任何解释 "
            "4. 如果原文正确，直接返回原文"
        )
        result = await _call_deepseek(_build_messages(system_prompt, ocr_text), temperature=0.3)
        return result

    @staticmethod
    async def summarize_text(ocr_text: str, max_length: int = 200) -> dict:
        """内容总结"""
        system_prompt = (
            f"你是一个专业的内容总结助手。请对以下文本进行总结："
            f"1. 总结控制在{max_length}字以内 "
            f"2. 保留关键信息和数据 "
            f"3. 使用清晰的要点格式 "
            f"4. 用中文输出总结"
        )
        result = await _call_deepseek(_build_messages(system_prompt, ocr_text), temperature=0.5)
        return result

    @staticmethod
    async def extract_table(ocr_text: str) -> dict:
        """从文本中提取表格"""
        system_prompt = (
            "你是一个表格提取专家。请从以下OCR文本中提取表格数据："
            "1. 识别表格结构（行和列）"
            "2. 输出Markdown格式的表格"
            "3. 同时输出JSON格式的二维数组"
            "4. 输出必须是严格的JSON格式："
            '{"markdown": "表格的markdown字符串", "json_table": [["列1","列2"],["数据1","数据2"]]}'
        )
        result = await _call_deepseek(_build_messages(system_prompt, ocr_text), temperature=0.3)
        if result.get("success"):
            try:
                content = result["content"]
                # 清理可能的markdown代码块标记
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                parsed = json.loads(content)
                result["parsed"] = parsed
            except (json.JSONDecodeError, IndexError):
                result["parsed"] = {"markdown": result.get("content", ""), "json_table": []}
        return result

    @staticmethod
    async def structure_to_json(ocr_text: str, schema_hint: str = "") -> dict:
        """将OCR文本结构化为JSON"""
        schema_desc = (
            f"请按照以下Schema输出JSON：{schema_hint}"
            if schema_hint
            else "请自动识别文本结构并输出合理的JSON"
        )
        system_prompt = (
            f"你是一个数据结构化专家。请将以下OCR文本转换为结构化JSON："
            f"1. {schema_desc} "
            f"2. 自动识别键值对、列表、嵌套结构 "
            f"3. 只输出JSON，不要添加解释 "
            f"4. 确保JSON格式正确可解析"
        )
        result = await _call_deepseek(_build_messages(system_prompt, ocr_text), temperature=0.3)
        if result.get("success"):
            try:
                content = result["content"]
                if "```json" in content:
                    content = content.split("```json")[1].split("```")[0].strip()
                elif "```" in content:
                    content = content.split("```")[1].split("```")[0].strip()
                parsed = json.loads(content)
                result["json_data"] = parsed
            except (json.JSONDecodeError, IndexError):
                result["json_data"] = None
        return result

    @staticmethod
    async def chat(ocr_text: str, question: str, conversation_history: list = None) -> dict:
        """基于OCR文本的AI问答"""
        messages = [
            {
                "role": "system",
                "content": (
                    "你是一个文档分析助手。请基于以下OCR识别出的文档内容回答用户问题。"
                    "如果文档中没有相关信息，请明确说明。回答要准确、简洁。"
                ),
            },
            {
                "role": "user",
                "content": f"文档内容：\n\n{ocr_text}\n\n---\n\n我的问题：{question}",
            },
        ]
        if conversation_history:
            messages = [messages[0]] + conversation_history + [messages[1]]
        result = await _call_deepseek(messages, temperature=0.7)
        return result

    @staticmethod
    async def test_connection() -> dict:
        """测试 API 连接"""
        cfg = _get_api_config()
        if not cfg["api_key"]:
            return {"success": False, "error": "未配置API Key"}
        messages = [{"role": "user", "content": '你好，请回复"连接成功"。'}]
        result = await _call_deepseek(messages, max_tokens=20)
        return result
