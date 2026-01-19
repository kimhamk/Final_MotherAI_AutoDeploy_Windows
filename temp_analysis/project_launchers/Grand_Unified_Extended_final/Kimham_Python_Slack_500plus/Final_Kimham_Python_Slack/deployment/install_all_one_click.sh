#!/bin/bash
echo 'One-click local bootstrap for Python environment'
python3 -m venv venv
source venv/bin/activate
pip install flask
echo 'Run server: python web_interface/app.py & python audit_ui/audit_app.py & python fine_tuning/continuous_finetune.py'
