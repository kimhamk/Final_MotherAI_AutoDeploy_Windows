
# One-click PowerShell launcher for Kimham Superbrain on Windows
param(
    [string]$EnvFile = ".env"
)

Write-Output "=== Kimham Superbrain Windows Launcher ==="

# Create virtual environment if not exists
if (-not (Test-Path "venv")) {
    python -m venv venv
}

# Activate environment
& .\venv\Scripts\Activate.ps1

# Upgrade pip and install requirements
pip install --upgrade pip
if (Test-Path "requirements.txt") {
    pip install -r requirements.txt
}
pip install flask flask_socketio pyttsx3 textblob faiss-cpu future numpy matplotlib

# Ensure .env exists
if (-not (Test-Path $EnvFile)) {
    @"
LLM_API_URL=
LLM_API_KEY=
YOUTUBE_API_KEY=
FRED_API_KEY=
DOMAIN=localhost
EMAIL=you@example.com
"@ | Out-File $EnvFile -Encoding utf8
}

# Launch services
Start-Process -NoNewWindow -FilePath python -ArgumentList "digital_brain\enhanced_dashboard.py" -RedirectStandardOutput "enhanced_dashboard_win.log" -WindowStyle Hidden
Start-Process -NoNewWindow -FilePath python -ArgumentList "digital_brain\ambition_dashboard.py" -RedirectStandardOutput "ambition_dashboard_win.log" -WindowStyle Hidden
Start-Process -NoNewWindow -FilePath python -ArgumentList "global_awareness\real_time_aggregator.py" -RedirectStandardOutput "global_awareness_win.log" -WindowStyle Hidden
Start-Process -NoNewWindow -FilePath python -ArgumentList "virtual_quantum_core\virtual_quantum_core.py" -RedirectStandardOutput "quantum_core_win.log" -WindowStyle Hidden
Start-Process -NoNewWindow -FilePath python -ArgumentList "virtual_quantum_core\quantum_agent_manager.py" -RedirectStandardOutput "agent_manager_win.log" -WindowStyle Hidden

Write-Output "Launched all services. Access dashboards at http://localhost:6080 and http://localhost:5000/ambition_dashboard"
