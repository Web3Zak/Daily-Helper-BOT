@echo off
echo ================================
echo  Daily Helper BOT - START
echo ================================

REM --- activate venv ---
call venv\Scripts\activate

REM --- start bot ---
python main.py

echo ================================
echo  BOT FINISHED
echo ================================
pause
