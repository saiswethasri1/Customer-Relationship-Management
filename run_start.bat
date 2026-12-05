@echo off
echo ==========================================
echo    PREMIUM CRM - STARTUP SCRIPT
echo ==========================================
echo.

echo 1. Checking and Installing Dependencies...
pip install -r requirements.txt

echo.
echo 2. Initializing Database and Seed Data...
python seed_data.py

echo.
echo 3. Starting the CRM Server...
echo.
echo URL: http://127.0.0.1:5003
echo Login: admin@crm.com / admin123
echo.
echo Press Ctrl+C to stop the server later.
echo.

python run.py
pause
