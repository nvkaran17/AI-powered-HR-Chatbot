# ============================================
# HR CHATBOT - COMPLETE SETUP & RUN GUIDE
# ============================================

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  HR CHATBOT - EASY START" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""

# Step 1: Start the FastAPI Server
Write-Host "[Step 1/2] Starting FastAPI Server..." -ForegroundColor Yellow
Write-Host "           Opening in new window..." -ForegroundColor Gray
Start-Process powershell -ArgumentList "-NoExit -Command cd '$PSScriptRoot'; Write-Host 'Starting HR Chatbot Server...' -ForegroundColor Green; python main.py"

# Step 2: Wait for server initialization
Write-Host "[Step 2/2] Waiting for server to start..." -ForegroundColor Yellow
$seconds = 8
for ($i = 1; $i -le $seconds; $i++) {
    Write-Host "           $i/$seconds seconds..." -ForegroundColor Gray
    Start-Sleep -Seconds 1
}

# Step 3: Verify server is running
Write-Host ""
Write-Host "Checking server status..." -ForegroundColor Yellow
try {
    $response = Invoke-RestMethod -Uri "http://localhost:8000/health" -TimeoutSec 5 -ErrorAction Stop
    Write-Host "SUCCESS! Server is running!" -ForegroundColor Green
    Write-Host "Server Status: $($response.status)" -ForegroundColor White
} catch {
    Write-Host "WARNING: Could not verify server status" -ForegroundColor Yellow
    Write-Host "         The server might still be starting..." -ForegroundColor Gray
}

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "  Choose Interface" -ForegroundColor Green  
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Streamlit Web UI (Recommended)" -ForegroundColor White
Write-Host "   - Full graphical interface" -ForegroundColor Gray
Write-Host "   - Chat with any employee" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Interactive Demo" -ForegroundColor White
Write-Host "   - Terminal-based demo" -ForegroundColor Gray
Write-Host "   - Quick testing" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Quick Test Suite" -ForegroundColor White
Write-Host "   - Verify all features" -ForegroundColor Gray
Write-Host "   - See test results" -ForegroundColor Gray
Write-Host ""

$choice = Read-Host "Enter your choice (1-3)"

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan

if ($choice -eq "1") {
    Write-Host "Starting Streamlit UI..." -ForegroundColor Green
    Write-Host ""
    Write-Host "TIP: The UI will open at http://localhost:8501" -ForegroundColor Yellow
    Write-Host "     Select an employee and start chatting!" -ForegroundColor Yellow
    Write-Host ""
    streamlit run streamlit_ui.py
} elseif ($choice -eq "2") {
    Write-Host "Starting Interactive Demo..." -ForegroundColor Green
    Write-Host ""
    python demo.py
} elseif ($choice -eq "3") {
    Write-Host "Running Test Suite..." -ForegroundColor Green
    Write-Host ""
    python quick_test.py
    Write-Host ""
    Read-Host "Press Enter to exit"
} else {
    Write-Host "Invalid choice. Please run the script again." -ForegroundColor Red
}

Write-Host ""
Write-Host "======================================" -ForegroundColor Cyan
Write-Host "IMPORTANT: Close the SERVER WINDOW when done!" -ForegroundColor Yellow
Write-Host "           (The one running python main.py)" -ForegroundColor Gray
Write-Host "======================================" -ForegroundColor Cyan
Write-Host ""
