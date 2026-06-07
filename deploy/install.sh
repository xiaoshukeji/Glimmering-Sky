#!/bin/bash
# ===================================================
#  琳琅天穹 AI-OCR 平台 - 一键安装脚本
#  树融创新科技集团
#  适用: Ubuntu 22.04/24.04
#  内存要求: >= 1GB
# ===================================================

set -e

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info()  { echo -e "${GREEN}[INFO]${NC}  $1"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC}  $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }
log_step()  { echo -e "${BLUE}[STEP]${NC} $1"; }

PROJECT_DIR="/opt/linglang-sky"
BACKEND_DIR="$PROJECT_DIR/backend"
FRONTEND_DIR="$PROJECT_DIR/frontend"
VENV_DIR="$BACKEND_DIR/venv"
PYTHON_BIN=""

echo ""
echo "====================================================="
echo "  琳琅天穹 AI-OCR 平台安装脚本"
echo "  树融创新科技集团"
echo "====================================================="
echo ""

[[ $EUID -ne 0 ]] && { log_error "请使用 root 权限: sudo bash install.sh"; exit 1; }

TOTAL_MEM=$(free -m | awk '/^Mem:/{print $2}')
if [[ $TOTAL_MEM -lt 900 ]]; then
    log_warn "可用内存: ${TOTAL_MEM}MB, 建议至少 1GB"
fi

# ====== Step 1: 系统更新 + Python 3.11 (deadsnakes) ======
log_step "Step 1/8: 配置 Python 3.11 环境..."

apt-get update -qq

# 安装系统基础依赖
apt-get install -y -qq software-properties-common curl wget git build-essential nginx

# 添加 deadsnakes PPA (获取 Python 3.11)
if ! dpkg -l | grep -q python3.11-venv; then
    log_info "添加 deadsnakes PPA..."
    add-apt-repository -y ppa:deadsnakes/ppa
    apt-get update -qq
    apt-get install -y -qq python3.11 python3.11-venv python3.11-dev python3-pip
fi

PYTHON_BIN=$(which python3.11 2>/dev/null || echo "")
if [[ -z "$PYTHON_BIN" ]]; then
    log_error "Python 3.11 安装失败"
    exit 1
fi
PYTHON_VER=$($PYTHON_BIN --version)
log_info "Python: $PYTHON_VER ($PYTHON_BIN)"

# OCR 相关系统库
log_info "安装 OCR 系统依赖..."
apt-get install -y -qq \
    libgl1 \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    libgomp1 \
    libjpeg-dev \
    libpng-dev \
    libtiff-dev \
    libwebp-dev \
    libopenblas-dev \
    ffmpeg \
    libsm6 \
    libxext6 2>/dev/null || true

log_info "系统依赖安装完成"

# ====== Step 2: 创建项目目录 ======
log_step "Step 2/8: 创建项目目录..."
mkdir -p "$PROJECT_DIR"
mkdir -p "$PROJECT_DIR/logs"
mkdir -p "$BACKEND_DIR/uploads"

# 复制源码 (从当前解压目录)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
log_info "源码路径: $SCRIPT_DIR"

# 如果 install.sh 在 /tmp/linglang-sky/deploy/ 下
if [[ -d "$SCRIPT_DIR/../backend" ]]; then
    log_info "复制后端源码..."
    cp -r "$SCRIPT_DIR/../backend" "$PROJECT_DIR/"
    log_info "复制前端源码..."
    cp -r "$SCRIPT_DIR/../frontend" "$PROJECT_DIR/"
elif [[ -d "/tmp/linglang-sky/backend" ]]; then
    log_info "从 /tmp 复制源码..."
    cp -r "/tmp/linglang-sky/backend" "$PROJECT_DIR/"
    cp -r "/tmp/linglang-sky/frontend" "$PROJECT_DIR/"
    cp -r "/tmp/linglang-sky/deploy" "$PROJECT_DIR/" 2>/dev/null || true
else
    log_error "找不到项目源码! 请确认文件在正确位置"
    log_error "期望路径: $SCRIPT_DIR/../backend/main.py"
    exit 1
fi

# 确认关键文件存在
if [[ ! -f "$BACKEND_DIR/main.py" ]]; then
    log_error "backend/main.py 未找到!"
    exit 1
fi

