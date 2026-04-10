@echo off
title Digital Declutter Agent
echo.
echo   ==========================================
echo     Digital Declutter Agent
echo   ==========================================
echo.
echo   Installing dependencies...
pip install -r requirements.txt --quiet
echo.
echo   Starting server...
echo   Open http://localhost:5000 in your browser
echo.
python app.py
pause
