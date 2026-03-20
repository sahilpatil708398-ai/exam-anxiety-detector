@echo off
echo ============================================
echo   Exam Anxiety Detector - Starting Up
echo ============================================
echo.

cd /d "%~dp0backend"

echo [1/3] Installing Python dependencies...
pip install -r requirements.txt --quiet

echo [2/3] Starting Flask backend server...
start /B python app.py

timeout /t 2 /nobreak >nul

echo [3/3] Opening frontend in browser...
start "" "%~dp0frontend\index.html"

echo.
echo ============================================
echo   Backend running at http://localhost:5000
echo   Frontend opened in your default browser
echo   Press Ctrl+C to stop the server
echo ============================================
pause
