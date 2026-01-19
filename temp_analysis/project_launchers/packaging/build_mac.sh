
#!/bin/bash
# Build macOS .app using PyInstaller
echo "Building macOS bundle..."
source venv/bin/activate
pip install pyinstaller
pyinstaller --noconfirm --onefile digital_brain/enhanced_dashboard.py --name SuperbrainDashboard
pyinstaller --noconfirm --onefile digital_brain/four_d_dashboard.py --name Superbrain4D
echo "Builds in dist/"
