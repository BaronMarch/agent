#!/bin/bash
# 开发服务器启动脚本
# 自动停止现有进程并启动前后端开发服务器

echo "🚀 启动开发服务器..."

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# 停止现有进程
echo "🛑 停止现有服务器进程..."
pkill -f "vite" 2>/dev/null || true
pkill -f "npm run dev" 2>/dev/null || true
pkill -f "python.*manage.py runserver" 2>/dev/null || true

# 等待进程完全停止
sleep 2

# 检查端口占用情况
echo "🔍 检查端口占用情况..."
if lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null ; then
    echo "❌ 端口8000被占用，无法启动后端服务器"
    exit 1
fi

if lsof -Pi :5173 -sTCP:LISTEN -t >/dev/null ; then
    echo "❌ 端口5173被占用，无法启动前端服务器"
    exit 1
fi

# 启动后端服务器
echo "🐍 启动Django后端服务器..."
cd "$PROJECT_ROOT/backend"
python manage.py runserver 0.0.0.0:8000 &
BACKEND_PID=$!

# 等待后端启动
echo "⏳ 等待后端服务器启动..."
sleep 5

# 验证后端API
echo "🔗 验证后端API连接..."
if curl -s http://localhost:8000/api/products/ > /dev/null; then
    echo "✅ 后端API连接成功"
else
    echo "❌ 后端API连接失败"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# 启动前端服务器
echo "⚛️  启动Vite前端服务器..."
cd "$PROJECT_ROOT/frontend-app"
npm run dev &
FRONTEND_PID=$!

# 等待前端启动
echo "⏳ 等待前端服务器启动..."
sleep 8

# 验证前端服务
echo "🔗 验证前端服务连接..."
if curl -s http://localhost:5173/ > /dev/null; then
    echo "✅ 前端服务连接成功"
else
    echo "❌ 前端服务连接失败"
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit 1
fi

echo ""
echo "🎉 开发服务器启动成功！"
echo "========================================"
echo "🔗 后端服务器: http://localhost:8000"
echo "🔗 前端服务器: http://localhost:5173"
echo "🔗 管理后台: http://localhost:8000/admin"
echo "🔗 API文档: http://localhost:8000/api/"
echo "========================================"
echo ""
echo "📋 常用命令:"
echo "  停止所有服务器: pkill -f \"(vite|python.*manage.py)\""
echo "  查看后端日志: tail -f backend/logs/development.log"
echo "  查看前端日志: 浏览器开发者工具 Console 面板"
echo ""

# 保存进程ID到文件（可选）
echo $BACKEND_PID > /tmp/backend_dev.pid
echo $FRONTEND_PID > /tmp/frontend_dev.pid

# 等待用户中断
echo "按 Ctrl+C 停止所有服务器"
wait