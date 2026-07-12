@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo 项目环境不存在，请先安装依赖。
    pause
    exit /b 1
)

start "" powershell.exe -WindowStyle Hidden -NoProfile -Command "Start-Sleep -Seconds 3; Start-Process 'http://localhost:8501'"
".venv\Scripts\python.exe" -m streamlit run "source_code\app.py" --server.port 8501

pause
