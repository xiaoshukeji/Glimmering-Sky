"""
OCR 识别服务 — 基于 PaddleOCR-json 引擎
零 Python 依赖 · 内嵌 DLL/模型 · 开箱即用
"""
import os
import sys
import json
import time
import asyncio
import subprocess
import tempfile
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

# OCR 引擎路径
_ENGINE_DIR = Path(__file__).resolve().parent.parent.parent / "ocr_engine"
if getattr(sys, "frozen", False):
    _ENGINE_DIR = Path(sys._MEIPASS) / "ocr_engine"

# 查找 PaddleOCR-json 目录（支持版本号变化）
_ENGINE_EXE = None
_MODELS_DIR = None


def _find_engine():
    """自动发现引擎路径"""
    global _ENGINE_EXE, _MODELS_DIR
    if _ENGINE_EXE:
        return True

    candidates = sorted(_ENGINE_DIR.glob("PaddleOCR-json*/**/PaddleOCR-json.exe"), reverse=True)
    for exe in candidates:
        models = exe.parent / "models"
        if models.is_dir():
            _ENGINE_EXE = str(exe)
            _MODELS_DIR = str(models)
            logger.info(f"[OK] OCR引擎: {exe}")
            return True

    # 尝试直接路径
    for root in _ENGINE_DIR.rglob("PaddleOCR-json.exe"):
        models = root.parent / "models"
        if models.is_dir():
            _ENGINE_EXE = str(root)
            _MODELS_DIR = str(models)
            logger.info(f"[OK] OCR引擎: {root}")
            return True

    return False


def _run_ocr(image_path: str, lang: str = "ch", use_cls: bool = True) -> dict:
    """调用 PaddleOCR-json.exe 识别单张图片"""
    if not _find_engine():
        return {"success": False, "error": "OCR引擎未找到，请确保 ocr_engine/ 目录完整"}

    # 选择配置文件
    config_map = {
        "ch": "config_chinese.txt",
        "en": "config_en.txt",
        "chinese_cht": "config_chinese_cht.txt",
        "japan": "config_japan.txt",
        "korean": "config_korean.txt",
        "cyrillic": "config_cyrillic.txt",
    }
    config_file = config_map.get(lang, "config_chinese.txt")

    cmd = [
        _ENGINE_EXE,
        f"-image_path={image_path}",
        f"-config_path={_MODELS_DIR}/{config_file}",
        f"-cls={str(use_cls).lower()}",
        "-ensure_ascii=false",
        "-cpu_threads=2",
        "-enable_mkldnn=true",
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300,
            cwd=os.path.dirname(_ENGINE_EXE),
            encoding="utf-8",
            errors="replace",
        )

        # 从 stdout 提取 JSON（忽略 stderr 中的模型加载日志）
        stdout = (result.stdout or "").strip()
        if not stdout:
            return {"success": False, "error": f"OCR引擎无输出", "text": "", "lines": []}

        # 找到 JSON 行
        for line in stdout.split("\n"):
            line = line.strip()
            if line.startswith("{"):
                data = json.loads(line)
                if data.get("code") == 100:
                    items = data.get("data", [])
                    lines = []
                    boxes = []
                    for item in items:
                        text = item.get("text", "").strip()
                        if text:
                            lines.append(text)
                            boxes.append({
                                "box": item.get("box", []),
                                "text": text,
                                "confidence": round(item.get("score", 0), 4),
                            })
                    return {
                        "success": True,
                        "text": "\n".join(lines),
                        "lines": lines,
                        "boxes": boxes,
                    }
                else:
                    return {
                        "success": False,
                        "error": f"OCR返回错误码: {data.get('code')}",
                        "text": "", "lines": [],
                    }

        return {"success": False, "error": f"无法解析OCR输出", "text": "", "lines": []}

    except subprocess.TimeoutExpired:
        return {"success": False, "error": "OCR处理超时", "text": "", "lines": []}
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"JSON解析失败: {e}", "text": "", "lines": []}
    except Exception as e:
        logger.error(f"OCR调用异常: {e}")
        return {"success": False, "error": str(e), "text": "", "lines": []}