# ====== Step 3: Python 虚拟环境 ======
log_step "Step 3/8: 创建 Python 虚拟环境..."
if [[ ! -d "$VENV_DIR" ]]; then
    $PYTHON_BIN -m venv "$VENV_DIR"
    log_info "虚拟环境创建完成"
else
    log_info "虚拟环境已存在，跳过"
fi

source "$VENV_DIR/bin/activate"
log_info "pip 版本: $(pip --version)"

# ====== Step 4: 安装 Python 依赖 ======
log_step "Step 4/8: 安装 Python 依赖..."
pip install --upgrade pip -q

# 安装核心 Web 依赖
log_info "安装 FastAPI 及核心依赖..."
pip install fastapi uvicorn[standard] python-multipart python-jose[cryptography] \
    passlib[bcrypt] bcrypt==4.0.1 sqlalchemy aiosqlite Pillow PyMuPDF \
    httpx pydantic pydantic-settings aiofiles -q 2>&1 | tail -1

# 安装 PaddlePaddle (CPU 版, 适用于 Python 3.11)
log_info "安装 PaddlePaddle CPU 版..."
pip install paddlepaddle==2.6.0 -i https://mirror.baidu.com/pypi/simple -q 2>/dev/null || \
pip install paddlepaddle==2.6.0 -q 2>/dev/null || {
    log_warn "PaddlePaddle 2.6.0 安装失败, 尝试 3.0.0rc..."
    pip install paddlepaddle==3.0.0rc1 -q 2>/dev/null || \
    pip install paddlepaddle -q 2>/dev/null || \
    log_error "PaddlePaddle 安装失败"
}

# 安装 PaddleOCR
log_info "安装 PaddleOCR..."
pip install paddleocr -q 2>/dev/null || {
    log_warn "PaddleOCR pip 安装失败, 尝试从源码安装..."
    pip install "paddleocr>=2.7" -q 2>/dev/null || log_warn "PaddleOCR 未能安装, OCR 功能可能不可用"
}

log_info "Python 依赖安装完成"

# ====== Step 5: 构建前端 ======
log_step "Step 5/8: 构建前端..."

if ! command -v node &> /dev/null; then
    log_info "安装 Node.js 20.x..."
    curl -fsSL https://deb.nodesource.com/setup_20.x | bash -
    apt-get install -y -qq nodejs
fi
log_info "Node.js: $(node --version), npm: $(npm --version)"

cd "$FRONTEND_DIR"
log_info "安装前端依赖..."
npm install --silent 2>/dev/null || npm install
log_info "构建前端..."
npm run build 2>&1 | tail -5 || {
    log_warn "前端构建失败, 创建空 dist 目录"
    mkdir -p "$FRONTEND_DIR/dist"
    echo "<html><body><h1>LingLang Sky OCR</h1><p>Frontend build failed - check Node.js version</p></body></html>" > "$FRONTEND_DIR/dist/index.html"
}
log_info "前端构建完成"

# ====== Step 6: Nginx 配置 ======
log_step "Step 6/8: 配置 Nginx..."

# Ubuntu 24.04 defaults to /etc/nginx/sites-enabled
if [[ -d /etc/nginx/sites-enabled ]]; then
    NGINX_CONF="/etc/nginx/sites-available/linglang-sky"
    NGINX_ENABLED="/etc/nginx/sites-enabled/linglang-sky"
else
    NGINX_CONF="/etc/nginx/conf.d/linglang-sky.conf"
    NGINX_ENABLED=""
fi

if [[ -f "$PROJECT_DIR/deploy/nginx.conf" ]]; then
    cp "$PROJECT_DIR/deploy/nginx.conf" "$NGINX_CONF"
else
    log_error "找不到 nginx.conf, 使用内联配置"
    cat > "$NGINX_CONF" << 'NGINXEOF'
