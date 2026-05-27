@echo off
chcp 65001 >nul
title 息流工具箱

echo.
echo ╔══════════════════════════════════════╗
echo ║     息流工具箱 v1.0.0               ║
echo ║     碎片化信息自动化归集            ║
echo ╚══════════════════════════════════════╝
echo.
echo 请选择功能:
echo.
echo   [1] fnote     - 命令行速记
echo   [2] fweb      - 网页剪藏
echo   [3] fscheduler - 定时资讯
echo   [4] ftemplate - 笔记模板
echo   [5] fassist   - 自然语言助手
echo   [6] 退出
echo.

set /p choice=请输入选项 (1-6):

if "%choice%"=="1" call run_fnote.bat
if "%choice%"=="2" call run_fweb.bat
if "%choice%"=="3" call run_fscheduler.bat
if "%choice%"=="4" call run_ftemplate.bat
if "%choice%"=="5" call run_fassist.bat
if "%choice%"=="6" exit