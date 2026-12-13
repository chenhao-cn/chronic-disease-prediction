@echo off
chcp 65001 >nul
title 慢性病风险预测与可视化分析平台
cd /d "%~dp0"

echo.
echo ╔══════════════════════════════════════════════════════════════╗
echo ║                                                              ║
echo ║     慢性病风险预测与可视化分析平台                            ║
echo ║     Chronic Disease Risk Prediction Platform                 ║
echo ║                                                              ║
echo ╚══════════════════════════════════════════════════════════════╝
echo.

REM 检查 Python
set FOUND_PY=0
where python >nul 2>nul && set FOUND_PY=1

if %FOUND_PY%==0 (
    echo [错误] 未检测到 Python，请先安装 Python 3.x
    echo        下载地址: https://www.python.org/downloads/
    echo.
    pause
    exit /b 1
)

echo [信息] 检测到 Python 环境，正在启动程序...
echo [信息] 程序窗口将在几秒内打开
echo [提示] 如需关闭程序，请直接关闭主窗口
echo.
echo ──────────────────────────────────────────────────────────────
echo.

REM 启动主程序，隐藏命令行输出窗口（隐藏前输出一些信息）
start "RiskPrediction" /B cmd /c "python desktop.py"

REM 等待几秒让 GUI 显示
timeout /t 3 /nobreak >nul

echo.
echo [完成] 程序已启动！
echo.
echo  提示:
echo   - 如果 3 秒内没有出现窗口，可能是启动过程中出现了错误
echo   - 请查看同目录下的 "启动日志.txt" 获取详细信息
echo   - 或手动运行: python desktop.py
echo.

timeout /t 5 /nobreak >nul
exit /b 0