server {
    listen 6995;
    server_name _;
    client_max_body_size 25m;
    client_body_timeout 300s;
    access_log /opt/linglang-sky/logs/nginx_access.log;
    error_log  /opt/linglang-sky/logs/nginx_error.log;
    root /opt/linglang-sky/frontend/dist;
    index index.html;
    gzip on;
    gzip_comp_level 5;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    location / {
        try_files $uri $uri/ /index.html;
    }
    location /api/ {
        proxy_pass http://127.0.0.1:6995;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_read_timeout 300s;
        proxy_buffering off;
    }
    location /api/docs { proxy_pass http://127.0.0.1:6995; }
    location /api/redoc { proxy_pass http://127.0.0.1:6995; }
}
NGINXEOF
fi

# 启用站点
if [[ -n "$NGINX_ENABLED" ]]; then
    ln -sf "$NGINX_CONF" "$NGINX_ENABLED"
    rm -f /etc/nginx/sites-enabled/default
fi

nginx -t && log_info "Nginx 配置验证通过" || log_error "Nginx 配置有误"

# ====== Step 7: systemd 服务 ======
log_step "Step 7/8: 配置 systemd 服务..."

cat > /etc/systemd/system/linglang-sky.service << SYSTEMDEOF
[Unit]
Description=琳琅天穹 AI-OCR 平台
After=network.target network-online.target
Wants=network-online.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/opt/linglang-sky/backend
Environment=PATH=/opt/linglang-sky/backend/venv/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin
Environment=PYTHONUNBUFFERED=1
Environment=OMP_NUM_THREADS=2
Environment=MKL_NUM_THREADS=2
Environment=OPENBLAS_NUM_THREADS=2
ExecStart=/opt/linglang-sky/backend/venv/bin/uvicorn main:app \
    --host 127.0.0.1 \
    --port 6995 \
    --workers 2 \
    --limit-concurrency 20 \
    --limit-max-requests 1000 \
    --timeout-keep-alive 30
Restart=always
RestartSec=5
StartLimitInterval=60
StartLimitBurst=5
MemoryMax=1G
MemoryHigh=900M
StandardOutput=append:/opt/linglang-sky/logs/backend.log
StandardError=append:/opt/linglang-sky/logs/backend_error.log
NoNewPrivileges=yes
PrivateTmp=yes
ProtectSystem=strict
ProtectHome=yes
ReadWritePaths=/opt/linglang-sky
ReadOnlyPaths=/usr/lib /usr/share

[Install]
WantedBy=multi-user.target
SYSTEMDEOF

systemctl daemon-reload
log_info "systemd 服务配置完成"

# ====== Step 8: 权限 + 数据库初始化 ======
log_step "Step 8/8: 初始化数据库和权限..."

chown -R www-data:www-data "$PROJECT_DIR"
chmod -R 755 "$PROJECT_DIR"
chmod -R 775 "$BACKEND_DIR/uploads"
chmod -R 775 "$PROJECT_DIR/logs"

cd "$BACKEND_DIR"
source "$VENV_DIR/bin/activate"

# 简单测试导入
python3.11 -c "
from database import init_db
import asyncio
asyncio.run(init_db())
print('数据库初始化完成')
" 2>&1 || log_warn "数据库将在首次启动时自动初始化"

# ====== 启动服务 ======
log_step "启动服务..."

# 确保 nginx 先重启
systemctl restart nginx 2>/dev/null || nginx -s reload 2>/dev/null || true
systemctl enable linglang-sky
systemctl daemon-reload
systemctl restart linglang-sky 2>/dev/null || systemctl start linglang-sky

sleep 3

echo ""
echo "====================================================="
echo "  安装完成!"
echo "====================================================="
echo ""

# 状态检查
if systemctl is-active --quiet linglang-sky; then
    log_info "  linglang-sky: OK  运行中"
else
    log_error "  linglang-sky: FAIL 查看日志: journalctl -u linglang-sky -n 30"
    echo ""
    echo "=== 后端日志 ==="
    journalctl -u linglang-sky -n 20 --no-pager 2>/dev/null || true
fi

if systemctl is-active --quiet nginx 2>/dev/null; then
    log_info "  nginx: OK  运行中"
else
    log_warn "  nginx: 未运行"
fi

# 检查端口
echo ""
echo "端口监听:"
ss -tlnp | grep -E '6995' || echo "  (端口6995未监听, 服务可能未完全启动)"

echo ""
SERVER_IP=$(curl -s ifconfig.me 2>/dev/null || hostname -I | awk '{print $1}')
log_info "访问地址: http://${SERVER_IP}:6995"
log_info "API 文档:  http://${SERVER_IP}:6995/api/docs"
log_info "默认账号: admin / admin123"
log_warn "请立即修改默认密码!"
echo ""
echo "服务管理:"
echo "  systemctl start/stop/restart linglang-sky"
echo "  journalctl -u linglang-sky -f"
echo "====================================================="
