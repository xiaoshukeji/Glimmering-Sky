#!/usr/bin/env python3
"""
琳琅天穹 AI-OCR 桌面启动器
双击此文件或 linglang-sky.exe 启动
"""
import os
import sys
import time
import threading
import webbrowser
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("launcher")

BANNER = r"""
  _      _             _                                _
 | |    (_)           | |                              | |
 | |     _ _ __   __ _| |     __ _ _ __   __ _ ______ _| | __
 | |    | | '_ \ / _` | |    / _` | '_ \ / _` |_  / _` | |/ /
 | |____| | | | | (_| | |___| (_| | | | | (_| |/ / (_| |   <
 |______|_|_| |_|\__, |______\__,_|_| |_|\__,_/___\__,_|_|\_\
                  __/ |
                 |___/
  _____ _
 / ____| |
| (___ | | ___   _
 \___ \| |/ / | | |
 ____) |   <| |_| |
|_____/|_|\_\\__, |
              __/ |
             |___/

"""

TITLE = r"""
+--------------------------------------------------------------+
|        LingLang Sky OCR v2.1  --  琳琅天穹 AI-OCR            |
|                                                              |
|              树融创新科技集团 (C) 2024                        |
|          智能文档识别平台 · 个人开源桌面版                    |
+--------------------------------------------------------------+
"""

def _safe_print(text):
    """安全打印 — 避免 Windows GBK 编码错误"""
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode("ascii", errors="replace").decode("ascii"))

def get_data_dir():
    data_dir = Path.home() / ".linglang-sky"
    data_dir.mkdir(parents=True, exist_ok=True)
    return data_dir

def get_static_dir():
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "static"
    return Path(__file__).resolve().parent.parent / "backend" / "static"

def get_uploads_dir():
    uploads = get_data_dir() / "uploads"
    uploads.mkdir(parents=True, exist_ok=True)
    return uploads

def open_browser(port, delay=2.0):
    time.sleep(delay)
    url = f"http://127.0.0.1:{port}"
    logger.info(f"打开浏览器: {url}")
    webbrowser.open(url)

def main():
    port = int(os.environ.get("LINGLANG_PORT", "6995"))
    host = os.environ.get("LINGLANG_HOST", "127.0.0.1")

    # 打印艺术字
    _safe_print(BANNER)
    _safe_print(TITLE)

    data_dir = str(get_data_dir())
    db_path = str(get_data_dir() / "linglang_sky.db")
    static_dir = str(get_static_dir())
    uploads_dir = str(get_uploads_dir())

    os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{db_path}"
    os.environ["LINGLANG_DATA_DIR"] = data_dir
    os.environ["LINGLANG_STATIC_DIR"] = static_dir
    os.environ["LINGLANG_UPLOADS_DIR"] = uploads_dir
    os.environ["OMP_NUM_THREADS"] = "2"
    os.environ["MKL_NUM_THREADS"] = "2"

    logger.info(f"数据目录: {data_dir}")
    logger.info(f"数据库:   {db_path}")
    logger.info(f"静态文件: {static_dir}")

    threading.Thread(target=open_browser, args=(port,), daemon=True).start()

    try:
        import uvicorn
        logger.info(f"启动服务器: http://{host}:{port}")
        logger.info("按 Ctrl+C 停止服务")
        print()

        backend_pkg = str(Path(sys._MEIPASS)) if getattr(sys, "frozen", False) else \
                     str(Path(__file__).resolve().parent.parent / "backend")
        if backend_pkg not in sys.path:
            sys.path.insert(0, backend_pkg)

        import main as main_module
        app_instance = main_module.app

        uvicorn.run(
            app_instance,
            host=host,
            port=port,
            log_level="info",
            timeout_keep_alive=30,
        )
    except KeyboardInterrupt:
        logger.info("服务已停止")
    except Exception as e:
        logger.error(f"启动失败: {e}")
        print("\n按任意键退出...")
        input()
        sys.exit(1)

if __name__ == "__main__":
    main()
