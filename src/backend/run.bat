
@echo off
title FastAPI Server

echo Starting FastAPI server...

start /b "" cmd /c "python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload"

echo Waiting for FastAPI...

:wait
timeout /t 2 /nobreak >nul
curl -s http://127.0.0.1:8000/docs >nul

if errorlevel 1 goto wait

echo FastAPI is ready!
start "dia" "http://127.0.0.1:8000/docs"

echo Server is running. Press CTRL+C to stop.

:keepalive
timeout /t 3600 >nul
goto keepalive
