
#!/bin/bash
# Full VPS bootstrap: manifest service + webgl gameworld + slack bot + certificates
set -e
# Assumes domain manifest.kimham.example.com pointed to this server
sudo apt update && sudo apt install -y python3-venv python3-pip nginx certbot python3-certbot-nginx git
# Prepare project dir
PROJECT=/opt/kimham_gameworld
sudo mkdir -p $PROJECT
sudo chown $(whoami) $PROJECT
cp -r . $PROJECT
cd $PROJECT
python3 -m venv venv
source venv/bin/activate
pip install flask flask_socketio flask_cors sklearn
# Start manifest service (assuming located under modules/module_101 with existing code)
# Create systemd units for services
cat <<EOF | sudo tee /etc/systemd/system/kimham_gameworld.service
[Unit]
Description=Kimham GameWorld Services
After=network.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$PROJECT/server
ExecStart=$PROJECT/venv/bin/python app.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable kimham_gameworld.service
sudo systemctl start kimham_gameworld.service

# Slack bot service
cat <<EOF | sudo tee /etc/systemd/system/kimham_slackbot.service
[Unit]
Description=Slack Approval Bot
After=network.target

[Service]
Type=simple
User=$(whoami)
WorkingDirectory=$PROJECT/slack_bot
Environment=SLACK_SIGNING_SECRET=change_me
ExecStart=$PROJECT/venv/bin/python interactive_approval.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF
sudo systemctl enable kimham_slackbot.service
sudo systemctl start kimham_slackbot.service

# NGINX setup for WebGL frontend and manifest (assuming they run on ports)
sudo tee /etc/nginx/sites-available/kimham_game <<'EOF'
server {
    listen 80;
    server_name manifest.kimham.example.com;

    location / {
        proxy_pass http://127.0.0.1:5002;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location /webgl/ {
        alias $PROJECT/webgl_client/;
        try_files $uri $uri/ =404;
    }
}
EOF
sudo ln -sf /etc/nginx/sites-available/kimham_game /etc/nginx/sites-enabled/kimham_game
sudo nginx -t
sudo systemctl restart nginx

# Obtain TLS certificate
sudo certbot --nginx -d manifest.kimham.example.com --non-interactive --agree-tos -m your-email@example.com

echo "Deployment complete. Access WebGL at https://manifest.kimham.example.com/webgl/index.html"
