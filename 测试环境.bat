@echo off
chcp 65001 >nul
echo ======================================================
echo   环境检测工具 - 慢性病风险预测平台
echo ======================================================
echo.
echo 正在检查 Python 是否可用...
echo.

where python >nul 2>nul
if %errorlevel%==0 (
  echo [成功] 系统 PATH 中存在 'python' 命令
  python -c "import sys; print('     版本:', sys.version.split()[0], '| 路径:', sys.executable)" 2>nul
  if errorlevel 1 (
    echo [警告] 'python' 命令存在但无法运行（可能是 Microsoft Store 的占位符）
  )
) else (
  echo [未找到] 系统 PATH 中没有 'python' 命令
)

echo.
where py >nul 2>nul
if %errorlevel%==0 (
  echo [成功] 系统存在 Python 启动器 'py'
  py -3 -c "import sys; print('     Python', sys.version.split()[0], 'at', sys.executable)" 2>nul
  if errorlevel 1 (
    echo [警告] 'py -3' 无法正常运行
  )
) else (
  echo [未找到] 没有 'py' 启动器
)

echo.
echo ------------------------------------------------------
echo   常见的 Python 安装位置：
echo ------------------------------------------------------
if exist "C:\Python311\python.exe" echo [发现] C:\Python311\python.exe
if exist "C:\Python312\python.exe" echo [发现] C:\Python312\python.exe
if exist "C:\Python39\python.exe" echo [发现] C:\Python39\python.exe
if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" echo [发现] %LOCALAPPDATA%\Programs\Python\Python311\python.exe
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" echo [发现] %LOCALAPPDATA%\Programs\Python\Python312\python.exe

echo.
echo ------------------------------------------------------
echo   检查 Tkinter（图形界面库）：
echo ------------------------------------------------------
py -3 -c "import tkinter; print('[成功] Tkinter 可用 - 版本', tkinter.TkVersion)" 2>nul
if errorlevel 1 (
  python -c "import tkinter; print('[成功] Tkinter 可用 - 版本', tkinter.TkVersion)" 2>nul
  if errorlevel 1 (
    echo [失败] Tkinter 不可用！
    echo.
    echo 您的 Python 安装缺少图形界面库 Tkinter。
    echo 请从 https://www.python.org/downloads/ 重新安装 Python，
    echo 安装时请务必勾选 "tcl/tk and IDLE" 组件。
  )
)

echo.
echo ======================================================
echo   检测完成。按任意键退出。
echo ======================================================
pause
