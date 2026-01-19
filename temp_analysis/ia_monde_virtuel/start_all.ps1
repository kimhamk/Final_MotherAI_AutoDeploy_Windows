
#Requires -Version 5.0
$ErrorActionPreference = "Stop"

if (!(Test-Path "venv")) {
    python -m venv venv
}

# Activate venv
$activate = Join-Path (Get-Location) "venv\Scripts\Activate.ps1"
. $activate

python -m pip install -U pip wheel
pip install -r requirements.txt

$env:PYTHONPATH = ".;legacy;$env:PYTHONPATH"
python mother_dashboard/app.py
