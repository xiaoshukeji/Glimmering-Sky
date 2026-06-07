#!/bin/bash
# ===================================================
#  琳琅天穹 AI-OCR 平台 - 启动脚本
#  树融创新科技集团
# ===================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info()  { echo -e "${GREEN}[INFO]${NC}  $1"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC}  $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

PROJECT_DIR="/opt/linglang-sky"
BACKEND_DIR="$PROJECT_DIR/backend"
VENV_DIR="$BACKEND_DIR/venv"

echo ""
echo "====================================================="
echo "  琳琅天穹 AI-OCR 平台"
echo "  树融创新科技集团"
echo "====================================================="
echo ""

# ============ 选项1: systemd 模式 ============
start_systemd() {
    log_info "使用 systemd 模式启动..."

    # 检查服务是否已安装
    if [[ ! -f /etc/systemd/system/linglang-sky.service ]]; then
        log_error "systemd 服务未安装，请先运行 install.sh"
        exit 1
    fi

    # 创建日志目录
    mkdir -p "$PROJECT_DIR/logs"

    # 检查 Nginx
    if systemctl is-active --quiet nginx; then
        log_info "Nginx 已在运行"
    else
        log_info "启动 Nginx..."
        systemctl start nginx
    fi

    # 启动后端
    log_info "启动 linglang-sky 服务..."
    systemctl restart linglang-sky

    sleep 2

    if systemctl is-active --quiet linglang-sky; then
        log_info "服务启动成功!"
        SERVER_IP=$(curl -s ifconfig.me 2>/dev/null || hostname -I | awk '{print $1}')
        log_info "访问地址: http://${SERVER_IP}:6995"
    else
        log_error "服务启动失败，请检查日志:"
        log_error "  journalctl -u linglang-sky -n 50"
    fi
}

# ============ 选项2: 直接启动（开发/调试模式） ============
start_direct() {
    log_info "使用直接模式启动（前台运行）..."

    if [[ ! -d "$VENV_DIR" ]]; then
        log_error "虚拟环境不存在，请先运行 install.sh"
        exit 1
    fi

    source "$VENV_DIR/bin/activate"

    cd "$BACKEND_DIR"

    export PYTHONUNBUFFERED=1
    export OMP_NUM_THREADS=2
    export MKL_NUM_THREADS=2
    export OPENBLAS_NUM_THREADS=2

    log_info "启动 FastAPI 服务（端口 6995）..."
    log_info "按 Ctrl+C 停止服务"

    uvicorn main:app \
        --host 0.0.0.0 \
        --port 6995 \
        --workers 2 \
        --limit-concurrency 20 \
        --log-level info
}

# ============ 主逻辑 ============
case "${1:-systemd}" in
    systemd)
        start_systemd
        ;;
    direct)
        start_direct
        ;;
    dev)
        log_info "开发模式启动（热重载）..."
        source "$VENV_DIR/bin/activate"
        cd "$BACKEND_DIR"
        uvicorn main:app --host 0.0.0.0 --port 6995 --reload --log-level debug
        ;;
    stop)
        log_info "停止服务..."
        systemctl stop linglang-sky
        systemctl stop nginx
        log_info "服务已停止"
        ;;
    restart)
        log_info "重启服务..."
        systemctl restart linglang-sky
        log_info "服务已重启"
        ;;
    status)
        echo ""
        echo "=== linglang-sky 服务 ==="
        systemctl status linglang-sky --no-pager 2>/dev/null || echo "  (未安装)"
        echo ""
        echo "=== Nginx 服务 ==="
        systemctl status nginx --no-pager 2>/dev/null || echo "  (未安装)"
        echo ""
        echo "=== 端口监听 ==="
        ss -tlnp | grep -E '6995|80|443' || echo "  (无相关端口监听)"
        ;;
    *)
        echo "用法: $0 {systemd|direct|dev|stop|restart|status}"
        echo ""
        echo "  systemd  - 使用 systemd 后台启动（默认）"
        echo "  direct   - 直接前台启动"
        echo "  dev      - 开发模式（热重载）"
        echo "  stop     - 停止所有服务"
        echo "  restart  - 重启服务"
        echo "  status   - 查看服务状态"
        ;;
esac
