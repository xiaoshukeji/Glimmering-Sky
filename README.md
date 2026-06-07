<p align="center">
  <h1 align="center">✨ 琳琅天穹 AI-OCR</h1>
  <h3 align="center">LingLang Sky OCR — 智能文档识别平台</h3>
  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.11-blue?logo=python" alt="Python">
    <img src="https://img.shields.io/badge/Vue-3.x-4FC08D?logo=vue.js" alt="Vue">
    <img src="https://img.shields.io/badge/FastAPI-0.104-009688?logo=fastapi" alt="FastAPI">
    <img src="https://img.shields.io/badge/PaddleOCR-2.7-00C4FF" alt="PaddleOCR">
    <img src="https://img.shields.io/badge/DeepSeek-AI-536DFE" alt="DeepSeek">
    <img src="https://img.shields.io/badge/License-MIT-green" alt="License">
  </p>
  <p align="center"><strong>树融创新科技集团</strong> © 2024</p>
</p>

---

## 🏗️ 技术架构 · Architecture

| 层级 Layer | 技术 Tech | 说明 |
|-----------|----------|------|
| **后端 Backend** | Python 3.11 + FastAPI + Uvicorn | 异步高性能 Web 框架 |
| **前端 Frontend** | Vue 3 + Element Plus | 深色模式 · 玻璃拟态 · 响应式 |
| **数据库 Database** | SQLite (aiosqlite) | 轻量级，低配置友好 |
| **OCR 引擎** | PaddleOCR 2.7 | CPU 模式，MKLDNN 加速 |
| **AI 增强** | DeepSeek API | 纠错 / 总结 / 表格 / JSON / 问答 |
| **反向代理** | Nginx | GZip 压缩 · 限流 · 安全头 |
| **进程守护** | systemd | 开机自启 · 自动重启 · 内存限制 |

## ✨ 功能特性 · Features

### OCR 识别
- 🖼️ **图片识别** — 支持 JPG / PNG / WebP，中英文混合
- 📄 **PDF 识别** — 单页 / 多页 PDF，自动分页
- 📊 **表格识别** — 自动检测表格结构，输出 Markdown / JSON

### AI 增强 (DeepSeek)
- ✏️ **OCR 纠错** — 自动修正识别错误
- 📝 **内容总结** — 智能提取关键信息
- 📋 **AI 表格提取** — 从文本中重建表格
- 🔗 **JSON 结构化** — 非结构化文本转标准 JSON
- 💬 **AI 问答** — 基于文档内容的智能对话

### 平台功能
- 🔐 JWT 双 Token 认证（Access + Refresh）
- 👥 角色权限（管理员 / 普通用户）
- 📜 历史记录（搜索 / 分页 / 批量删除 / CSV 导出）
- ⚙️ DeepSeek API 可配置（地址 / Key / 模型）
- 🎨 深色模式 + 玻璃拟态 UI

## 📋 系统要求 · Requirements

| 配置项 | 最低 | 推荐 |
|--------|------|------|
| CPU | 2 核 | 4 核 |
| 内存 RAM | 1 GB | 2 GB |
| 磁盘 Disk | 20 GB SSD | 40 GB SSD |
| 操作系统 OS | Ubuntu 22.04+ | Ubuntu 24.04 |

## 🚀 快速部署 · Quick Start

### 一键安装

```bash
# 1. 克隆仓库
git clone https://github.com/xiaoshukeji/linglang-sky-ocr.git
cd linglang-sky-ocr

# 2. 上传到服务器
scp -r backend/ frontend/ deploy/ root@YOUR_SERVER:/tmp/linglang-sky/

# 3. SSH 到服务器执行安装
ssh root@YOUR_SERVER
cd /tmp/linglang-sky
chmod +x deploy/*.sh
sudo bash deploy/install.sh

# 4. 访问
# http://YOUR_SERVER_IP:6995
# 默认账号: admin / admin123
```

### 本地开发

```bash
# 后端
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 6995

# 前端
cd frontend
npm install
npm run dev
# 访问 http://localhost:6996
```

## 📁 项目结构 · Structure

