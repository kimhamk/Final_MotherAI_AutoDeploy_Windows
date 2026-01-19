
@echo off
REM Build Windows executables using PyInstaller
echo Building Windows bundle...
venv\Scripts\activate
pip install pyinstaller
pyinstaller --noconfirm --onefile digital_brain\enhanced_dashboard.py --name SuperbrainDashboard.exe
pyinstaller --noconfirm --onefile four_d_view\four_d_dashboard.py --name Superbrain4D.exe
echo Builds available in dist\
