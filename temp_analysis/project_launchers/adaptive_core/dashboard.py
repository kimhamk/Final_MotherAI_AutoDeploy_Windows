
from flask import Flask, jsonify, render_template, request
import os
from adaptive_core.memory_manager import ConversationMemory
from adaptive_core.prompt_suggester import PromptSuggester
from adaptive_core.deal_discovery import DealFinder
from llm_integration.llm_agent import get_response

app = Flask(__name__, template_folder='templates')
memory = ConversationMemory()
prompt_suggester = PromptSuggester(memory, persona="Assistant stratégique et orienté opportunités.")
# dummy source for deals
def example_extractor(json_data):
    items=[]
    for p in json_data.get('products', []):
        items.append({
            "title": p.get("name", "unknown"),
            "price": p.get("sale_price",0),
            "normal_price": p.get("regular_price",0),
            "url": p.get("link",""),
        })
    return items
deal_finder=DealFinder([{'name':'ExampleStore','url':'https://api.marketplacex.com/deals','extract':example_extractor}])

@app.route("/")
def index():
    recent = memory.get_recent(10)
    goal = request.args.get("goal","")
    prompts = []
    if goal:
        prompts = prompt_suggester.suggest_prompts(goal,n=5)
    deals=deal_finder.top_n(5)
    return render_template("adaptive_dashboard.html", recent=recent, prompts=prompts, deals=deals)

@app.route("/record", methods=["POST"])
def record():
    data=request.json or {}
    if data.get("type")=="decision":
        memory.add_decision(data.get("text",""))
    else:
        memory.add_utterance(data.get("role","user"),data.get("text",""))
    return jsonify({"status":"ok"})

@app.route("/suggest", methods=["POST"])
def suggest():
    body=request.json or {}
    goal=body.get("goal","")
    prompts=prompt_suggester.suggest_prompts(goal,n=5)
    return jsonify({"prompts":prompts})

@app.route("/deals", methods=["GET"])
def deals():
    return jsonify({"deals": deal_finder.top_n(5)})

if __name__ == '__main__':
    app.run(port=6060)
