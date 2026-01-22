@echo off
echo ================================
echo  Daily Helper BOT - INSTALL
echo ================================

REM --- check python ---
python --version
if errorlevel 1 (
    echo Python is not installed or not in PATH
    pause
    exit /b
)

REM --- create venv ---
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
)

REM --- activate venv ---
call venv\Scripts\activate

REM --- upgrade pip ---
python -m pip install --upgrade pip

REM --- install requirements ---
if exist requirements.txt (
    pip install -r requirements.txt
) else (
    pip install playwright httpx
)

REM --- install playwright browsers ---
playwright install chromium

echo ================================
echo  INSTALL FINISHED SUCCESSFULLY
echo ================================
pause
