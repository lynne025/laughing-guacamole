@echo off
chcp 65001 >nul
title 息流工具箱 - 定时任务

echo.
echo ╔══════════════════════════════════════╗
echo ║     息流工具箱 - 定时资讯          ║
echo ╚══════════════════════════════════════╝
echo.

if not exist .env (
    echo [错误] 未找到配置文件
    echo 请复制 .env.example 为 .env 并配置 FLOWUS_TOKEN
    pause
    exit /b 1
)

python -m flowus_toolbox.modules.fscheduler %*
pause