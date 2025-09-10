#!/bin/bash

# 行为金融分析平台启动脚本
# 同时启动后端FastAPI服务器和前端React应用

set -e  # 遇到错误立即退出

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# 默认端口
BACKEND_PORT=8000
FRONTEND_PORT=3000

# 项目目录
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
FRONTEND_DIR="$PROJECT_DIR/frontend"

# 日志函数
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

log_header() {
    echo -e "${PURPLE}$1${NC}"
}

# 检查端口是否被占用
check_port() {
    local port=$1
    local service_name=$2
    
    if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
        log_warning "端口 $port 已被占用 ($service_name)"
        
        # 获取占用端口的进程信息
        local pid=$(lsof -ti:$port)
        local process_info=$(ps -p $pid -o comm= 2>/dev/null || echo "未知进程")
        
        echo -e "  占用进程: ${CYAN}$process_info${NC} (PID: $pid)"
        
        read -p "是否要终止占用端口的进程? (y/N): " -n 1 -r
        echo
        
        if [[ $REPLY =~ ^[Yy]$ ]]; then
            log_info "正在终止进程 $pid..."
            kill -TERM $pid 2>/dev/null || kill -KILL $pid 2>/dev/null
            
            # 等待进程终止
            local count=0
            while lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 && [ $count -lt 10 ]; do
                sleep 1
                ((count++))
            done
            
            if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
                log_error "无法终止端口 $port 上的进程"
                return 1
            else
                log_success "已成功释放端口 $port"
            fi
        else
            log_error "端口 $port 仍被占用，无法启动 $service_name"
            return 1
        fi
    fi
    return 0
}

# 检查Python环境
check_python() {
    log_info "检查Python环境..."
    
    if ! command -v python3 &> /dev/null; then
        log_error "Python3 未找到，请安装Python 3.7+"
        exit 1
    fi
    
    local python_version=$(python3 --version | cut -d' ' -f2)
    log_success "Python版本: $python_version"
    
    # 检查虚拟环境（可选）
    if [[ "$VIRTUAL_ENV" != "" ]]; then
        log_info "使用虚拟环境: $VIRTUAL_ENV"
    fi
}

# 检查Node.js和pnpm环境
check_node() {
    log_info "检查Node.js环境..."
    
    if ! command -v node &> /dev/null; then
        log_error "Node.js 未找到，请安装Node.js 16+"
        exit 1
    fi
    
    local node_version=$(node --version)
    log_success "Node.js版本: $node_version"
    
    if ! command -v pnpm &> /dev/null; then
        log_warning "pnpm 未找到，正在安装..."
        npm install -g pnpm
    fi
    
    local pnpm_version=$(pnpm --version)
    log_success "pnpm版本: $pnpm_version"
}

# 安装后端依赖
install_backend_deps() {
    log_info "检查Python依赖..."
    
    if [ ! -f "requirements.txt" ]; then
        log_error "requirements.txt 未找到"
        exit 1
    fi
    
    # 检查是否需要安装依赖
    if ! python3 -c "import fastapi, uvicorn, pandas, numpy, akshare" 2>/dev/null; then
        log_info "安装Python依赖..."
        pip3 install -r requirements.txt
        log_success "Python依赖安装完成"
    else
        log_success "Python依赖已满足"
    fi
}

# 安装前端依赖
install_frontend_deps() {
    log_info "检查前端依赖..."
    
    cd "$FRONTEND_DIR"
    
    if [ ! -d "node_modules" ] || [ ! -f "node_modules/.pnpm-lock.yaml" ]; then
        log_info "安装前端依赖..."
        pnpm install
        log_success "前端依赖安装完成"
    else
        log_success "前端依赖已满足"
    fi
    
    cd "$PROJECT_DIR"
}

# 启动后端服务
start_backend() {
    log_info "启动后端服务 (端口 $BACKEND_PORT)..."
    
    cd "$PROJECT_DIR"
    
    # 在后台启动后端服务
    python3 -m uvicorn app.main:app --host 0.0.0.0 --port $BACKEND_PORT --reload > backend.log 2>&1 &
    BACKEND_PID=$!
    
    echo $BACKEND_PID > .backend.pid
    
    # 等待服务启动
    local count=0
    while ! curl -s http://localhost:$BACKEND_PORT/api/ >/dev/null 2>&1 && [ $count -lt 30 ]; do
        sleep 1
        ((count++))
        echo -n "."
    done
    echo
    
    if curl -s http://localhost:$BACKEND_PORT/api/ >/dev/null 2>&1; then
        log_success "后端服务启动成功 (PID: $BACKEND_PID)"
        log_info "后端API: http://localhost:$BACKEND_PORT"
    else
        log_error "后端服务启动失败"
        cat backend.log
        exit 1
    fi
}

