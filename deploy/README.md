# ✨ 琳琅天穹 AI-OCR 平台

### LingLang Sky OCR — 树融创新科技集团

基于 PaddleOCR + DeepSeek AI 的智能文档识别平台，支持图片/PDF OCR 识别、表格提取、AI 纠错、内容总结、JSON 结构化和 AI 问答。

---

## 🏗️ 技术架构

| 层级 | 技术 | 说明 |
|------|------|------|
| **后端** | Python 3.11 + FastAPI + Uvicorn | 高性能异步 Web 框架 |
| **前端** | Vue 3 + Element Plus | 深色模式 · 玻璃拟态 · 响应式 |
| **数据库** | SQLite (aiosqlite) | 轻量级，低配置友好 |
| **OCR 引擎** | PaddleOCR 2.7 | CPU 模式，MKLDNN 加速 |
| **AI 增强** | DeepSeek API (V4 Pro) | 纠错/总结/表格/JSON/问答 |
| **反向代理** | Nginx | GZip 压缩 · 限流 · 安全头 |
| **进程管理** | systemd | 开机自启 · 自动重启 · 内存限制 |

## 📋 系统要求

| 项目 | 最低配置 | 推荐配置 |
|------|----------|----------|
| CPU | 2 核 | 4 核 |
| 内存 | 1 GB | 2 GB |
| 磁盘 | 20 GB SSD | 40 GB SSD |
| 带宽 | 3 Mbps | 10 Mbps |
| 系统 | Ubuntu 22.04 | Ubuntu 22.04 |

## 🚀 快速部署（一键安装）

```bash
# 1. 上传项目到服务器
scp -r deploy/ backend/ frontend/ root@YOUR_SERVER:/tmp/linglang-sky/

# 2. 执行安装脚本
ssh root@YOUR_SERVER
cd /tmp/linglang-sky
sudo bash deploy/install.sh

# 3. 等待安装完成，访问
# http://YOUR_SERVER_IP:6995
```

## 📁 项目结构

```
linglang-sky/
├── backend/                    # 后端服务
│   ├── main.py                 # FastAPI 入口
│   ├── config.py               # 配置管理
│   ├── database.py             # 数据库配置
│   ├── requirements.txt        # Python 依赖
│   ├── models/                 # 数据模型
│   │   ├── __init__.py
│   │   ├── user.py             # 用户模型
│   │   └── history.py          # 历史记录模型
│   ├── services/               # 业务服务
│   │   ├── __init__.py
│   │   ├── auth_service.py     # 认证服务 (JWT)
│   │   ├── ocr_service.py      # OCR 服务 (PaddleOCR)
│   │   └── deepseek_service.py # AI 服务 (DeepSeek)
│   ├── routers/                # API 路由
│   │   ├── __init__.py
│   │   ├── auth.py             # 认证路由
│   │   ├── ocr.py              # OCR 路由
│   │   ├── ai.py               # AI 路由
│   │   └── history.py          # 历史记录路由
│   ├── middleware/             # 中间件
│   │   ├── __init__.py
│   │   └── rate_limit.py       # 限流中间件
│   └── uploads/                # 上传文件目录
├── frontend/                   # 前端应用
│   ├── package.json
│   ├── vite.config.js
│   ├── index.html
│   └── src/
│       ├── main.js             # 入口
│       ├── App.vue             # 根组件
│       ├── router/index.js     # 路由配置
│       ├── store/auth.js       # 状态管理
│       ├── api/index.js        # API 封装
│       ├── assets/styles.css   # 全局样式
│       └── views/              # 页面组件
│           ├── Login.vue       # 登录/注册
│           ├── Dashboard.vue   # 首页概览
│           ├── OCRPage.vue     # OCR 识别
│           ├── AIPage.vue      # AI 增强
│           ├── HistoryPage.vue # 历史记录
│           └── SettingsPage.vue# 系统设置
└── deploy/                     # 部署配置
    ├── install.sh              # 一键安装脚本
    ├── start.sh                # 启动管理脚本
    ├── nginx.conf              # Nginx 配置
    ├── linglang-sky.service    # systemd 服务
    └── README.md               # 本文件
```

## 🔧 服务管理

```bash
# 使用 systemd
sudo systemctl start linglang-sky     # 启动
sudo systemctl stop linglang-sky      # 停止
sudo systemctl restart linglang-sky   # 重启
sudo systemctl status linglang-sky    # 状态
sudo journalctl -u linglang-sky -f    # 实时日志

# 使用管理脚本
bash deploy/start.sh start            # 启动
bash deploy/start.sh stop             # 停止
bash deploy/start.sh restart          # 重启
bash deploy/start.sh status           # 查看状态
bash deploy/start.sh dev              # 开发模式
```

## 📡 API 接口

### 认证
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/login` | 用户登录 |
| POST | `/api/register` | 用户注册 |
| POST | `/api/login/refresh` | 刷新 Token |
| GET | `/api/user` | 获取用户信息 |

### OCR 识别
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/ocr/image` | 图片 OCR 识别 |
| POST | `/api/ocr/pdf` | PDF OCR 识别 |
| POST | `/api/ocr/table` | 表格识别 |

### AI 增强
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/ai/correct` | OCR 纠错 |
| POST | `/api/ai/summary` | 内容总结 |
| POST | `/api/ai/table` | AI 表格提取 |
| POST | `/api/ai/json` | JSON 结构化 |
| POST | `/api/ai/chat` | AI 问答 |
| POST | `/api/ai/test-connection` | 测试连接 |

### 历史记录
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/history` | 查询列表 |
| GET | `/api/history/{id}` | 查看详情 |
| DELETE | `/api/history/{id}` | 删除记录 |
| POST | `/api/history/batch-delete` | 批量删除 |
| GET | `/api/history/export/csv` | 导出 CSV |

### 管理
| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/stats` | 统计数据 |
| GET | `/api/admin/users` | 用户列表 |
| PUT | `/api/admin/user/role` | 修改角色 |
| DELETE | `/api/admin/user/{id}` | 删除用户 |

## 🔐 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | `admin` | `admin123` |

> ⚠️ 首次登录后请立即修改默认密码！

## 🎨 界面预览

- **深色模式**：科技蓝主色调，玻璃拟态卡片
- **响应式布局**：支持桌面/平板/手机访问
- **拖拽上传**：支持拖拽文件进行 OCR 识别
- **左右分屏**：左侧上传文件，右侧显示识别结果
- **Markdown 渲染**：表格结果完美展示

## 🔒 安全特性

- JWT 双 Token 认证（Access + Refresh）
- bcrypt 密码加密
- SQL 注入防护（SQLAlchemy ORM）
- XSS 防护（响应安全头）
- 文件类型/大小校验
- IP 请求频率限制（60次/分钟）
- systemd 内存限制（1GB）
- Nginx 安全响应头

## 🧠 AI 增强说明

本平台集成 DeepSeek API 实现以下 AI 增强功能：

1. **OCR 纠错**：自动修正 OCR 识别中的错别字和格式错误
2. **内容总结**：智能提取文档关键信息，生成结构化摘要
3. **表格提取**：从 OCR 文本中智能识别和重建表格
4. **JSON 结构化**：将非结构化文本转换为标准 JSON 格式
5. **AI 问答**：基于文档内容的智能对话系统

## 📄 License

Copyright © 2024 树融创新科技集团. All rights reserved.
