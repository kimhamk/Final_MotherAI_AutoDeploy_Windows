#!/bin/bash
set -e
# Usage: sudo ./deploy_full_production.sh domain email vault_root_token
DOMAIN=${1:-example.com}
EMAIL=${2:-you@example.com}
VAULT_TOKEN=${3:-devroot}

# 1. Update & install base packages
apt update && apt install -y python3-venv python3-pip nginx certbot python3-certbot-nginx git curl ufw

# 2. Firewall basic
ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw --force enable

# 3. Setup project directory
PROJECT_DIR=/opt/kimham_full
mkdir -p $PROJECT_DIR
chown $(whoami):$(whoami) $PROJECT_DIR
cp -r . $PROJECT_DIR
cd $PROJECT_DIR

# 4. Python environment
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
# install requirements if present
if [ -f requirements.txt ]; then
  pip install -r requirements.txt
fi
pip install flask flask_socketio flask_cors pyttsx3 requests opencv-python open3d

# 5. Vault (dev mode if not installed) - recommended to install official binary and run properly
if ! command -v vault > /dev/null; then
  echo "Vault not installed, installing dev binary"
  curl -fsSL https://releases.hashicorp.com/vault/1.14.3/vault_1.14.3_linux_amd64.zip -o vault.zip
  unzip vault.zip
  mv vault /usr/local/bin/
fi
# start vault in background (for production use proper systemd unit and storage backend)
vault server -dev -dev-root-token-id="$VAULT_TOKEN" > vault.log 2>&1 &

export VAULT_ADDR='http://127.0.0.1:8200'
export VAULT_TOKEN="$VAULT_TOKEN"

# 6. Obtain TLS certificate
if [ -f /etc/nginx/sites-available/kimham_full ]; then
  echo "Using existing nginx site config"
else
  cat <<EOF > /etc/nginx/sites-available/kimham_full
server {
    listen 80;
    server_name $DOMAIN;
    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
    location /avatar/ {
        proxy_pass http://127.0.0.1:8001/;
    }
}
EOF
  ln -sf /etc/nginx/sites-available/kimham_full /etc/nginx/sites-enabled/kimham_full
fi
nginx -t
systemctl restart nginx
certbot --nginx -d "$DOMAIN" --non-interactive --agree-tos -m "$EMAIL" || echo "Certbot failed, check domain DNS."

# 7. Setup systemd services
# MotherAI API & core
cat <<EOF > /etc/systemd/system/motherai.service
[Unit]
Description=MotherAI Full Stack Service
After=network.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$PROJECT_DIR
Environment=VAULT_ADDR=http://127.0.0.1:8200
Environment=VAULT_TOKEN=$VAULT_TOKEN
ExecStart=$PROJECT_DIR/venv/bin/python mother_api/app.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Edge agent
cat <<EOF > /etc/systemd/system/edgeagent.service
[Unit]
Description=Edge Agent Service
After=network.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$PROJECT_DIR
ExecStart=$PROJECT_DIR/venv/bin/python edge_agent/edge_agent.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Avatar HTTP
cat <<EOF > /etc/systemd/system/avatar.service
[Unit]
Description=Avatar Web Server
After=network.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$PROJECT_DIR/avatar_web
ExecStart=/usr/bin/python3 -m http.server 8001
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Audit UI if exists
if [ -f audit_ui/audit_app.py ]; then
cat <<EOF > /etc/systemd/system/auditui.service
[Unit]
Description=Audit UI Service
After=network.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$PROJECT_DIR
ExecStart=$PROJECT_DIR/venv/bin/python audit_ui/audit_app.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
fi

# Jet twin simulation service
cat <<EOF > /etc/systemd/system/jet_twin.service
[Unit]
Description=Jet Twin Simulation
After=network.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$PROJECT_DIR/jet_interface
ExecStart=$PROJECT_DIR/venv/bin/python jet_twin.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF

# Enable services
systemctl daemon-reload
systemctl enable motherai.service edgeagent.service avatar.service jet_twin.service
systemctl start motherai.service edgeagent.service avatar.service jet_twin.service
if systemctl list-unit-files | grep -q auditui.service; then
  systemctl enable auditui.service
  systemctl start auditui.service
fi

echo "=== Deployment complete ==="
echo "MotherAI dashboard: https://$DOMAIN"
echo "Avatar interface: https://$DOMAIN/avatar.html or http://localhost:8001/avatar.html"
echo "Vault UI: (dev mode) at http://127.0.0.1:8200"
echo "Check logs/ directory for details."
