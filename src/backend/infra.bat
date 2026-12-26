
@echo off
echo Setting up Python virtual environment...

if not exist .venv (
    python -m venv .venv
)

echo Activating virtual environment...
call .venv\Scripts\activate.bat

echo Installing dependencies...
python -m pip install --upgrade pip
if exist requirements.txt (
    pip install -r requirements.txt
)

echo.
echo Setup completed!
cmd /k
