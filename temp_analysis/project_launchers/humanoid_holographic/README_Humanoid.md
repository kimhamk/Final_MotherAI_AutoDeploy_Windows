
Kimham Humanoïde + Holographie Stack

Structure:
- voice_module/: STT/TTS and persona-driven dialogue agent (MotherAI voice agent)
- mother_api/: central API exposing talk, persona, and command endpoints
- motor_control/: middleware stub translating high-level motor commands to actuators
- avatar_web/: holographic avatar interface overlaying camera feed with 3D avatar
- edge_agent/: collects sensor data (video, state) and sends to MotherAI
- start_humanoid_stack.sh: one-click launcher for the stack

Usage:
1. Install dependencies:
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt

2. Launch everything:
   ./start_humanoid_stack.sh

3. Open avatar interface:
   http://localhost:8001/avatar.html

4. Talk to MotherAI by posting audio to /talk or via adapted UI.

Integration:
- Connect motor controller by extending motor_control/middleware.py.
- Replace generate_response in voice_module with actual LLM backend.
- Secure endpoints for production (TLS, auth, MFA).
