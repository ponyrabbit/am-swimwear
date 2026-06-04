#!/bin/bash
# AM Swimwear Website - 启动脚本
# 使用方法: bash start.sh

DIR="$(cd "$(dirname "$0")" && pwd)"
PORT=${1:-8080}

echo "================================="
echo "  AM Swimwear 品牌网站"
echo "================================="
echo ""
echo "启动 PHP 开发服务器..."
echo "前台网站: http://localhost:$PORT"
echo "后台管理: http://localhost:$PORT/admin"
echo "默认密码: admin123"
echo ""
echo "按 Ctrl+C 停止服务器"
echo ""

cd "$DIR" && php -S localhost:$PORT
