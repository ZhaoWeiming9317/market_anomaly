#!/bin/bash

# 行为金融分析平台停止脚本

set -e

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# 项目目录
PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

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

# 停止指定端口的服务
stop_port() {
    local port=$1
    local service_name=$2
    
    local pids=$(lsof -ti:$port 2>/dev/null || true)
    
    if [ -n "$pids" ]; then
        log_info "停止端口 $port 上的 $service_name 服务..."
        for pid in $pids; do
            if kill -0 $pid 2>/dev/null; then
                log_info "终止进程 $pid"
                kill -TERM $pid 2>/dev/null || kill -KILL $pid 2>/dev/null
            fi
        done
        
        # 等待进程终止
        local count=0
        while lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1 && [ $count -lt 10 ]; do
            sleep 1
            ((count++))
        done
        
        if lsof -Pi :$port -sTCP:LISTEN -t >/dev/null 2>&1; then
            log_warning "端口 $port 上仍有进程运行"
        else
            log_success "$service_name 服务已停止"
        fi
    else
        log_info "端口 $port 上没有运行的 $service_name 服务"
    fi
}

# 清理PID文件
cleanup_pid_files() {
    cd "$PROJECT_DIR"
    
    # 停止通过start.sh启动的服务
    if [ -f ".backend.pid" ]; then
        local backend_pid=$(cat .backend.pid)
        if kill -0 $backend_pid 2>/dev/null; then
            log_info "停止后端服务 (PID: $backend_pid)"
            kill -TERM $backend_pid 2>/dev/null || kill -KILL $backend_pid 2>/dev/null
        fi
        rm -f .backend.pid
    fi
    
    if [ -f ".frontend.pid" ]; then
        local frontend_pid=$(cat .frontend.pid)
        if kill -0 $frontend_pid 2>/dev/null; then
            log_info "停止前端服务 (PID: $frontend_pid)"
            kill -TERM $frontend_pid 2>/dev/null || kill -KILL $frontend_pid 2>/dev/null
        fi
        rm -f .frontend.pid
    fi
    
    # 清理日志文件
    rm -f backend.log frontend.log
}

# 显示帮助信息
show_help() {
    echo "行为金融分析平台停止脚本"
    echo
    echo "用法: $0 [选项]"
    echo
    echo "选项:"
    echo "  -h, --help      显示此帮助信息"
    echo "  -f, --force     强制停止所有相关进程"
    echo "  -p, --port PORT 仅停止指定端口的服务"
    echo
    echo "示例:"
    echo "  $0              # 停止标准服务 (端口 8000, 3000)"
    echo "  $0 -f           # 强制停止所有相关进程"
    echo "  $0 -p 8000      # 仅停止端口 8000 的服务"
}

# 处理命令行参数
FORCE=false
SPECIFIC_PORT=""

while [[ $# -gt 0 ]]; do
    case $1 in
        -h|--help)
            show_help
            exit 0
            ;;
        -f|--force)
            FORCE=true
            shift
            ;;
        -p|--port)
            SPECIFIC_PORT="$2"
            shift 2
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
    echo -e "${BLUE}================================================${NC}"
    echo -e "${BLUE}    🛑 停止行为金融分析平台服务${NC}"
    echo -e "${BLUE}================================================${NC}"
    
    if [ -n "$SPECIFIC_PORT" ]; then
        # 停止指定端口
        stop_port "$SPECIFIC_PORT" "指定服务"
    elif [ "$FORCE" = true ]; then
        # 强制停止所有进程
        cleanup_pid_files
        stop_port 8000 "后端"
        stop_port 3000 "前端"
    else
        # 正常停止
        cleanup_pid_files
        stop_port 8000 "后端"
        stop_port 3000 "前端"
    fi
    
    echo
    log_success "✅ 停止操作完成"
    echo -e "${BLUE}================================================${NC}"
}

# 运行主程序
main "$@"

