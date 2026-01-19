
#!/bin/bash
set -e
# Interactive bootstrap for Kimham adaptive AI stack with video learning, LLM setup, TLS, monitoring.

echo "=== Kimham Adaptive AI Bootstrap ==="

# 1. Domain / TLS
read -p "Domain for TLS (e.g. ai.example.com): " DOMAIN
read -p "Email for certbot notifications: " EMAIL

# 2. LLM configuration
read -p "LLM API URL (leave blank for local LLaMA2): " LLM_API_URL
read -p "LLM API KEY (if using remote): " LLM_API_KEY
read -p "Local model path (if using local model): " LOCAL_MODEL_PATH

# 3. Create .env
cat <<EOF > .env
LLM_API_URL=${LLM_API_URL}
LLM_API_KEY=${LLM_API_KEY}
MODEL_NAME=${LOCAL_MODEL_PATH}
DOMAIN=${DOMAIN}
EMAIL=${EMAIL}
EOF

# 4. Python environment
if [ ! -d "venv" ]; then
  python3 -m venv venv
fi
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
pip install flask_socketio flask_cors aiortc open3d pyautogui deepface mediapipe faiss-cpu yt-dlp

# 5. Install and configure NGINX if missing
if ! command -v nginx >/dev/null 2>&1; then
  echo "Installing nginx..."
  sudo apt-get update
  sudo apt-get install -y nginx
fi

# 6. Obtain TLS cert with Certbot
if ! command -v certbot >/dev/null 2>&1; then
  echo "Installing certbot..."
  sudo apt-get install -y certbot python3-certbot-nginx
fi

sudo certbot --nginx -d "$DOMAIN" --non-interactive --agree-tos -m "$EMAIL"

# 7. Enable systemd services if present
if [ -d "systemd" ]; then
  echo "Installing systemd units..."
  sudo cp systemd/*.service /etc/systemd/system/
  sudo systemctl daemon-reload
  sudo systemctl enable --now motherai-adaptive.service
  sudo systemctl enable --now motherai-web.service
  sudo systemctl enable --now welcome-assistant.service || true
fi

# 8. Start core components
chmod +x start_all_integrated.sh
./start_all_integrated.sh &

# 9. Start adaptive loop and welcome assistant
python adaptive_core/adaptive_loop.py &
python welcome_assistant.py &

echo "Bootstrap complete. Access the avatar at http://localhost:8001/avatar.html and dashboard adaptatif."
