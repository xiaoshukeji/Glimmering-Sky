# 琳琅天穹 AI-OCR 桌面版

## LingLang Sky OCR — 智能文档识别平台

**树融创新科技集团**

---

## 🚀 快速开始

1. 双击 `linglang-sky.exe`
2. 浏览器自动打开 `http://localhost:6995`
3. 使用默认账号登录：`admin` / `admin123`
4. 在「系统设置」→「DeepSeek API」填写你的 API Key

## 🔑 获取 DeepSeek API Key

1. 访问 https://platform.deepseek.com
2. 注册 / 登录
3. 进入「API Keys」页面
4. 创建并复制 API Key
5. 在软件「系统设置」中粘贴保存

## ✨ 功能

- **OCR 识别** — 图片 (JPG/PNG/WebP)、PDF、表格识别
- **AI 纠错** — 自动修正 OCR 错误
- **内容总结** — 智能提取关键信息
- **表格提取** — AI 重建表格结构
- **JSON 结构化** — 文本转标准 JSON
- **AI 问答** — 基于文档内容对话

## ⚙️ 系统要求

- Windows 10 / 11
- 4GB 以上内存
- 2GB 磁盘空间（含 OCR 模型）
- 需要网络连接（用于 AI 功能和 OCR 模型首次下载）

## 📁 数据存储

所有数据保存在本地：
```
C:\Users\<用户名>\.linglang-sky\
├── linglang_sky.db    ← 数据库（用户/历史记录）
├── uploads/           ← 上传文件
└── paddleocr/         ← OCR 模型缓存（首次自动下载）
```

## 🔒 隐私说明

- 你的 API Key 仅保存在本机数据库中
- OCR 识别完全在本地执行
- AI 功能（纠错/总结/问答）通过 DeepSeek API 处理
- 不上传任何数据到第三方服务器（除 DeepSeek API）

## 🛠️ 技术支持

- 项目地址：https://github.com/YOUR_ORG/linglang-sky-ocr
- 问题反馈：https://github.com/YOUR_ORG/linglang-sky-ocr/issues

---

© 2024 树融创新科技集团
