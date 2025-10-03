#!/bin/bash
# 开发服务器停止脚本

echo "🛑 停止所有开发服务器..."

# 停止前端服务器
pkill -f "vite" 2>/dev/null || true
pkill -f "npm run dev" 2>/dev/null || true

# 停止后端服务器
pkill -f "python.*manage.py runserver" 2>/dev/null || true

# 清理进程文件
rm -f /tmp/backend_dev.pid /tmp/frontend_dev.pid 2>/dev/null

echo "✅ 所有开发服务器已停止"
echo "📋 端口释放情况:"
echo "  端口8000 (后端): $(lsof -Pi :8000 -sTCP:LISTEN -t >/dev/null && echo '占用中' || echo '已释放')"
echo "  端口5173 (前端): $(lsof -Pi :5173 -sTCP:LISTEN -t >/dev/null && echo '占用中' || echo '已释放')"