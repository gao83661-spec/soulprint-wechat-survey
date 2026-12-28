@echo off
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1
set PYTHONIOENCODING=utf-8
where python >nul 2>nul
if errorlevel 1 (
  echo 未找到 python，请先安装 Python 3.9 或更高版本，并勾选 "Add to PATH"。
  pause
  exit /b 1
)
python start-tunnelmole.py
echo.
echo 备用隧道已停止。
pause