# 启动前端服务
start_frontend() {
    log_info "启动前端服务 (端口 $FRONTEND_PORT)..."
    
    cd "$FRONTEND_DIR"
    
    # 在后台启动前端服务
    pnpm start > ../frontend.log 2>&1 &
    FRONTEND_PID=$!
    
    echo $FRONTEND_PID > ../.frontend.pid
    
    # 等待服务启动
    local count=0
    while ! curl -s http://localhost:$FRONTEND_PORT >/dev/null 2>&1 && [ $count -lt 60 ]; do
        sleep 1
        ((count++))
        echo -n "."
    done
    echo
    
    cd "$PROJECT_DIR"
    
    if curl -s http://localhost:$FRONTEND_PORT >/dev/null 2>&1; then
        log_success "前端服务启动成功 (PID: $FRONTEND_PID)"
        log_info "前端应用: http://localhost:$FRONTEND_PORT"
    else
        log_error "前端服务启动失败"
        cat frontend.log
        exit 1
    fi
}

# 清理函数
cleanup() {
    log_warning "正在关闭服务..."
    
    # 终止后端服务
    if [ -f ".backend.pid" ]; then
        local backend_pid=$(cat .backend.pid)
        if kill -0 $backend_pid 2>/dev/null; then
            log_info "关闭后端服务 (PID: $backend_pid)"
            kill -TERM $backend_pid 2>/dev/null || kill -KILL $backend_pid 2>/dev/null
        fi
        rm -f .backend.pid
    fi
    
    # 终止前端服务
    if [ -f ".frontend.pid" ]; then
        local frontend_pid=$(cat .frontend.pid)
        if kill -0 $frontend_pid 2>/dev/null; then
            log_info "关闭前端服务 (PID: $frontend_pid)"
            kill -TERM $frontend_pid 2>/dev/null || kill -KILL $frontend_pid 2>/dev/null
        fi
        rm -f .frontend.pid
    fi
    
    # 清理日志文件
    rm -f backend.log frontend.log
    
    log_success "服务已关闭"
    exit 0
}

# 显示帮助信息
show_help() {
    echo "行为金融分析平台启动脚本"
    echo
    echo "用法: $0 [选项]"
    echo
    echo "选项:"
    echo "  -h, --help              显示此帮助信息"
    echo "  -b, --backend-port PORT 设置后端端口 (默认: 8000)"
    echo "  -f, --frontend-port PORT 设置前端端口 (默认: 3000)"
    echo "  --backend-only          仅启动后端服务"
    echo "  --frontend-only         仅启动前端服务"
    echo "  --no-deps               跳过依赖检查和安装"
    echo
    echo "示例:"
    echo "  $0                      # 启动完整服务"
    echo "  $0 -b 8080 -f 3001      # 使用自定义端口"
    echo "  $0 --backend-only       # 仅启动后端"
}

# 处理命令行参数
BACKEND_ONLY=false
FRONTEND_ONLY=false
NO_DEPS=false

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -b|--backend-port)
            BACKEND_PORT="$2"
            shift 2
            ;;
        -f|--frontend-port)
            FRONTEND_PORT="$2"
            shift 2
            ;;
        --backend-only)
            BACKEND_ONLY=true
            shift
            ;;
        --frontend-only)
            FRONTEND_ONLY=true
            shift
            ;;
        --no-deps)
            NO_DEPS=true
            shift
            ;;
        *)
            log_error "未知选项: $1"
            show_help
            exit 1
            ;;
    esac
done

# 主程序
main() {
    # 设置信号处理
    trap cleanup SIGINT SIGTERM
    
    log_header "================================================"
    log_header "    🧠 行为金融分析平台启动脚本"
    log_header "================================================"
    
    # 环境检查
    if [ "$BACKEND_ONLY" = false ]; then
        check_node
    fi
    
    if [ "$FRONTEND_ONLY" = false ]; then
        check_python
    fi
    
    # 端口检查
    if [ "$FRONTEND_ONLY" = false ]; then
        check_port $BACKEND_PORT "后端服务" || exit 1
    fi
    
    if [ "$BACKEND_ONLY" = false ]; then
        check_port $FRONTEND_PORT "前端服务" || exit 1
    fi
    
    # 依赖安装
    if [ "$NO_DEPS" = false ]; then
        if [ "$FRONTEND_ONLY" = false ]; then
            install_backend_deps
        fi
        
        if [ "$BACKEND_ONLY" = false ]; then
            install_frontend_deps
        fi
    fi
    
    # 启动服务
    if [ "$FRONTEND_ONLY" = false ]; then
        start_backend
    fi
    
    if [ "$BACKEND_ONLY" = false ]; then
        start_frontend
    fi
    
    # 显示成功信息
    echo
    log_header "================================================"
    log_success "🎉 服务启动成功！"
    echo
    
    if [ "$FRONTEND_ONLY" = false ]; then
        echo -e "  📡 后端API: ${CYAN}http://localhost:$BACKEND_PORT${NC}"
        echo -e "  📋 API文档: ${CYAN}http://localhost:$BACKEND_PORT/docs${NC}"
    fi
    
    if [ "$BACKEND_ONLY" = false ]; then
        echo -e "  🌐 前端应用: ${CYAN}http://localhost:$FRONTEND_PORT${NC}"
    fi
    
    echo
    log_info "按 Ctrl+C 停止所有服务"
    log_header "================================================"
    
    # 保持脚本运行
    wait
}

# 运行主程序
main "$@"
