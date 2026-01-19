

from flask import Flask, request, jsonify

from voice_module.voice_agent import VoiceAgent

import time, uuid



app = Flask(__name__)


from adaptive_core.memory_manager import ConversationMemory
from adaptive_core.prompt_suggester import PromptSuggester
from adaptive_core.deal_discovery import DealFinder
from llm_integration.llm_agent import get_response

# initialize adaptive components (singleton)
if not hasattr(globals(), 'conversation_memory'):
    conversation_memory = ConversationMemory()
    prompt_suggester = PromptSuggester(conversation_memory, persona="Assistant stratégique et axé opportunités.")
    # sample deal sources for real use replace with working APIs
    def example_extractor(json_data):
        items = []
        for p in json_data.get("products", []):
            items.append({
                "title": p.get("name", "unknown"),
                "price": p.get("sale_price", 0),
                "normal_price": p.get("regular_price", 0),
                "url": p.get("link", ""),
            })
        return items
    deal_finder = DealFinder([{'name':'ExampleStore','url':'https://api.marketplacex.com/deals','extract':example_extractor}])


voice_agent = VoiceAgent()



@app.route("/talk", methods=["POST"])

def talk():

    f = request.files.get("audio")

    if not f:

        return jsonify({"error": "No audio file provided"}), 400

    audio_path = f"/tmp/{uuid.uuid4()}.wav"

    f.save(audio_path)

    response = voice_agent.process_audio(audio_path)

    return jsonify({"response": response})



@app.route("/persona", methods=["GET"])

def persona():

    return jsonify({"persona": voice_agent.persona})



@app.route("/command", methods=["POST"])

def command():

    payload = request.json or {}

    instruction = payload.get("instruction", "")

    strategy = f"Stratégie générée pour: {instruction}"

    motor_cmd = {

        "action": "move_arm",

        "params": {"joint": "elbow", "angle": 45},

        "timestamp": time.time()

    }

    return jsonify({"strategy": strategy, "motor_command": motor_cmd})



if __name__ == "__main__":

    app.run(host="0.0.0.0", port=5000)


@app.route("/suggest_prompts", methods=["POST"])
def suggest_prompts():
    body = request.json or {}
    goal = body.get("goal", "")
    if not goal:
        return jsonify({"error":"Goal required"}), 400
    prompts = prompt_suggester.suggest_prompts(goal, n=5)
    return jsonify({"prompts": prompts})

@app.route("/top_deals", methods=["GET"])
def top_deals():
    top = deal_finder.top_n(5)
    return jsonify({"deals": top})

@app.route("/record_decision", methods=["POST"])
def record_decision():
    body = request.json or {}
    decision = body.get("decision", "")
    context = body.get("context", "")
    tags = body.get("tags", [])
    if not decision:
        return jsonify({"error":"Decision required"}), 400
    conversation_memory.add_decision(decision, context=context, tags=tags)
    return jsonify({"status":"recorded"})

