
GameWorld Extension - Deployment Versions

Two modes:
1. Local Python deployment (for development/testing)
   - Run deployment_local/deploy_local.sh
   - Requires python3, creates venv, installs dependencies, starts server at localhost:5002
   - Open WebGL client via http://localhost:5002/webgl (proxy path assumed)

2. VPS full deployment (manifest service + WebGL + Slack bot)
   - Edit domain DNS to point to VPS (example manifest.kimham.example.com)
   - Run deployment_vps/deploy_full_vps.sh as root or sudo
   - Slack: create Slack App, enable slash command /approve pointing to https://<your-domain>/slack/events
     set Signing Secret as env var in systemd unit
   - After certbot, access WebGL at https://manifest.kimham.example.com/webgl/index.html

Slack Setup Simplified:
- Go to https://api.slack.com/apps, create new app
- Add Slash Command /approve with request URL https://<your-domain>/slack/events
- Enable Event Subscriptions if needed
- Grab Signing Secret from app settings, set env var SLACK_SIGNING_SECRET in systemd unit
- Use /approve <pr_id> in Slack to approve proposal

