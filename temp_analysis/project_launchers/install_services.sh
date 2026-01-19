
#!/bin/bash
# Installs systemd services assuming .service files exist in systemd/
sudo cp systemd/*.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now motherai-adaptive.service
sudo systemctl enable --now motherai-web.service
sudo systemctl enable --now welcome-assistant.service || true
echo "Services enabled. Status:"
sudo systemctl status motherai-adaptive.service --no-pager
sudo systemctl status motherai-web.service --no-pager