```
linglang-sky-ocr/
├── backend/                     # Python FastAPI 后端
│   ├── main.py                  # 应用入口 + 生命周期
│   ├── config.py                # Pydantic 配置管理
│   ├── database.py              # SQLite 异步数据库
│   ├── requirements.txt         # Python 依赖
│   ├── models/                  # SQLAlchemy ORM
│   │   ├── user.py              #   - 用户模型
│   │   └── history.py           #   - 历史记录模型
│   ├── services/                # 业务逻辑
│   │   ├── auth_service.py      #   - JWT 认证
│   │   ├── ocr_service.py       #   - PaddleOCR 识别
│   │   └── deepseek_service.py  #   - DeepSeek AI
│   ├── routers/                 # REST API 路由 (19 端点)
│   │   ├── auth.py              #   - 认证 + 用户管理
│   │   ├── ocr.py               #   - OCR 识别
│   │   ├── ai.py                #   - AI 增强
│   │   └── history.py           #   - 历史记录
│   └── middleware/              # 中间件
│       └── rate_limit.py        #   - IP 限流
├── frontend/                    # Vue 3 + Element Plus 前端
│   ├── package.json
│   ├── vite.config.js           # Vite 构建配置
│   ├── index.html               # HTML 入口
│   └── src/
│       ├── main.js              # 应用入口
│       ├── App.vue              # 根组件 (导航+侧栏)
│       ├── router/index.js      # 路由 + 权限守卫
│       ├── store/auth.js        # Pinia 状态管理
│       ├── api/index.js         # Axios API 封装
│       ├── assets/styles.css    # 全局样式 (深色/玻璃)
│       └── views/               # 页面组件
│           ├── Login.vue        #   登录 / 注册
│           ├── Dashboard.vue    #   首页概览
│           ├── OCRPage.vue      #   OCR 识别
│           ├── AIPage.vue       #   AI 增强
│           ├── HistoryPage.vue  #   历史记录
│           └── SettingsPage.vue #   系统设置
└── deploy/                      # 部署配置
    ├── install.sh               # 一键安装脚本
    ├── start.sh                 # 启动管理脚本
    ├── nginx.conf               # Nginx 反向代理
    ├── linglang-sky.service     # systemd 服务
    └── README.md                # 部署文档
```

## 📡 API 接口 · API Reference

### 认证 Auth

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/login` | 用户登录 |
| POST | `/api/register` | 用户注册 |
| POST | `/api/login/refresh` | 刷新 Token |
| GET | `/api/user` | 当前用户信息 |
| GET | `/api/stats` | 平台统计数据 |

### OCR 识别

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/ocr/image` | 图片 OCR |
| POST | `/api/ocr/pdf` | PDF OCR |
| POST | `/api/ocr/table` | 表格识别 |

### AI 增强

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/ai/correct` | OCR 纠错 |
| POST | `/api/ai/summary` | 内容总结 |
| POST | `/api/ai/table` | AI 表格提取 |
| POST | `/api/ai/json` | JSON 结构化 |
| POST | `/api/ai/chat` | AI 问答 |
| POST | `/api/ai/test-connection` | 测试连接 |

### 历史记录 History

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/history` | 查询列表 |
| GET | `/api/history/{id}` | 查看详情 |
| DELETE | `/api/history/{id}` | 删除记录 |
| POST | `/api/history/batch-delete` | 批量删除 |
| GET | `/api/history/export/csv` | 导出 CSV |

### 管理 Admin

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/admin/users` | 用户列表 |
| PUT | `/api/admin/user/role` | 修改角色 |
| DELETE | `/api/admin/user/{id}` | 删除用户 |

## 🔐 默认账号 · Default Account

| 角色 Role | 用户名 | 密码 |
|-----------|--------|------|
| 管理员 Admin | `admin` | `admin123` |

> ⚠️ 首次登录后请立即修改默认密码！

## 🔒 安全特性 · Security

- JWT 双 Token 认证（Access 60min / Refresh 7d）
- bcrypt 密码加密
- SQL 注入防护（SQLAlchemy ORM 参数化查询）
- XSS 防护（Nginx 安全响应头）
- 文件类型白名单 + 大小上限 20MB
- IP 请求频率限制（60/min）
- systemd 安全沙箱（NoNewPrivileges / PrivateTmp / ProtectSystem）

## 🧠 AI 增强说明

本平台集成 **DeepSeek API**，支持 5 项 AI 增强功能：

1. **OCR 纠错** — 自动修正 OCR 识别中的错别字和格式错误
2. **内容总结** — 智能提取文档关键信息，生成结构化摘要
3. **表格提取** — 从 OCR 文本中智能识别和重建表格结构
4. **JSON 结构化** — 将非结构化文本转换为标准 JSON 格式
5. **AI 问答** — 基于文档内容的智能对话系统

API 地址、Key、模型名称均可在系统设置页面中配置。

## 🎨 界面设计

- **深色模式**：科技蓝主色调，低亮度护眼
- **玻璃拟态**：`backdrop-filter: blur()` 毛玻璃卡片
- **响应式布局**：桌面 / 平板 / 手机自适应
- **拖拽上传**：原生拖拽文件进行 OCR
- **左右分屏**：左侧上传文件，右侧实时显示结果

## 📄 License

MIT License. Copyright © 2024 [树融创新科技集团](https://github.com/YOUR_ORG)

详见 [LICENSE](LICENSE) 文件。

---

<p align="center">
  Made with ❤️ by <strong>树融创新科技集团</strong> (ShuRong Innovation Technology Group)
</p>
