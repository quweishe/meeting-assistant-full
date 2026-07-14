@echo off
chcp 65001 > nul
title 智能会议纪要助手 - 一键启动

echo ========================================
echo   智能会议纪要助手 v1.0
echo ========================================
echo.

:: 检查虚拟环境
if not exist "backend\venv" (
    echo [错误] 后端虚拟环境不存在，请先运行: cd backend ^&^& python -m venv venv
    pause
    exit /b
)

:: 检查环境变量
if not exist ".env" (
    echo [警告] .env 文件不存在，讯飞API将无法使用
    echo 请复制 .env.example 并填写你的 APPID 和 APIKey
    echo.
)

echo [1/3] 启动后端服务...
start "后端服务" cmd /k "cd /d %~dp0backend && venv\Scripts\activate && python -m app.main"

:: 等待后端启动
echo 等待后端启动（5秒）...
timeout /t 5 /nobreak > nul

:: 检查前端依赖
if not exist "frontend\node_modules" (
    echo [提示] 前端依赖未安装，正在安装...
    cd /d %~dp0frontend
    call npm install
    cd /d %~dp0
)

echo [2/3] 启动前端服务...
start "前端服务" cmd /k "cd /d %~dp0frontend && npm run dev"

echo [3/3] 打开浏览器...
timeout /t 3 /nobreak > nul
start http://localhost:5173

echo.
echo ========================================
echo   启动完成！
echo   后端地址: http://localhost:8000
echo   前端地址: http://localhost:5173
echo ========================================
echo.
echo 按任意键退出此窗口（服务会继续运行）
pause > nul