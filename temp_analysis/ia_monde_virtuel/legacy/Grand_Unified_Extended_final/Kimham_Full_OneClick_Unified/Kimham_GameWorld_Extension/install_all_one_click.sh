
#!/bin/bash
# One-click full deployment (local or VPS). Usage:
# ./install_all_one_click.sh <domain> <email> <slack_signing_secret>
DOMAIN=${1:-manifest.kimham.example.com}
EMAIL=${2:-your-email@example.com}
SLACK_SIGNING_SECRET=${3:-change_me}

PROJECT_ROOT="$(pwd)"
VENV="$PROJECT_ROOT/venv"

echo "[*] Installing prerequisites"
sudo apt update
sudo apt install -y python3-venv python3-pip nginx certbot python3-certbot-nginx

echo "[*] Setting up Python environment"
python3 -m venv "$VENV"
source "$VENV/bin/activate"
pip install --upgrade pip
pip install flask flask_socketio flask_cors sklearn

echo "[*] Creating systemd services"
# gameworld service
cat <<EOF > kimham_gameworld.service
[Unit]
Description=Kimham GameWorld Services
After=network.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$PROJECT_ROOT/server
ExecStart=$VENV/bin/python app.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
sudo mv kimham_gameworld.service /etc/systemd/system/kimham_gameworld.service

# Slack bot
cat <<EOF > kimham_slackbot.service
[Unit]
Description=Slack Interactive Approval Bot
After=network.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$PROJECT_ROOT/slack_bot
Environment=SLACK_SIGNING_SECRET=$SLACK_SIGNING_SECRET
ExecStart=$VENV/bin/python interactive_approval.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
EOF
sudo mv kimham_slackbot.service /etc/systemd/system/kimham_slackbot.service

# auto-update pipeline
cat <<EOF > kimham_autoupdate.service
[Unit]
Description=Auto Update Pipeline
After=network.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$PROJECT_ROOT
ExecStart=$VENV/bin/bash auto_update_pipeline.sh
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
sudo mv kimham_autoupdate.service /etc/systemd/system/kimham_autoupdate.service

echo "[*] Enabling services"
sudo systemctl daemon-reload
sudo systemctl enable kimham_gameworld.service
sudo systemctl enable kimham_slackbot.service
sudo systemctl enable kimham_autoupdate.service
sudo systemctl start kimham_gameworld.service
sudo systemctl start kimham_slackbot.service
sudo systemctl start kimham_autoupdate.service

echo "[*] Configuring NGINX"
sudo tee /etc/nginx/sites-available/kimham_game > /dev/null <<EOF
server {
    listen 80;
    server_name $DOMAIN;

    location / {
        proxy_pass http://127.0.0.1:5002;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
    location /webgl/ {
        alias $PROJECT_ROOT/webgl_client/;
        try_files \$uri \$uri/ =404;
    }
    location /manifest/ {
        proxy_pass http://127.0.0.1:8001/manifest/;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
    }
}
EOF
sudo ln -sf /etc/nginx/sites-available/kimham_game /etc/nginx/sites-enabled/kimham_game
sudo nginx -t
sudo systemctl restart nginx

echo "[*] Getting TLS certificate"
sudo certbot --nginx -d "$DOMAIN" --non-interactive --agree-tos -m "$EMAIL" || echo "Certbot error; ensure DNS is pointing."

echo "[*] Setup done."
echo "Access WebGL at https://$DOMAIN/webgl/index.html"
