@echo off
echo ============================================================
echo    HR CHATBOT MICROSERVICE - STARTUP
echo ============================================================
echo.
echo Starting FastAPI Server...
echo.

cd /d "%~dp0"

start "HR Chatbot Server" cmd /k "python main.py"

echo Waiting for server to start...
timeout /t 5 /nobreak > nul

echo.
echo ============================================================
echo Server should be running in the new window!
echo ============================================================
echo.
echo Now you can:
echo   1. Run Streamlit UI: streamlit run streamlit_ui.py
echo   2. Run Demo: python demo.py  
echo   3. Quick Test: python quick_test.py
echo   4. Open API Docs: start http://localhost:8000/docs
echo.
echo Choose an option:
echo   [1] Streamlit UI (Web Interface)
echo   [2] Interactive Demo
echo   [3] Quick Test
echo   [4] Open API Docs
echo   [5] Exit
echo.

set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo.
    echo Starting Streamlit UI...
    streamlit run streamlit_ui.py
) else if "%choice%"=="2" (
    echo.
    echo Starting Interactive Demo...
    python demo.py
) else if "%choice%"=="3" (
    echo.
    echo Running Quick Test...
    python quick_test.py
    pause
) else if "%choice%"=="4" (
    echo.
    echo Opening API Documentation...
    start http://localhost:8000/docs
    pause
) else (
    echo.
    echo Exiting...
)

echo.
echo ============================================================
echo Remember to close the Server window when done!
echo ============================================================
pause
