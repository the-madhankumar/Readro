@echo off
setlocal
cd /d "%~dp0"
title FastAPI Server

set "PY=python"
if exist ".venv\Scripts\python.exe" set "PY=.venv\Scripts\python.exe"

start "" "http://127.0.0.1:8000/docs"
"%PY%" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload

endlocal
