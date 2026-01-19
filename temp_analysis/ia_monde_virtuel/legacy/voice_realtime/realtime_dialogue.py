
import asyncio
import websockets
import json
from voice_module.voice_agent import VoiceAgent

agent = VoiceAgent()

async def handler(websocket):
    async for message in websocket:
        data = json.loads(message)
        if data.get("type") == "transcript":
            user_text = data.get("text", "")
            agent.memory.add("Utilisateur", user_text)
            prompt = agent.memory.get_prompt(agent.persona)
            response = "[LLM placeholder] " + user_text[::-1]
            agent.memory.add("Assistant", response)
            # send back
            await websocket.send(json.dumps({"type":"response","text":response}))
        elif data.get("type") == "ping":
            await websocket.send(json.dumps({"type":"pong"}))

async def main():
    async with websockets.serve(handler, "0.0.0.0", 8765):
        print("Real-time voice dialogue websocket running on ws://0.0.0.0:8765")
        await asyncio.Future()  # run forever

if __name__ == "__main__":
    asyncio.run(main())