class OCRService:
    """OCR 识别服务"""

    @staticmethod
    async def recognize_image(file_path: str) -> dict:
        """识别单张图片"""
        from PIL import Image
        start_time = time.time()

        try:
            img = Image.open(file_path)
            result = _run_ocr(file_path)
            processing_time = round(time.time() - start_time, 2)

            table_md = ""
            if result.get("success") and result.get("lines"):
                table_md = "| 识别内容 |\n| --- |\n" + "\n".join(
                    [f"| {t} |" for t in result["lines"]]
                )

            return {
                **result,
                "table_md": table_md,
                "processing_time": processing_time,
                "image_size": {"width": img.width, "height": img.height},
            }
        except Exception as e:
            logger.error(f"图片OCR失败: {e}")
            return {
                "success": False, "text": "", "lines": [], "boxes": [],
                "table_md": "", "processing_time": round(time.time() - start_time, 2),
                "error": str(e),
            }

    @staticmethod
    async def recognize_pdf(file_path: str) -> dict:
        """识别 PDF (多页) — 需要 PyMuPDF"""
        start_time = time.time()
        all_pages = []
        full_text = []

        try:
            import fitz
        except ImportError:
            return {
                "success": False, "text": "", "pages": [],
                "page_count": 0, "processing_time": 0,
                "error": "PyMuPDF 未安装。PDF识别需要: pip install PyMuPDF",
            }

        try:
            pdf_doc = fitz.open(file_path)
            page_count = min(pdf_doc.page_count, 50)

            for page_num in range(page_count):
                page = pdf_doc[page_num]
                pix = page.get_pixmap(dpi=150)
                with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                    tmp_path = tmp.name
                    pix.save(tmp_path)

                try:
                    result = _run_ocr(tmp_path)
                    if result.get("success"):
                        all_pages.append({
                            "page": page_num + 1,
                            "text": result["text"],
                            "lines": result.get("lines", []),
                            "boxes": result.get("boxes", []),
                        })
                        full_text.append(f"--- 第 {page_num + 1} 页 ---\n{result['text']}")
                    else:
                        all_pages.append({
                            "page": page_num + 1,
                            "text": "",
                            "lines": [],
                            "boxes": [],
                            "error": result.get("error", "?"),
                        })
                finally:
                    os.unlink(tmp_path)

            pdf_doc.close()
            processing_time = round(time.time() - start_time, 2)
            return {
                "success": True,
                "text": "\n\n".join(full_text),
                "pages": all_pages,
                "page_count": page_count,
                "processing_time": processing_time,
            }
        except Exception as e:
            logger.error(f"PDF OCR失败: {e}")
            return {
                "success": False, "text": "", "pages": [],
                "page_count": 0, "processing_time": round(time.time() - start_time, 2),
                "error": str(e),
            }

    @staticmethod
    async def recognize_table(file_path: str) -> dict:
        """识别图片中的表格"""
        result = await OCRService.recognize_image(file_path)
        if not result.get("success"):
            return result

        boxes = result.get("boxes", [])
        if not boxes:
            return {**result, "table_md": "", "table_json": []}

        # 按 Y 坐标分组行
        rows = {}
        for box in boxes:
            y_center = sum(p[1] for p in box["box"]) / 4
            row_key = round(y_center / 30) * 30
            rows.setdefault(row_key, []).append(box)

        sorted_rows = sorted(rows.items())
        table_rows = []
        for _, row_boxes in sorted_rows:
            row_boxes.sort(key=lambda b: sum(p[0] for p in b["box"]) / 4)
            table_rows.append([b["text"] for b in row_boxes])

        table_md = ""
        if table_rows:
            max_cols = max(len(r) for r in table_rows)
            md_lines = []
            header = (table_rows[0][:] + [""] * max_cols)[:max_cols]
            md_lines.append("| " + " | ".join(header) + " |")
            md_lines.append("| " + " | ".join(["---"] * max_cols) + " |")
            for row in table_rows[1:]:
                r = (row[:] + [""] * max_cols)[:max_cols]
                md_lines.append("| " + " | ".join(r) + " |")
            table_md = "\n".join(md_lines)

        return {**result, "table_md": table_md, "table_json": table_rows}
